"""
Main Layout: Wraps all pages with the sidebar and content area.
"""
import reflex as rx
from app.ui.components.sidebar import sidebar
from app.ui.styles.theme import COLORS


def main_layout(content: rx.Component) -> rx.Component:
    return rx.box(
        sidebar(),
        rx.box(
            content,
            margin_left="240px",
            min_height="100vh",
            background=COLORS["bg_deep"],
            padding="2rem",
        ),
        background=COLORS["bg_deep"],
        min_height="100vh",
        position="relative",
    )
