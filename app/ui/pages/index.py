"""
Landing / Index Page: Hero section with demo animation, feature cards, and CTA.
"""
import reflex as rx
from app.ui.state.app_state import AppState
from app.ui.styles.theme import COLORS, RADIUS, SHADOWS


def feature_card(icon: str, title: str, desc: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(icon, font_size="2rem"),
            rx.text(title, font_size="1rem", font_weight="700", color=COLORS["text_primary"]),
            rx.text(desc, font_size="0.85rem", color=COLORS["text_secondary"], text_align="center", line_height="1.6"),
            spacing="3",
            align="center",
        ),
        padding="1.75rem",
        background=COLORS["bg_card"],
        border=f"1px solid {COLORS['border']}",
        border_radius=RADIUS["lg"],
        box_shadow=SHADOWS["card"],
        _hover={
            "border_color": COLORS["border_bright"],
            "box_shadow": SHADOWS["glow"],
            "transform": "translateY(-4px)",
        },
        transition="all 0.3s ease",
        text_align="center",
        flex="1",
        min_width="200px",
    )


def index_page() -> rx.Component:
    return rx.cond(
        AppState.active_tab == "workspace",
        rx.box(
            rx.vstack(
                # ── Hero ─────────────────────────────────────────────────────────
                rx.center(
                    rx.vstack(
                        rx.box(
                            rx.text("⚗️", font_size="4rem"),
                            background=f"radial-gradient(circle, {COLORS['accent_glow']}, transparent 70%)",
                            padding="1rem",
                            border_radius="50%",
                            display="inline-block",
                        ),
                        rx.heading(
                            "Multi-Agent AI Research",
                            font_size="clamp(2rem, 4vw, 3.5rem)",
                            font_weight="800",
                            background=f"linear-gradient(135deg, {COLORS['text_primary']}, {COLORS['accent_light']})",
                            background_clip="text",
                            color="transparent",
                            text_align="center",
                            line_height="1.2",
                        ),
                        rx.text(
                            "Powered by multiple specialized AI agents, Olostep web intelligence,\n"
                            "and OpenAI — delivering deep, structured research reports in minutes.",
                            font_size="1.1rem",
                            color=COLORS["text_secondary"],
                            text_align="center",
                            max_width="640px",
                            line_height="1.7",
                        ),
                        spacing="5",
                        align="center",
                    ),
                    padding_y="4rem",
                ),

                # ── Query Input Card ───────────────────────────────────────────
                rx.box(
                    rx.vstack(
                        rx.text(
                            "What would you like to research?",
                            font_size="0.9rem",
                            font_weight="600",
                            color=COLORS["text_secondary"],
                        ),
                        rx.hstack(
                            rx.input(
                                placeholder="e.g. The impact of quantum computing on modern cryptography...",
                                value=AppState.query,
                                on_change=AppState.set_query,
                                on_key_down=lambda e: rx.cond(
                                    e == "Enter",
                                    AppState.start_research,
                                    rx.noop(),
                                ),
                                background="rgba(255,255,255,0.05)",
                                border=f"1px solid {COLORS['border']}",
                                border_radius=RADIUS["md"],
                                color=COLORS["text_primary"],
                                padding="0.9rem 1.25rem",
                                font_size="1rem",
                                flex="1",
                                _focus={
                                    "border_color": COLORS["accent"],
                                    "box_shadow": f"0 0 0 3px {COLORS['accent_glow']}",
                                    "outline": "none",
                                },
                                _placeholder={"color": COLORS["text_muted"]},
                            ),
                            rx.button(
                                rx.cond(
                                    AppState.is_researching,
                                    rx.hstack(
                                        rx.spinner(color=COLORS["text_primary"], size="2"),
                                        rx.text("Researching..."),
                                        spacing="2",
                                    ),
                                    rx.hstack(
                                        rx.text("🔍"),
                                        rx.text("Research"),
                                        spacing="2",
                                    ),
                                ),
                                on_click=AppState.start_research,
                                disabled=AppState.is_researching,
                                background=f"linear-gradient(135deg, {COLORS['accent']}, {COLORS['accent_light']})",
                                color="white",
                                font_weight="600",
                                padding="0.9rem 1.75rem",
                                border_radius=RADIUS["md"],
                                border="none",
                                cursor="pointer",
                                box_shadow=SHADOWS["button"],
                                _hover={"opacity": "0.9", "transform": "scale(1.02)"},
                                transition="all 0.2s ease",
                                white_space="nowrap",
                            ),
                            spacing="3",
                            width="100%",
                        ),

                        # Depth selector
                        rx.hstack(
                            rx.text("Research Depth:", font_size="0.85rem", color=COLORS["text_muted"]),
                            *[
                                rx.button(
                                    rx.text(str(d), font_size="0.85rem"),
                                    on_click=AppState.set_depth(str(d)),
                                    padding="0.35rem 0.85rem",
                                    border_radius=RADIUS["full"],
                                    background=rx.cond(
                                        AppState.research_depth == d,
                                        COLORS["accent"],
                                        "rgba(255,255,255,0.06)",
                                    ),
                                    color=rx.cond(
                                        AppState.research_depth == d,
                                        "white",
                                        COLORS["text_muted"],
                                    ),
                                    border="none",
                                    cursor="pointer",
                                    _hover={"background": COLORS["accent_light"], "color": "white"},
                                    transition="all 0.2s ease",
                                )
                                for d in [1, 2, 3, 4, 5]
                            ],
                            rx.text(
                                rx.cond(AppState.research_depth <= 2, "Quick", rx.cond(AppState.research_depth <= 3, "Standard", "Deep")),
                                font_size="0.75rem",
                                color=COLORS["accent_light"],
                                font_weight="500",
                            ),
                            spacing="2",
                            align="center",
                            flex_wrap="wrap",
                        ),

                        # Error message
                        rx.cond(
                            AppState.error_message != "",
                            rx.box(
                                rx.hstack(
                                    rx.text("⚠️"),
                                    rx.text(AppState.error_message, font_size="0.875rem", color=COLORS["error"]),
                                    spacing="2",
                                ),
                                padding="0.75rem 1rem",
                                background="rgba(239,68,68,0.1)",
                                border=f"1px solid rgba(239,68,68,0.3)",
                                border_radius=RADIUS["md"],
                            ),
                            rx.fragment(),
                        ),

                        spacing="4",
                        width="100%",
                    ),
                    padding="2rem",
                    background=COLORS["bg_card"],
                    border=f"1px solid {COLORS['border']}",
                    border_radius=RADIUS["xl"],
                    box_shadow=SHADOWS["card"],
                    max_width="860px",
                    width="100%",
                ),

                # ── Feature Cards ──────────────────────────────────────────────
                rx.flex(
                    feature_card("🧠", "6 AI Agents", "Planner, Judge, Analyst, Summarizer, Manager, Citation agents working in concert"),
                    feature_card("🌐", "Web Intelligence", "Live web search and scraping via Olostep APIs for real-time information"),
                    feature_card("⚖️", "Quality Scoring", "Judge agent evaluates evidence with 0.85 threshold — deep research if insufficient"),
                    feature_card("📄", "PDF & Markdown", "Professional styled reports exported in both formats instantly"),
                    gap="1rem",
                    flex_wrap="wrap",
                    max_width="860px",
                    width="100%",
                ),

                # Example queries
                rx.box(
                    rx.vstack(
                        rx.text("Try these examples:", font_size="0.8rem", color=COLORS["text_muted"], font_weight="500"),
                        rx.flex(
                            *[
                                rx.button(
                                    rx.text(q, font_size="0.8rem"),
                                    on_click=AppState.set_query(q),
                                    background="rgba(255,255,255,0.04)",
                                    color=COLORS["text_secondary"],
                                    border=f"1px solid {COLORS['border']}",
                                    border_radius=RADIUS["full"],
                                    padding="0.4rem 0.9rem",
                                    cursor="pointer",
                                    _hover={"border_color": COLORS["accent_light"], "color": COLORS["accent_light"]},
                                    transition="all 0.2s ease",
                                )
                                for q in [
                                    "Impact of AI on software engineering jobs 2025",
                                    "How does RAG compare to fine-tuning LLMs?",
                                    "Future of quantum computing in cybersecurity",
                                    "Best practices for production LLM deployment",
                                ]
                            ],
                            gap="0.5rem",
                            flex_wrap="wrap",
                        ),
                        spacing="2",
                    ),
                    max_width="860px",
                    width="100%",
                ),

                spacing="6",
                align="center",
                width="100%",
            ),
            width="100%",
        ),
        rx.fragment(),
    )
