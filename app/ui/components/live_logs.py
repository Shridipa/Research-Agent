"""
Live Logs Panel Component: Displays real-time agent workflow activity.
"""
import reflex as rx
from app.ui.state.app_state import AppState, LogEntry
from app.ui.styles.theme import COLORS, RADIUS, SHADOWS


def _level_color(level: str) -> str:
    mapping = {
        "success": COLORS["success"],
        "warning": COLORS["warning"],
        "error": COLORS["error"],
    }
    return mapping.get(level, COLORS["info"])


def log_entry_component(entry: LogEntry) -> rx.Component:
    return rx.hstack(
        rx.text(
            entry.timestamp,
            font_size="0.7rem",
            color=COLORS["text_muted"],
            font_family="'JetBrains Mono', monospace",
            min_width="60px",
        ),
        rx.box(
            width="6px",
            height="6px",
            border_radius="50%",
            background=_level_color(entry.level),
            flex_shrink="0",
            margin_top="2px",
        ),
        rx.text(
            entry.message,
            font_size="0.8rem",
            color=COLORS["text_secondary"],
            flex="1",
            line_height="1.5",
        ),
        spacing="2",
        align="start",
        width="100%",
        padding_y="0.25rem",
        class_name="fade-in",
    )


def live_logs_panel() -> rx.Component:
    return rx.box(
        rx.vstack(
            # Header
            rx.hstack(
                rx.hstack(
                    rx.box(
                        width="8px",
                        height="8px",
                        border_radius="50%",
                        background=rx.cond(
                            AppState.is_researching,
                            COLORS["warning"],
                            COLORS["text_muted"],
                        ),
                        class_name=rx.cond(AppState.is_researching, "pulse", ""),
                    ),
                    rx.text(
                        "Agent Activity",
                        font_size="0.85rem",
                        font_weight="600",
                        color=COLORS["text_primary"],
                    ),
                    spacing="2",
                    align="center",
                ),
                rx.badge(
                    rx.text(AppState.logs.length(), font_size="0.75rem"),
                    background="rgba(120,87,255,0.15)",
                    color=COLORS["accent_light"],
                    border_radius=RADIUS["full"],
                    padding="0.15rem 0.5rem",
                ),
                justify="between",
                width="100%",
                align="center",
            ),

            rx.divider(border_color=COLORS["border"]),

            # Log entries
            rx.cond(
                AppState.logs.length() == 0,
                rx.center(
                    rx.vstack(
                        rx.text("🔬", font_size="2rem"),
                        rx.text(
                            "Agent logs will appear here",
                            color=COLORS["text_muted"],
                            font_size="0.8rem",
                            text_align="center",
                        ),
                        spacing="2",
                        align="center",
                    ),
                    padding_y="2rem",
                ),
                rx.vstack(
                    rx.foreach(AppState.logs, log_entry_component),
                    spacing="0",
                    width="100%",
                    align="start",
                ),
            ),
            spacing="3",
            width="100%",
            align="start",
        ),
        background=COLORS["bg_card"],
        border=f"1px solid {COLORS['border']}",
        border_radius=RADIUS["lg"],
        padding="1.25rem",
        height="420px",
        overflow_y="auto",
        box_shadow=SHADOWS["card"],
    )


def workflow_step_badge(step: str, active_step: str) -> rx.Component:
    steps = ["PLANNING", "SEARCHING", "SCRAPING", "SUMMARIZING", "JUDGING", "ANALYZING", "CITING", "COMPLETED"]
    icons = {"PLANNING": "🧠", "SEARCHING": "🌐", "SCRAPING": "📄", "SUMMARIZING": "✂️", "JUDGING": "⚖️", "ANALYZING": "✍️", "CITING": "📎", "COMPLETED": "✅"}
    return rx.box(
        rx.hstack(
            rx.text(icons.get(step, "•"), font_size="0.9rem"),
            rx.text(step.title(), font_size="0.75rem", font_weight="500"),
            spacing="1",
            align="center",
        ),
        padding="0.4rem 0.75rem",
        border_radius=RADIUS["full"],
        background=rx.cond(
            active_step == step,
            "rgba(120,87,255,0.25)",
            "rgba(255,255,255,0.04)",
        ),
        border=rx.cond(
            active_step == step,
            f"1px solid {COLORS['border_bright']}",
            f"1px solid {COLORS['border']}",
        ),
        color=rx.cond(active_step == step, COLORS["accent_light"], COLORS["text_muted"]),
        font_size="0.75rem",
        transition="all 0.3s ease",
    )


def workflow_timeline() -> rx.Component:
    steps = ["PLANNING", "SEARCHING", "SCRAPING", "SUMMARIZING", "JUDGING", "ANALYZING", "CITING", "COMPLETED"]
    return rx.box(
        rx.vstack(
            rx.text("Workflow Progress", font_size="0.85rem", font_weight="600", color=COLORS["text_secondary"]),
            rx.flex(
                *[workflow_step_badge(s, AppState.current_step) for s in steps],
                wrap="wrap",
                gap="0.5rem",
            ),
            spacing="2",
            width="100%",
            align="start",
        ),
        padding="1rem 1.25rem",
        background=COLORS["bg_card"],
        border=f"1px solid {COLORS['border']}",
        border_radius=RADIUS["md"],
    )
