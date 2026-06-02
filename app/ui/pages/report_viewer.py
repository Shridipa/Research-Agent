"""
Report Viewer Page: Renders the markdown research report with TOC,
citation highlighting, and PDF/Markdown export buttons.
"""
import reflex as rx
from app.ui.state.app_state import AppState
from app.ui.styles.theme import COLORS, RADIUS, SHADOWS


def export_button(label: str, icon: str, on_click, color: str) -> rx.Component:
    return rx.button(
        rx.hstack(rx.text(icon), rx.text(label), spacing="2"),
        on_click=on_click,
        background=f"rgba({color.lstrip('#')},0.15)",
        color=color,
        border=f"1px solid {color}50",
        border_radius=RADIUS["md"],
        padding="0.6rem 1.1rem",
        font_size="0.85rem",
        font_weight="600",
        cursor="pointer",
        _hover={"background": f"rgba({color.lstrip('#')},0.3)"},
        transition="all 0.2s ease",
    )


def report_viewer_page() -> rx.Component:
    return rx.cond(
        AppState.active_tab == "report",
        rx.box(
            rx.vstack(
                # Header
                rx.hstack(
                    rx.vstack(
                        rx.heading("Report Viewer", font_size="1.5rem", font_weight="700", color=COLORS["text_primary"]),
                        rx.text("Generated research report with citations", font_size="0.875rem", color=COLORS["text_secondary"]),
                        spacing="1",
                        align="start",
                    ),
                    rx.cond(
                        AppState.report_markdown != "",
                        rx.hstack(
                            rx.button(
                                rx.hstack(rx.text("📥"), rx.text("Export PDF"), spacing="2"),
                                on_click=rx.download(AppState.pdf_path),
                                background=f"linear-gradient(135deg, {COLORS['accent']}, {COLORS['accent_light']})",
                                color="white",
                                font_weight="600",
                                padding="0.6rem 1.1rem",
                                border_radius=RADIUS["md"],
                                border="none",
                                cursor="pointer",
                                box_shadow=SHADOWS["button"],
                                _hover={"opacity": "0.9"},
                                transition="all 0.2s ease",
                            ),
                            rx.button(
                                rx.hstack(rx.text("📝"), rx.text("Markdown"), spacing="2"),
                                on_click=rx.download(AppState.markdown_path),
                                background="rgba(255,255,255,0.06)",
                                color=COLORS["text_secondary"],
                                border=f"1px solid {COLORS['border']}",
                                border_radius=RADIUS["md"],
                                padding="0.6rem 1.1rem",
                                cursor="pointer",
                                _hover={"border_color": COLORS["border_bright"]},
                                transition="all 0.2s ease",
                            ),
                            spacing="2",
                            align="center",
                        ),
                        rx.fragment(),
                    ),
                    justify="between",
                    align="start",
                    width="100%",
                ),

                # Report content or empty state
                rx.cond(
                    AppState.report_markdown != "",
                    rx.box(
                        rx.vstack(
                            # Report meta
                            rx.hstack(
                                rx.box(
                                    rx.text("✅ Research Complete", font_size="0.8rem", font_weight="600", color=COLORS["success"]),
                                    padding="0.3rem 0.75rem",
                                    background="rgba(34,197,94,0.1)",
                                    border=f"1px solid rgba(34,197,94,0.3)",
                                    border_radius=RADIUS["full"],
                                ),
                                rx.text(
                                    f"Trace: {AppState.trace_id}",
                                    font_size="0.75rem",
                                    color=COLORS["text_muted"],
                                    font_family="'JetBrains Mono', monospace",
                                ),
                                spacing="3",
                                align="center",
                            ),
                            rx.divider(border_color=COLORS["border"]),
                            # Rendered markdown
                            rx.markdown(
                                AppState.report_markdown,
                                class_name="prose",
                                width="100%",
                                component_map={
                                    "h1": lambda text: rx.heading(text, font_size="2rem", font_weight="800", color=COLORS["text_primary"], margin_bottom="1rem"),
                                    "h2": lambda text: rx.heading(text, as_="h2", font_size="1.4rem", font_weight="700", color=COLORS["text_primary"], margin_top="2rem", margin_bottom="0.75rem", padding_bottom="0.5rem", border_bottom=f"1px solid {COLORS['border']}"),
                                    "h3": lambda text: rx.heading(text, as_="h3", font_size="1.1rem", font_weight="600", color=COLORS["accent_light"], margin_top="1.5rem"),
                                    "p": lambda text: rx.text(text, line_height="1.8", color=COLORS["text_secondary"], margin_bottom="1rem"),
                                    "a": lambda text, **props: rx.link(text, color=COLORS["accent_light"], **props),
                                },
                            ),
                            spacing="4",
                            align="start",
                            width="100%",
                        ),
                        padding="2.5rem",
                        background=COLORS["bg_card"],
                        border=f"1px solid {COLORS['border']}",
                        border_radius=RADIUS["xl"],
                        box_shadow=SHADOWS["card"],
                        width="100%",
                    ),
                    rx.center(
                        rx.vstack(
                            rx.text("📄", font_size="4rem"),
                            rx.text("No report yet", font_size="1.25rem", font_weight="600", color=COLORS["text_secondary"]),
                            rx.text(
                                "Run a research query from the Workspace to generate a report here.",
                                font_size="0.9rem",
                                color=COLORS["text_muted"],
                                text_align="center",
                                max_width="400px",
                            ),
                            rx.button(
                                rx.hstack(rx.text("🔬"), rx.text("Go to Workspace"), spacing="2"),
                                on_click=AppState.set_active_tab("workspace"),
                                background=f"linear-gradient(135deg, {COLORS['accent']}, {COLORS['accent_light']})",
                                color="white",
                                font_weight="600",
                                padding="0.75rem 1.5rem",
                                border_radius=RADIUS["md"],
                                border="none",
                                cursor="pointer",
                                margin_top="1rem",
                            ),
                            spacing="3",
                            align="center",
                        ),
                        padding_y="5rem",
                    ),
                ),

                spacing="5",
                align="start",
                width="100%",
            ),
            width="100%",
        ),
        rx.fragment(),
    )
