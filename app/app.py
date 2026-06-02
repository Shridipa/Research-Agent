"""
Main Reflex Application Entry Point.
Assembles all pages into the single-page app using Reflex's routing system.
"""
import reflex as rx

from app.ui.state.app_state import AppState
from app.ui.styles.theme import COLORS, GLOBAL_CSS
from app.ui.layouts.main_layout import main_layout
from app.ui.pages.index import index_page
from app.ui.pages.workspace import workspace_page
from app.ui.pages.report_viewer import report_viewer_page
from app.ui.pages.history import history_page
from app.ui.pages.settings import settings_page
from app.services.storage_service import init_db


def app_root() -> rx.Component:
    """
    Root component that renders all pages based on active_tab state.
    This single-page approach avoids URL routing and keeps state in sync.
    """
    return rx.box(
        # Inject global CSS
        rx.html(f"<style>{GLOBAL_CSS}</style>"),
        main_layout(
            rx.box(
                # Landing + Workspace (shown when tab = "workspace")
                index_page(),
                workspace_page(),
                # Report viewer
                report_viewer_page(),
                # History
                history_page(),
                # Settings
                settings_page(),
                width="100%",
            )
        ),
        background=COLORS["bg_deep"],
        min_height="100vh",
    )


app = rx.App(
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap"
    ],
)

# Add the single page
app.add_page(
    app_root,
    route="/",
    title="AI Research Assistant | Multi-Agent Platform",
    description="A multi-agent AI research platform powered by OpenAI and Olostep.",
)

# Initialize the database on startup
init_db()
