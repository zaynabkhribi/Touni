"""Look and feel of Touni.

Colors: flag red, Sidi Bou Said blue, jasmine yellow. Details: a zellige-style star pattern,
a studded Tunisian door, Kufic-inspired lettering (Reem Kufi) and the Tunisian greeting "Aslema".
"""
import html
import math
import re
from urllib.parse import quote

import streamlit as st


def _star_points(cx: float, cy: float, outer: float, inner: float) -> str:
    pts = []
    for i in range(10):
        radius = outer if i % 2 == 0 else inner
        angle = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{cx + radius * math.cos(angle):.2f},{cy + radius * math.sin(angle):.2f}")
    return " ".join(pts)


# Touni's avatar: a red disc with a white disc, a red crescent and a red star.
AVATAR_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'>"
    "<circle cx='32' cy='32' r='32' fill='#E70013'/>"
    "<circle cx='32' cy='32' r='19' fill='#FFFFFF'/>"
    "<circle cx='30' cy='32' r='13.5' fill='#E70013'/>"
    "<circle cx='33.6' cy='32' r='11' fill='#FFFFFF'/>"
    f"<polygon points='{_star_points(35.5, 32, 6.2, 2.5)}' fill='#E70013'/>"
    "</svg>"
)


def _tile(background: str, stroke_opacity: str) -> str:
    """One zellige-style tile: a square and a turned square make an eight-point star."""
    return (
        "<svg xmlns='http://www.w3.org/2000/svg' width='48' height='48' viewBox='0 0 48 48'>"
        f"{background}"
        f"<g fill='none' stroke='#FFFFFF' stroke-opacity='{stroke_opacity}' stroke-width='1.2'>"
        "<rect x='10' y='10' width='28' height='28'/>"
        "<rect x='10' y='10' width='28' height='28' transform='rotate(45 24 24)'/></g>"
        "<rect x='21' y='21' width='6' height='6' fill='#E70013' transform='rotate(45 24 24)'/>"
        "</svg>"
    )


def _data_uri(svg: str) -> str:
    return "data:image/svg+xml;utf8," + quote(svg)


def _door_svg() -> str:
    """A studded door under an arch, as seen in Sidi Bou Said."""
    studs = []
    for row in range(5):
        for col in range(4):
            studs.append(f"<circle cx='{24 + col * 14}' cy='{62 + row * 14}' r='2' fill='#F2B632'/>")
    return (
        "<svg class='door' xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 140' aria-hidden='true'>"
        "<path d='M8 140 V52 A42 42 0 0 1 92 52 V140 Z' fill='#0B2E5C' stroke='#FFFFFF' stroke-width='3'/>"
        "<path d='M18 140 V54 A32 32 0 0 1 82 54 V140 Z' fill='none' stroke='#F2B632' stroke-width='1.5'/>"
        "<line x1='50' y1='24' x2='50' y2='140' stroke='#FFFFFF' stroke-opacity='.5' stroke-width='1.5'/>"
        + "".join(studs)
        + "</svg>"
    )


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&family=Reem+Kufi:wght@500;700&display=swap');

:root {
  --blue: #1E5AA8;
  --blue-deep: #0F3A73;
  --blue-soft: #EAF1FA;
  --blue-line: #CFDDF0;
  --red: #E70013;
  --sun: #F2B632;
  --sun-soft: #FFF4D6;
  --ink: #16243A;
  --muted: #5B6B82;
  --paper: #FFFFFF;
  --ground: #F5F8FC;
}

html, body, .stApp, .stApp * { font-family: 'Cairo', system-ui, -apple-system, 'Segoe UI', sans-serif; }
.stApp { background: var(--ground); color: var(--ink); }
.stApp [data-testid="stIconMaterial"], .stApp .material-icons { font-family: 'Material Symbols Rounded', 'Material Icons' !important; }

/* Streamlit chrome */
#MainMenu, footer, [data-testid="stDecoration"], [data-testid="stToolbarActions"], [data-testid="stMainMenu"],
[data-testid="stAppDeployButton"], .stDeployButton { display: none !important; }
/* The button that reopens a collapsed sidebar lives inside stToolbar, so the toolbar itself must stay. */
[data-testid="stExpandSidebarButton"] { color: var(--blue-deep); }
[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 860px; padding-top: 1.2rem; padding-bottom: 6rem; }

/* Hero */
.hero {
  position: relative; overflow: hidden; color: #fff;
  background: linear-gradient(135deg, var(--blue) 0%, var(--blue-deep) 100%);
  border-radius: 20px 20px 0 0;
}
.hero::before {
  content: ""; position: absolute; inset: 0; opacity: .22;
  background-image: url("__TILE_LIGHT__");
}
.hero-inner { position: relative; display: flex; align-items: center; gap: 1.1rem; padding: 1.6rem 1.8rem 1.5rem; }
.hero-avatar { flex: 0 0 auto; width: 74px; height: 74px; border-radius: 50%; background: url("__AVATAR__") center / cover; box-shadow: 0 0 0 4px rgba(255,255,255,.9); }
.hero-text { min-width: 0; flex: 1 1 auto; }
.hello { font-size: .95rem; letter-spacing: .02em; color: var(--sun); font-weight: 600; }
.hero-title { font-family: 'Reem Kufi', 'Cairo', sans-serif !important; font-weight: 700; font-size: 2.7rem; line-height: 1.05; margin: .1rem 0 .2rem; }
.hero-title .ar { font-size: 1.7rem; font-weight: 500; opacity: .85; margin-left: .6rem; }
.hero-tagline { margin: 0; font-size: 1rem; color: #E6EEF9; max-width: 34ch; }
.door { flex: 0 0 auto; width: 74px; height: auto; margin-left: auto; margin-bottom: -1.5rem; }
.zellige-band { height: 16px; background-image: url("__TILE_SOLID__"); background-size: 32px 32px; border-radius: 0 0 20px 20px; margin-bottom: 1.2rem; }

/* Welcome card */
.welcome { background: var(--paper); border: 1px solid var(--blue-line); border-radius: 16px; padding: 1rem 1.2rem; margin-bottom: .8rem; }
.welcome b { color: var(--blue-deep); }
.welcome p { margin: 0; color: var(--muted); }

/* Buttons (suggestions, clear history) */
.stButton > button {
  border-radius: 999px; border: 1px solid var(--blue-line); background: var(--paper); color: var(--blue-deep);
  font-weight: 600; padding: .45rem 1rem; transition: background .15s, border-color .15s;
}
.stButton > button:hover { background: var(--blue-soft); border-color: var(--blue); color: var(--blue-deep); }
.stButton > button:focus-visible { outline: 3px solid var(--sun); outline-offset: 2px; }

/* Chat messages */
[data-testid="stChatMessage"] { background: transparent; padding: .35rem 0; gap: .7rem; align-items: flex-start; }
[data-testid="stChatMessageAvatarAssistant"] {
  background: url("__AVATAR__") center / cover no-repeat !important; border-radius: 50%; color: transparent;
}
[data-testid="stChatMessageAvatarAssistant"] * { opacity: 0; }
[data-testid="stChatMessageAvatarUser"] { background: var(--sun) !important; color: var(--blue-deep) !important; border-radius: 50%; }
[data-testid="stChatMessageContent"] {
  background: var(--paper); border: 1px solid var(--blue-line); border-radius: 4px 18px 18px 18px;
  padding: .8rem 1rem; box-shadow: 0 1px 2px rgba(15, 58, 115, .06); min-width: 0;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) { flex-direction: row-reverse; }
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] {
  background: var(--blue); border-color: var(--blue); border-radius: 18px 4px 18px 18px;
  flex: 0 1 auto !important; width: fit-content; max-width: 80%; margin: 0 !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) [data-testid="stChatMessageContent"] * { color: #fff; }

/* Citations, sources, refusal */
sup.cite {
  display: inline-block; min-width: 1.15em; padding: 0 .3em; margin: 0 .1em; border-radius: 999px;
  background: var(--red); color: #fff; font-size: .68em; font-weight: 700; text-align: center; vertical-align: super; line-height: 1.5;
}
.sources { display: flex; flex-wrap: wrap; align-items: center; gap: .4rem; margin-top: .7rem; padding-top: .6rem; border-top: 1px dashed var(--blue-line); }
.sources-title { font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-right: .2rem; }
.chip {
  display: inline-flex; align-items: center; gap: .4rem; padding: .15rem .65rem .15rem .2rem; border-radius: 999px;
  background: var(--blue-soft); border: 1px solid var(--blue-line); color: var(--blue-deep) !important;
  font-size: .8rem; font-weight: 600; text-decoration: none !important;
}
a.chip:hover { background: #dbe8f8; border-color: var(--blue); }
.chip .n { display: inline-flex; align-items: center; justify-content: center; width: 1.35rem; height: 1.35rem; border-radius: 50%; background: var(--red); color: #fff; font-size: .72rem; }
.webnote { background: var(--blue-soft); border: 1px solid var(--blue-line); border-radius: 10px; padding: .55rem .8rem; margin-bottom: .7rem; color: var(--blue-deep); font-size: .92rem; }
.webnote .tag { display: inline-block; margin-right: .5rem; padding: .05rem .6rem; border-radius: 999px; background: var(--sun); color: var(--ink); font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; }
.refusal { background: var(--sun-soft); border: 1px solid #F0D58A; border-radius: 10px; padding: .6rem .8rem; color: #6B4E00; }

/* Sidebar */
[data-testid="stSidebar"] { background: var(--paper); border-right: 1px solid var(--blue-line); }
[data-testid="stSidebar"]::before { content: ""; display: block; height: 16px; background-image: url("__TILE_SOLID__"); background-size: 32px 32px; }
.side-title { font-family: 'Reem Kufi', 'Cairo', sans-serif !important; font-size: 1.4rem; font-weight: 700; color: var(--blue-deep); margin: .2rem 0 .4rem; }

/* Chat input */
[data-testid="stChatInput"] { border-radius: 28px; border: 1.5px solid var(--blue-line); background: var(--paper); box-shadow: 0 4px 14px rgba(15, 58, 115, .10); }
[data-testid="stChatInput"]:focus-within { border-color: var(--blue); box-shadow: 0 4px 16px rgba(30, 90, 168, .22); }

@media (max-width: 640px) {
  .door { display: none; }
  .hero-inner { padding: 1.2rem 1.1rem; }
  .hero-avatar { width: 58px; height: 58px; }
  .hero-title { font-size: 2.1rem; }
  .hero-title .ar { font-size: 1.35rem; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
"""


def apply_theme() -> None:
    avatar = _data_uri(AVATAR_SVG)
    solid = _data_uri(_tile("<rect width='48' height='48' fill='#1E5AA8'/>", ".55"))
    light = _data_uri(_tile("", ".9"))
    css = CSS.replace("__AVATAR__", avatar).replace("__TILE_SOLID__", solid).replace("__TILE_LIGHT__", light)
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def hero_html() -> str:
    return (
        "<div class='hero'><div class='hero-inner'>"
        "<div class='hero-avatar' role='img' aria-label='Touni'></div>"
        "<div class='hero-text'>"
        "<div class='hello'>عسلامة · Aslema</div>"
        "<div class='hero-title'>Touni<span class='ar'>توني</span></div>"
        "<p class='hero-tagline'>Votre guide pour découvrir la Tunisie : Sousse, Djerba, Tozeur et sa cuisine.</p>"
        "</div>"
        f"{_door_svg()}"
        "</div></div><div class='zellige-band'></div>"
    )


def format_answer(text: str) -> str:
    """Escape the answer, then turn [1] citations into small red badges."""
    return re.sub(r"\[(\d+)\]", r"<sup class='cite'>\1</sup>", html.escape(text))


def sources_html(sources: list[dict], urls: dict) -> str:
    """Source chips: a numbered badge and file, page. A chip is a link when the file has a URL."""
    if not sources:
        return ""
    chips = []
    for s in sources:
        if "page" not in s and s.get("url", "").startswith(("http://", "https://")):  # a web result
            title = s["source"] if len(s["source"]) <= 40 else s["source"][:39] + "…"
            href = html.escape(s["url"], quote=True)
            chips.append(
                f"<a class='chip' href='{href}' target='_blank' rel='noopener'>"
                f"<span class='n'>{s['ref']}</span>{html.escape(title)}</a>"
            )
            continue
        label = f"{html.escape(s['source'])} · p. {s['page']}"
        badge = f"<span class='n'>{s['ref']}</span>"
        url = urls.get(s["source"])
        if url:
            href = html.escape(f"{url}#page={s['page']}", quote=True)
            chips.append(f"<a class='chip' href='{href}' target='_blank' rel='noopener'>{badge}{label}</a>")
        else:
            chips.append(f"<span class='chip'>{badge}{label}</span>")
    return "<div class='sources'><span class='sources-title'>Sources</span>" + "".join(chips) + "</div>"


def web_notice_html(notice: str) -> str:
    """Banner shown above an answer that came from a web search and not from the documents."""
    return f"<div class='webnote'><span class='tag'>Recherche web</span>{html.escape(notice)}</div>"