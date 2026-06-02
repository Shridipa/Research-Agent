"""
Settings Page: API key configuration, model selection, and export preferences.
"""
import reflex as rx
from app.ui.state.app_state import AppState
from app.ui.styles.theme import COLORS, RADIUS, SHADOWS


def settings_section(title: str, children: list) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(title, font_size="1rem", font_weight="700", color=COLORS["text_primary"]),
            rx.divider(border_color=COLORS["border"]),
            *children,
            spacing="3",
            align="start",
            width="100%",
        ),
        padding="1.75rem",
        background=COLORS["bg_card"],
        border=f"1px solid {COLORS['border']}",
        border_radius=RADIUS["lg"],
        width="100%",
    )


def settings_row(label: str, description: str, control: rx.Component) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(label, font_size="0.9rem", font_weight="500", color=COLORS["text_primary"]),
            rx.text(description, font_size="0.8rem", color=COLORS["text_muted"]),
            spacing="1",
            align="start",
            flex="1",
        ),
        control,
        justify="between",
        align="center",
        width="100%",
        padding_y="0.5rem",
    )


def settings_page() -> rx.Component:
    return rx.cond(
        AppState.active_tab == "settings",
        rx.box(
            rx.vstack(
                rx.vstack(
                    rx.heading("Settings", font_size="1.5rem", font_weight="700", color=COLORS["text_primary"]),
                    rx.text("Configure your AI research platform", font_size="0.875rem", color=COLORS["text_secondary"]),
                    spacing="1",
                    align="start",
                ),

                settings_section("Model Configuration", [
                    settings_row(
                        "OpenAI Model",
                        "Select the model used for all agents",
                        rx.select(
                            ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
                            value=AppState.selected_model,
                            on_change=AppState.set_selected_model,
                            background=COLORS["bg_dark"],
                            color=COLORS["text_primary"],
                            border=f"1px solid {COLORS['border']}",
                            border_radius=RADIUS["md"],
                            padding="0.5rem 0.75rem",
                        ),
                    ),
                    settings_row(
                        "Research Depth",
                        "Default number of research iterations",
                        rx.hstack(
                            *[
                                rx.button(
                                    str(d),
                                    on_click=AppState.set_depth(str(d)),
                                    padding="0.4rem 0.85rem",
                                    border_radius=RADIUS["full"],
                                    background=rx.cond(
                                        AppState.research_depth == d,
                                        COLORS["accent"],
                                        "rgba(255,255,255,0.06)",
                                    ),
                                    color=rx.cond(AppState.research_depth == d, "white", COLORS["text_muted"]),
                                    border="none",
                                    cursor="pointer",
                                    font_size="0.85rem",
                                )
                                for d in [1, 2, 3, 4, 5]
                            ],
                            spacing="1",
                        ),
                    ),
                ]),

                settings_section("Export Settings", [
                    settings_row(
                        "Auto-Export PDF",
                        "Automatically generate a PDF after each research session",
                        rx.switch(
                            checked=AppState.export_pdf_enabled,
                            on_change=AppState.set_export_pdf_enabled,
                            color_scheme="violet",
                        ),
                    ),
                ]),

                settings_section("API Configuration", [
                    rx.box(
                        rx.vstack(
                            rx.text(
                                "Configure your API keys in the ",
                                rx.code(".env", background="rgba(120,87,255,0.2)", padding="0 4px", border_radius="4px"),
                                " file at the project root.",
                                font_size="0.875rem",
                                color=COLORS["text_secondary"],
                            ),
                            rx.code_block(
                                "OPENAI_API_KEY=your_key_here\nOLOSTEP_API_KEY=your_key_here",
                                language="bash",
                                background="rgba(0,0,0,0.4)",
                                border=f"1px solid {COLORS['border']}",
                                border_radius=RADIUS["md"],
                                padding="1rem",
                                font_size="0.8rem",
                                width="100%",
                            ),
                            spacing="3",
                        ),
                    ),
                ]),

                spacing="5",
                align="start",
                width="100%",
                max_width="720px",
            ),
            width="100%",
        ),
        rx.fragment(),
    )
