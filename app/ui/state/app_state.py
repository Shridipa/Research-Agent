"""
App State: Reflex reactive state managing the entire research workflow,
live log streaming, history, and settings.
"""
import asyncio
import json
from datetime import datetime
from typing import Any

import reflex as rx

from app.workflows.orchestrator import run_research
from app.services.storage_service import init_db, storage



from pydantic import BaseModel

class LogEntry(BaseModel):
    message: str = ""
    timestamp: str = ""
    level: str = "info"

class HistoryItem(BaseModel):
    trace_id: str = ""
    query: str = ""
    status: str = ""
    score: float = 0.0
    created_at: str = ""


class AppState(rx.State):
    """Root application state."""

    # ── Research Input ──────────────────────────────────────────────────────
    query: str = ""
    research_depth: int = 2
    is_researching: bool = False
    current_step: str = ""
    current_stage: str = ""
    evidence_count: int = 0

    # ── Results ─────────────────────────────────────────────────────────────
    report_markdown: str = ""
    report_title: str = ""
    report_score: float = 0.0
    pdf_path: str = ""
    markdown_path: str = ""
    trace_id: str = ""
    error_message: str = ""

    # ── Live Logs ───────────────────────────────────────────────────────────
    logs: list[LogEntry] = []

    # ── History ─────────────────────────────────────────────────────────────
    history: list[HistoryItem] = []

    # ── Settings ─────────────────────────────────────────────────────────────
    selected_model: str = "gpt-4o-mini"
    export_pdf_enabled: bool = True
    show_settings: bool = False

    def set_selected_model(self, value: str):
        self.selected_model = value

    def set_export_pdf_enabled(self, value: bool):
        self.export_pdf_enabled = value

    # ── Navigation ───────────────────────────────────────────────────────────
    active_tab: str = "workspace"

    def set_query(self, val: str):
        self.query = val

    def set_depth(self, val: str):
        try:
            self.research_depth = int(val)
        except ValueError:
            pass

    def toggle_settings(self):
        self.show_settings = not self.show_settings

    def set_active_tab(self, tab: str):
        self.active_tab = tab

    def clear_results(self):
        self.report_markdown = ""
        self.report_title = ""
        self.pdf_path = ""
        self.markdown_path = ""
        self.logs = []
        self.error_message = ""
        self.current_step = ""
        self.current_stage = ""
        self.evidence_count = 0

    def _add_log(self, message: str, level: str = "info"):
        """Append a log entry (called from the async generator)."""
        ts = datetime.now().strftime("%H:%M:%S")
        self.logs = self.logs + [LogEntry(message=message, timestamp=ts, level=level)]

    @rx.event(background=True)
    async def start_research(self):
        """
        Launch the research pipeline as a background event.
        Emits log updates reactively.
        """
        if not self.query.strip():
            async with self:
                self.error_message = "Please enter a research question."
            return

        async with self:
            self.is_researching = True
            self.error_message = ""
            self.logs = []
            self.report_markdown = ""
            self.current_step = "STARTING"
            self.current_stage = "Initializing"
            self.evidence_count = 0

        log_queue: asyncio.Queue[str] = asyncio.Queue()

        async def log_callback(msg: str):
            await log_queue.put(msg)

        # Run pipeline in background
        async def run():
            try:
                result = await run_research(
                    query=self.query,
                    max_depth=self.research_depth,
                    export_pdf=self.export_pdf_enabled,
                    log_callback=log_callback,
                )
                await log_queue.put(f"__DONE__::{json.dumps({'title': result['report'].title, 'markdown': result['report'].markdown_report, 'pdf': result.get('pdf_path',''), 'md': result.get('markdown_path',''), 'trace': result['trace_id']})}")
            except Exception as e:
                await log_queue.put(f"__ERROR__::{str(e)}")

        task = asyncio.create_task(run())

        while True:
            try:
                msg = await asyncio.wait_for(log_queue.get(), timeout=0.5)
            except asyncio.TimeoutError:
                if task.done():
                    break
                continue

            if msg.startswith("__DONE__::"):
                data = json.loads(msg[len("__DONE__::"):])
                async with self:
                    self.report_title = data["title"]
                    self.report_markdown = data["markdown"]
                    self.pdf_path = data.get("pdf", "")
                    self.markdown_path = data.get("md", "")
                    self.trace_id = data.get("trace", "")
                    self.is_researching = False
                    self.current_step = "COMPLETED"
                break
            elif msg.startswith("__ERROR__::"):
                err = msg[len("__ERROR__::"):]
                
                # Map specific errors to clean UI messages
                if "401" in err or "AuthenticationError" in err:
                    err = "Invalid OpenRouter API key"
                elif "402" in err or "Payment Required" in err:
                    err = "Research request exceeded available AI credits. Retrying with smaller models..."
                elif "429" in err or "RateLimitError" in err or "insufficient_quota" in err:
                    err = "OpenRouter rate limit or credits exhausted"
                elif "503" in err or "APIConnectionError" in err:
                    err = "Provider temporarily unavailable"
                elif "Timeout" in err or "APITimeoutError" in err:
                    err = "Request timed out"

                async with self:
                    self.error_message = f"Research failed: {err}"
                    self.is_researching = False
                    self.current_step = "FAILED"
                break
            else:
                level = "success" if "✅" in msg else "warning" if "⚠️" in msg or "❌" in msg else "info"
                
                # Parse evidence count if it's in the message
                import re
                match = re.search(r"Total evidence: (\d+) pieces|Total evidence gathered: (\d+)", msg)
                new_evidence_count = self.evidence_count
                if match:
                    new_evidence_count = int(match.group(1) or match.group(2))

                async with self:
                    if new_evidence_count > self.evidence_count:
                        self.evidence_count = new_evidence_count
                    self.current_stage = msg[:50] + "..." if len(msg) > 50 else msg
                    self._add_log(msg, level=level)

        await self.load_history()

    @rx.event
    async def load_history(self):
        """Load research history from the database."""
        init_db()
        sessions = storage.get_all_sessions()
        items = []
        for s in sessions[:20]:
            items.append(HistoryItem(
                trace_id=s.trace_id or "",
                query=(s.query or "")[:100],
                status=s.status or "unknown",
                score=s.score or 0.0,
                created_at=s.created_at.strftime("%Y-%m-%d %H:%M") if s.created_at else "",
            ))
        async with self:
            self.history = items

    @rx.event
    async def load_history_item(self, trace_id: str):
        """Load a specific history item into the report viewer."""
        session = storage.get_session_by_trace(trace_id)
        if session and session.report_markdown:
            async with self:
                self.report_markdown = session.report_markdown
                self.report_title = session.query or ""
                self.trace_id = trace_id
                self.active_tab = "report"
