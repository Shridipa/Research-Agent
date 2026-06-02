"""
Research Pipeline: Executes the multi-step adaptive research loop.
Coordinates all agents and tools to gather, evaluate, and synthesize evidence.
Supports live log streaming via an async callback.
"""
import asyncio
from collections.abc import AsyncGenerator, Callable
from typing import Any

from app.agents.planner import run_planner
from app.agents.summarizer import summarize_content
from app.agents.analyst import run_analyst
from app.agents.citation_agent import run_citation_agent
from app.schemas.evidence import Evidence
from app.schemas.workflow import WorkflowState
from app.schemas.report import ResearchReport
from app.tools.answer_tool import answer_query
from app.tools.search_scrape_tool import search_and_scrape
from app.workflows.evaluator import evaluate_evidence
from app.services.tracing_service import WorkflowTracer
from app.constants import (
    MAX_CONCURRENT_SCRAPES,
    STATUS_PLANNING, STATUS_SEARCHING, STATUS_SCRAPING,
    STATUS_SUMMARIZING, STATUS_JUDGING, STATUS_ANALYZING,
    STATUS_CITING, STATUS_COMPLETED,
)
from app.utils.logging import setup_logger

logger = setup_logger("research_pipeline")

# Type alias for the log callback
LogCallback = Callable[[str], Any]


async def _null_callback(msg: str):
    """Default no-op log callback."""
    pass


class ResearchPipeline:
    """
    Executes the end-to-end multi-agent research pipeline for a given query.
    Emits structured log messages via the optional callback for real-time UI updates.
    """

    def __init__(
        self,
        query: str,
        max_depth: int = 3,
        log_callback: LogCallback | None = None,
    ):
        self.query = query
        self.max_depth = max_depth
        self.log = log_callback or _null_callback
        self.state = WorkflowState()
        self.tracer = WorkflowTracer(workflow_name="ResearchPipeline")
        self.research_plan: dict = {}

    async def _emit(self, message: str, step: str | None = None):
        """Update state and emit a log message."""
        if step:
            self.state.current_step = step
        logger.info(message)
        await self.log(message)

    async def _collect_evidence_from_scraped(
        self, scraped_results: list[dict]
    ) -> list[Evidence]:
        """Summarize and convert scraped results into Evidence objects."""
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_SCRAPES)
        evidence_items = []

        async def process(result: dict) -> Evidence | None:
            async with semaphore:
                content = result.get("markdown_content", "")
                url = result.get("url", "")
                title = result.get("title", "Unknown")

                if not content or not url:
                    return None

                await self._emit(f"📄 Summarizing: {url[:70]}", step="SUMMARIZING")
                summary = await summarize_content(
                    content=content,
                    url=url,
                    title=title,
                    trace_id=self.tracer.trace_id,
                )

                return Evidence(
                    title=title,
                    url=url,
                    summary=summary[:500],
                    source_type="web",
                    relevance_score=0.7,
                    markdown_content=content[:8000],
                )

        tasks = [process(r) for r in scraped_results]
        results = await asyncio.gather(*tasks)
        for item in results:
            if item:
                evidence_items.append(item)
        return evidence_items

    async def run(self) -> ResearchReport:
        """Execute the full research pipeline and return a final ResearchReport."""
        trace_id = self.tracer.trace_id
        self.tracer.log_event("PIPELINE_START", {"query": self.query})

        # ── STEP 1: Planning ──────────────────────────────────────────────────
        await self._emit(f"🧠 {STATUS_PLANNING}", step="PLANNING")
        self.tracer.start_span("planning")
        self.research_plan = await run_planner(self.query, trace_id=trace_id)
        self.tracer.end_span("planning", self.research_plan)
        search_queries: list[str] = self.research_plan.get("search_queries", [self.query])
        await self._emit(f"📋 Plan ready. {len(search_queries)} search queries generated.")

        # ── STEP 2: Quick Answer API ──────────────────────────────────────────
        await self._emit("⚡ Checking Answer API for quick initial evidence...")
        self.tracer.start_span("answer_api")
        try:
            answer_result = await answer_query(self.query)
            answer_text = answer_result.get("answer", "")
            if answer_text:
                initial_evidence = Evidence(
                    title="Search Direct Answer",
                    url=answer_result.get("sources", [{}])[0].get("url", "") if answer_result.get("sources") else "",
                    summary=answer_text[:500],
                    source_type="direct_answer",
                    relevance_score=0.9,
                    markdown_content=answer_text,
                )
                self.state.evidence_collected.append(initial_evidence)
                await self._emit(f"✅ Got direct answer ({len(answer_text)} chars)")
            else:
                await self._emit("⚠️ Answer API returned empty result.")
        except Exception as e:
            await self._emit(f"⚠️ Answer API unavailable: {e}")
        self.tracer.end_span("answer_api")

        # ── STEP 3: Initial Evidence Evaluation ───────────────────────────────
        await self._emit(f"⚖️ {STATUS_JUDGING}", step="JUDGING")
        judgment, needs_more = await evaluate_evidence(
            self.query, self.state.evidence_collected, trace_id=trace_id
        )
        self.state.judge_scores.append(judgment)

        # ── STEP 4: Adaptive Research Loop ───────────────────────────────────
        depth = 0
        while needs_more and depth < self.max_depth:
            depth += 1
            await self._emit(f"🔍 Research depth {depth}/{self.max_depth} — {STATUS_SEARCHING}", step="SEARCHING")

            # Cycle through search queries based on depth
            query_batch = search_queries[:max(2, len(search_queries) // self.max_depth * depth)]

            for search_query in query_batch:
                await self._emit(f"🌐 Searching: {search_query}")
                self.tracer.start_span(f"search_scrape_d{depth}")
                try:
                    scraped = await search_and_scrape(search_query, num_results=5)
                    self.state.searches_completed += 1
                    self.state.pages_scraped += len(scraped)
                    await self._emit(f"📦 Scraped {len(scraped)} pages for: {search_query[:50]}", step="SCRAPING")
                    new_evidence = await self._collect_evidence_from_scraped(scraped)
                    self.state.evidence_collected.extend(new_evidence)
                    await self._emit(f"📚 Total evidence: {len(self.state.evidence_collected)} pieces")
                except Exception as e:
                    await self._emit(f"❌ Search failed for '{search_query}': {e}")
                self.tracer.end_span(f"search_scrape_d{depth}")

            # Re-evaluate evidence
            await self._emit(f"⚖️ {STATUS_JUDGING}", step="JUDGING")
            judgment, needs_more = await evaluate_evidence(
                self.query, self.state.evidence_collected, trace_id=trace_id
            )
            self.state.judge_scores.append(judgment)
            await self._emit(
                f"📊 Judge score: {judgment.score:.2f} | "
                f"Sufficient: {not needs_more} | "
                f"Missing: {', '.join(judgment.missing_information[:2]) if judgment.missing_information else 'Nothing'}"
            )

            if not needs_more:
                break

            # Add missing-information queries for next depth
            if judgment.missing_information and depth < self.max_depth:
                extra_queries = [
                    f"{self.query} {gap}" for gap in judgment.missing_information[:2]
                ]
                search_queries.extend(extra_queries)
                await self._emit(f"🔄 Added {len(extra_queries)} targeted queries for missing info")

        # ── STEP 5: Generate Report ───────────────────────────────────────────
        if len(self.state.evidence_collected) == 0:
            logger.warning("No evidence collected. Generating limited report from model knowledge.")
            await self._emit("⚠️ No external evidence found. Generating report using model knowledge...")
            self.state.evidence_collected.append(
                Evidence(
                    title="No external evidence available",
                    url="",
                    summary="Search providers returned no results. Report uses model prior knowledge.",
                    source_type="system",
                    relevance_score=0.1,
                    markdown_content=(
                        "Search providers failed or returned no results for this query. "
                        "The following report is generated using the model's prior training knowledge only. "
                        "Treat findings as general background information without guaranteed accuracy."
                    ),
                )
            )
            
        await self._emit(f"Total evidence gathered: {len(self.state.evidence_collected)}")
        await self._emit(f"Generating report with {len(self.state.evidence_collected)} evidence items")
        await self._emit(f"✍️ {STATUS_ANALYZING}", step="ANALYZING")
        self.tracer.start_span("analyst")
        report = await run_analyst(
            self.query,
            self.state.evidence_collected,
            trace_id=trace_id,
        )
        self.tracer.end_span("analyst", report.title)

        # ── STEP 6: Validate Citations ────────────────────────────────────────
        await self._emit(f"📎 {STATUS_CITING}", step="CITING")
        self.tracer.start_span("citation_agent")
        report = await run_citation_agent(report, trace_id=trace_id)
        self.tracer.end_span("citation_agent")

        self.state.final_status = "completed"
        await self._emit(f"✅ {STATUS_COMPLETED}", step="COMPLETED")
        self.tracer.log_event("PIPELINE_COMPLETE", {"report_title": report.title})
        self.tracer.finalize()

        return report
