"""
History Page: Displays past research sessions with filter and load capability.
"""
import reflex as rx
from app.ui.state.app_state import AppState, HistoryItem
from app.ui.styles.theme import COLORS, RADIUS, SHADOWS


def status_badge(status: str) -> rx.Component:
    color_map = {
        "completed": COLORS["success"],
        "running": COLORS["warning"],
        "failed": COLORS["error"],
        "pending": COLORS["text_muted"],
    }
    color = color_map.get(status, COLORS["text_muted"])
    return rx.box(
        rx.text(status.title(), font_size="0.7rem", font_weight="600"),
        padding="0.2rem 0.6rem",
        border_radius=RADIUS["full"],
        background=f"rgba({color.strip('#')},0.15)",
        color=color,
        border=f"1px solid {color}40",
    )


def history_row(item: HistoryItem) -> rx.Component:
    return rx.box(
        rx.hstack(
            rx.vstack(
                rx.text(item.query, font_size="0.9rem", font_weight="500", color=COLORS["text_primary"], no_of_lines=1),
                rx.hstack(
                    rx.text(item.created_at, font_size="0.75rem", color=COLORS["text_muted"]),
                    rx.text("•", color=COLORS["text_muted"], font_size="0.75rem"),
                    rx.text(f"Score: {item.score:.2f}", font_size="0.75rem", color=COLORS["text_muted"]),
                    spacing="1",
                    align="center",
                ),
                spacing="1",
                align="start",
                flex="1",
            ),
            rx.hstack(
                status_badge(item.status),
                rx.button(
                    rx.text("View →", font_size="0.8rem"),
                    on_click=AppState.load_history_item(item.trace_id),
                    background="rgba(120,87,255,0.15)",
                    color=COLORS["accent_light"],
                    border=f"1px solid {COLORS['border_bright']}",
                    border_radius=RADIUS["md"],
                    padding="0.4rem 0.85rem",
                    cursor="pointer",
                    _hover={"background": "rgba(120,87,255,0.3)"},
                    transition="all 0.2s ease",
                ),
                spacing="2",
                align="center",
            ),
            justify="between",
            align="center",
            width="100%",
        ),
        padding="1rem 1.25rem",
        background=COLORS["bg_card"],
        border=f"1px solid {COLORS['border']}",
        border_radius=RADIUS["md"],
        _hover={"border_color": COLORS["border_bright"]},
        transition="border-color 0.2s ease",
        class_name="fade-in",
    )


def history_page() -> rx.Component:
    return rx.cond(
        AppState.active_tab == "history",
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        rx.heading("Research History", font_size="1.5rem", font_weight="700", color=COLORS["text_primary"]),
                        rx.text("All previous research sessions", font_size="0.875rem", color=COLORS["text_secondary"]),
                        spacing="1",
                        align="start",
                    ),
                    rx.button(
                        rx.hstack(rx.text("🔄"), rx.text("Refresh"), spacing="2"),
                        on_click=AppState.load_history,
                        background="rgba(255,255,255,0.06)",
                        color=COLORS["text_secondary"],
                        border=f"1px solid {COLORS['border']}",
                        border_radius=RADIUS["md"],
                        padding="0.6rem 1rem",
                        cursor="pointer",
                        _hover={"border_color": COLORS["border_bright"]},
                        transition="all 0.2s ease",
                    ),
                    justify="between",
                    align="start",
                    width="100%",
                ),
                rx.cond(
                    AppState.history.length() == 0,
                    rx.center(
                        rx.vstack(
                            rx.text("📚", font_size="3rem"),
                            rx.text("No research sessions yet.", font_size="1rem", color=COLORS["text_muted"]),
                            rx.text("Start your first research from the Workspace.", font_size="0.85rem", color=COLORS["text_muted"]),
                            spacing="2",
                            align="center",
                        ),
                        padding_y="4rem",
                    ),
                    rx.vstack(
                        rx.foreach(AppState.history, history_row),
                        spacing="2",
                        width="100%",
                    ),
                ),
                spacing="5",
                align="start",
                width="100%",
            ),
            width="100%",
            on_mount=AppState.load_history,
        ),
        rx.fragment(),
    )
