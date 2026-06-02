"""
Theme & Design System: Color palette, typography, and shared style constants for the UI.
"""

# ── Color Palette ──────────────────────────────────────────────────────────────
COLORS = {
    "bg_deep":       "#0a0a0f",
    "bg_dark":       "#0d0d1a",
    "bg_card":       "#12121f",
    "bg_glass":      "rgba(255,255,255,0.04)",
    "border":        "rgba(255,255,255,0.08)",
    "border_bright": "rgba(120,87,255,0.4)",
    "accent":        "#7857ff",
    "accent_light":  "#9b7cff",
    "accent_glow":   "rgba(120,87,255,0.25)",
    "success":       "#22c55e",
    "warning":       "#f59e0b",
    "error":         "#ef4444",
    "info":          "#38bdf8",
    "text_primary":  "#f0f0f8",
    "text_secondary":"#a0a0b8",
    "text_muted":    "#606078",
}

# ── Typography ─────────────────────────────────────────────────────────────────
FONTS = {
    "sans": "'Inter', 'Segoe UI', system-ui, sans-serif",
    "mono": "'JetBrains Mono', 'Fira Code', 'Consolas', monospace",
}

# ── Spacing & Radius ───────────────────────────────────────────────────────────
RADIUS = {
    "sm": "8px",
    "md": "12px",
    "lg": "16px",
    "xl": "24px",
    "full": "9999px",
}

# ── Shadows ────────────────────────────────────────────────────────────────────
SHADOWS = {
    "card":   "0 4px 24px rgba(0,0,0,0.4)",
    "glow":   "0 0 40px rgba(120,87,255,0.15)",
    "button": "0 4px 16px rgba(120,87,255,0.35)",
}

# ── Global CSS ─────────────────────────────────────────────────────────────────
GLOBAL_CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

*, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}

:root {{
  --bg-deep:       {COLORS['bg_deep']};
  --bg-dark:       {COLORS['bg_dark']};
  --bg-card:       {COLORS['bg_card']};
  --accent:        {COLORS['accent']};
  --accent-light:  {COLORS['accent_light']};
  --accent-glow:   {COLORS['accent_glow']};
  --success:       {COLORS['success']};
  --warning:       {COLORS['warning']};
  --error:         {COLORS['error']};
  --info:          {COLORS['info']};
  --text-primary:  {COLORS['text_primary']};
  --text-secondary:{COLORS['text_secondary']};
  --text-muted:    {COLORS['text_muted']};
  --border:        {COLORS['border']};
  --border-bright: {COLORS['border_bright']};
  --radius-md:     {RADIUS['md']};
  --radius-lg:     {RADIUS['lg']};
  --shadow-card:   {SHADOWS['card']};
}}

html, body {{
  background: var(--bg-deep);
  color: var(--text-primary);
  font-family: {FONTS['sans']};
  min-height: 100vh;
  scroll-behavior: smooth;
  -webkit-font-smoothing: antialiased;
}}

/* Scrollbar */
::-webkit-scrollbar {{ width: 6px; height: 6px; }}
::-webkit-scrollbar-track {{ background: transparent; }}
::-webkit-scrollbar-thumb {{ background: rgba(120,87,255,0.3); border-radius: 9999px; }}
::-webkit-scrollbar-thumb:hover {{ background: rgba(120,87,255,0.6); }}

/* Prose styles for rendered markdown */
.prose h1 {{ font-size: 2rem; font-weight: 800; margin-bottom: 0.75rem; color: var(--text-primary); }}
.prose h2 {{ font-size: 1.5rem; font-weight: 700; margin: 2rem 0 0.75rem; color: var(--text-primary); border-bottom: 1px solid var(--border); padding-bottom: 0.5rem; }}
.prose h3 {{ font-size: 1.2rem; font-weight: 600; margin: 1.5rem 0 0.5rem; color: var(--accent-light); }}
.prose p  {{ line-height: 1.8; margin-bottom: 1rem; color: var(--text-secondary); }}
.prose ul {{ padding-left: 1.5rem; margin-bottom: 1rem; }}
.prose li {{ line-height: 1.8; color: var(--text-secondary); margin-bottom: 0.25rem; }}
.prose a  {{ color: var(--accent-light); text-decoration: underline; }}
.prose code {{ background: rgba(120,87,255,0.15); padding: 2px 6px; border-radius: 4px; font-family: {FONTS['mono']}; font-size: 0.875em; }}
.prose pre  {{ background: rgba(0,0,0,0.4); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 1.25rem; overflow-x: auto; margin-bottom: 1rem; }}
.prose blockquote {{ border-left: 3px solid var(--accent); padding-left: 1rem; color: var(--text-muted); font-style: italic; }}
.prose table {{ width: 100%; border-collapse: collapse; margin-bottom: 1rem; }}
.prose th {{ background: var(--bg-card); padding: 0.75rem 1rem; text-align: left; font-weight: 600; border: 1px solid var(--border); }}
.prose td {{ padding: 0.75rem 1rem; border: 1px solid var(--border); color: var(--text-secondary); }}

/* Animations */
@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
@keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.5; }} }}
@keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
@keyframes shimmer {{ 0% {{ background-position: -200% 0; }} 100% {{ background-position: 200% 0; }} }}

.fade-in {{ animation: fadeIn 0.3s ease forwards; }}
.pulse {{ animation: pulse 2s ease-in-out infinite; }}
.spin {{ animation: spin 1s linear infinite; }}

/* Glass card */
.glass {{
  background: var(--bg-glass, rgba(255,255,255,0.04));
  border: 1px solid var(--border);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
}}
"""
