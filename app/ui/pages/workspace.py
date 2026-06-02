"""
Research Workspace Page: Main research interface with query input,
live workflow logs, agent activity feed, and source panel.
"""
import reflex as rx
from app.ui.state.app_state import AppState
from app.ui.components.live_logs import live_logs_panel, workflow_timeline
from app.ui.styles.theme import COLORS, RADIUS, SHADOWS


def workspace_page() -> rx.Component:
    return rx.cond(
        AppState.active_tab == "workspace",
        rx.box(
            rx.vstack(
                # Page header
                rx.hstack(
                    rx.vstack(
                        rx.heading("Research Workspace", font_size="1.5rem", font_weight="700", color=COLORS["text_primary"]),
                        rx.text("Configure your research query and monitor live agent activity.", font_size="0.875rem", color=COLORS["text_secondary"]),
                        spacing="1",
                        align="start",
                    ),
                    rx.cond(
                        AppState.is_researching,
                        rx.hstack(
                            rx.spinner(color=COLORS["accent"], size="2"),
                            rx.text(AppState.current_step, font_size="0.8rem", color=COLORS["accent_light"]),
                            spacing="2",
                            align="center",
                            background="rgba(120,87,255,0.1)",
                            padding="0.5rem 1rem",
                            border_radius=RADIUS["full"],
                            border=f"1px solid {COLORS['border_bright']}",
                        ),
                        rx.fragment(),
                    ),
                    justify="between",
                    align="start",
                    width="100%",
                ),

                # Workflow timeline
                workflow_timeline(),

                # Main two-column layout
                rx.grid(
                    # Left column: Live logs
                    rx.box(live_logs_panel(), width="100%"),
                    # Right column: Sources panel
                    rx.box(
                        rx.vstack(
                            rx.text("Evidence Sources", font_size="0.85rem", font_weight="600", color=COLORS["text_primary"]),
                            rx.divider(border_color=COLORS["border"]),
                            rx.cond(
                                AppState.is_researching | (AppState.report_markdown != ""),
                                rx.vstack(
                                    rx.text(
                                        f"Pages analyzed: deep research mode active",
                                        font_size="0.8rem",
                                        color=COLORS["text_muted"],
                                    ),
                                    rx.cond(
                                        AppState.report_markdown != "",
                                        rx.button(
                                            rx.hstack(rx.text("📄"), rx.text("View Full Report"), spacing="2"),
                                            on_click=AppState.set_active_tab("report"),
                                            background=f"linear-gradient(135deg, {COLORS['accent']}, {COLORS['accent_light']})",
                                            color="white",
                                            font_weight="600",
                                            padding="0.75rem 1.25rem",
                                            border_radius=RADIUS["md"],
                                            border="none",
                                            cursor="pointer",
                                            width="100%",
                                        ),
                                        rx.fragment(),
                                    ),
                                    spacing="3",
                                ),
                                rx.center(
                                    rx.text(
                                        "Sources appear during research",
                                        font_size="0.8rem",
                                        color=COLORS["text_muted"],
                                        text_align="center",
                                    ),
                                    padding_y="2rem",
                                ),
                            ),
                            spacing="3",
                            align="start",
                            width="100%",
                        ),
                        padding="1.25rem",
                        background=COLORS["bg_card"],
                        border=f"1px solid {COLORS['border']}",
                        border_radius=RADIUS["lg"],
                        height="420px",
                        overflow_y="auto",
                    ),
                    columns="2",
                    gap="1.5rem",
                    width="100%",
                ),

                spacing="5",
                align="start",
                width="100%",
            ),
            width="100%",
        ),
        rx.fragment(),
    )
