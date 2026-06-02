"""
Sidebar Navigation Component.
"""
import reflex as rx
from app.ui.state.app_state import AppState
from app.ui.styles.theme import COLORS, RADIUS


def nav_item(label: str, icon: str, tab: str) -> rx.Component:
    is_active = AppState.active_tab == tab
    return rx.button(
        rx.hstack(
            rx.text(icon, font_size="1.1rem"),
            rx.text(label, font_size="0.875rem", font_weight="500"),
            spacing="3",
            align="center",
        ),
        on_click=AppState.set_active_tab(tab),
        width="100%",
        justify="start",
        padding="0.75rem 1rem",
        border_radius=RADIUS["md"],
        background=rx.cond(
            is_active,
            "rgba(120,87,255,0.2)",
            "transparent",
        ),
        color=rx.cond(is_active, COLORS["accent_light"], COLORS["text_secondary"]),
        border=rx.cond(
            is_active,
            f"1px solid {COLORS['border_bright']}",
            "1px solid transparent",
        ),
        _hover={
            "background": "rgba(120,87,255,0.1)",
            "color": COLORS["text_primary"],
        },
        cursor="pointer",
        transition="all 0.2s ease",
    )


def sidebar() -> rx.Component:
    return rx.box(
        # Logo / Branding
        rx.vstack(
            rx.hstack(
                rx.box(
                    rx.text("⚗", font_size="1.5rem"),
                    background=f"linear-gradient(135deg, {COLORS['accent']}, {COLORS['accent_light']})",
                    padding="0.5rem",
                    border_radius=RADIUS["md"],
                    display="flex",
                    align_items="center",
                    justify_content="center",
                ),
                rx.vstack(
                    rx.text(
                        "Research AI",
                        font_size="1rem",
                        font_weight="700",
                        color=COLORS["text_primary"],
                    ),
                    rx.text(
                        "Multi-Agent Platform",
                        font_size="0.7rem",
                        color=COLORS["text_muted"],
                    ),
                    spacing="0",
                    align="start",
                ),
                spacing="3",
                align="center",
            ),
            rx.divider(border_color=COLORS["border"], margin_y="1rem"),

            # Navigation
            rx.vstack(
                nav_item("Workspace", "🔬", "workspace"),
                nav_item("Report Viewer", "📄", "report"),
                nav_item("History", "📚", "history"),
                nav_item("Settings", "⚙️", "settings"),
                spacing="1",
                width="100%",
            ),

            rx.spacer(),
            rx.divider(border_color=COLORS["border"], margin_y="1rem"),

            # Status indicator
            rx.hstack(
                rx.box(
                    width="8px",
                    height="8px",
                    border_radius="50%",
                    background=rx.cond(
                        AppState.is_researching,
                        COLORS["warning"],
                        COLORS["success"],
                    ),
                    class_name=rx.cond(AppState.is_researching, "pulse", ""),
                ),
                rx.text(
                    rx.cond(AppState.is_researching, "Researching...", "Ready"),
                    font_size="0.8rem",
                    color=COLORS["text_muted"],
                ),
                spacing="2",
                align="center",
            ),
            spacing="0",
            height="100%",
            width="100%",
            padding="1.5rem",
        ),
        width="240px",
        min_height="100vh",
        background=COLORS["bg_card"],
        border_right=f"1px solid {COLORS['border']}",
        position="fixed",
        left="0",
        top="0",
        display="flex",
        flex_direction="column",
    )
