import reflex as rx
from reflex_base.plugins.sitemap import SitemapPlugin

config = rx.Config(
    app_name="app",
    db_url="sqlite:///research.db",
    env=rx.Env.DEV,
    plugins=[
        rx.plugins.RadixThemesPlugin(),
    ],
    disable_plugins=[SitemapPlugin],
)
