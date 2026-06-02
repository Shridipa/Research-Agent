"""
Markdown rendering and conversion utilities.
"""
import markdown as md_lib


def to_html(markdown_text: str) -> str:
    """Convert markdown to HTML with common extensions."""
    return md_lib.markdown(
        markdown_text,
        extensions=["extra", "codehilite", "toc", "tables"],
    )


def wrap_in_document(title: str, html_body: str) -> str:
    """Wrap HTML content in a full document template."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <style>
    body {{ font-family: 'Segoe UI', sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; color: #1a1a2e; line-height: 1.7; }}
    h1,h2,h3 {{ color: #16213e; }}
    a {{ color: #0f3460; }}
    code {{ background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }}
    pre {{ background: #1a1a2e; color: #e0e0e0; padding: 16px; border-radius: 8px; overflow-x: auto; }}
    blockquote {{ border-left: 4px solid #0f3460; margin: 0; padding-left: 16px; color: #555; }}
    table {{ border-collapse: collapse; width: 100%; }}
    th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: left; }}
    th {{ background: #16213e; color: white; }}
  </style>
</head>
<body>
{html_body}
</body>
</html>"""
