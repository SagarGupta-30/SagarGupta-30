"""Render the static profile panels. Adapted from Gh0st2222/wired-github-profile.
See WIRED-LICENSE.txt. Run with Python 3.10+ from any directory.
"""
from html import escape
from math import cos, radians, sin
from pathlib import Path
from textwrap import wrap
from xml.etree import ElementTree
import json

ROOT = Path(__file__).resolve().parents[1]
T = json.loads((ROOT / "theme.json").read_text(encoding="utf-8"))
P = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
BG, SKY, PANEL, SURFACE, TRACK = (T[k] for k in ("bg0", "bg1", "card_bg", "bar_bg", "track"))
EDGE, GRID, ACCENT, HIGHLIGHT = (T[k] for k in ("border", "grid", "accent", "accent2"))
GLITCH_A, GLITCH_B, GLOW = (T[k] for k in ("glitch_a", "glitch_b", "glow"))
TEXT, BRIGHT, MUTED = (T[k] for k in ("text", "text_hi", "muted"))
FONT = "Menlo, Consolas, 'Liberation Mono', 'DejaVu Sans Mono', monospace"


def text(x, y, value, size=17, color=BRIGHT, bold=False, anchor="start", spacing=0, attrs=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}"'
            f' font-weight="{700 if bold else 400}" text-anchor="{anchor}"'
            f' letter-spacing="{spacing}" {attrs}>{escape(str(value))}</text>\n')


def path(d, stroke=EDGE, width=1, fill="none", attrs=""):
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" {attrs}/>\n'


def rect(x, y, w, h, color, attrs=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {attrs}/>\n'


def circle(x, y, r, color, attrs=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" {attrs}/>\n'


def box(w, h, cut=16, color="url(#card)"):
    d = f"M1 {cut}L{cut} 1H{w-1}V{h-cut}L{w-cut} {h-1}H1Z"
    return (path(d, EDGE, 1.6, color)
            + path(f"M13 27V13H27 M{w-40} {h-13}h23", ACCENT, 2))


def panel(w, h, title, note=""):
    return (box(w, h)
            + text(30, 42, "// " + title.upper(), 20, ACCENT, True, spacing=2.2)
            + text(w-30, 41, note, 15, MUTED, anchor="end", spacing=1)
            + path(f"M28 60H{w-28}"))


def svg(name, width, height, body, label, css="", defs=""):
    """All animation is optional. The still frame carries the complete content."""
    gradient = ""
    if "url(#card)" in body:
        gradient = f'<linearGradient id="card" x2="1" y2="1"><stop stop-color="{PANEL}"/><stop offset="1" stop-color="{SURFACE}"/></linearGradient>'
    elif "url(#foot)" in body:
        gradient = f'<linearGradient id="foot" x2="0" y2="1"><stop stop-color="{PANEL}"/><stop offset="1" stop-color="{BG}"/></linearGradient>'
    scan = .36 if name.startswith("hero") else .28 if name.startswith("terminal") else .22
    header = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">
<title>{escape(label)}</title>
<defs>
{gradient}
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity="{scan}"/></pattern>
  <filter id="glow" x="-35%" y="-70%" width="170%" height="240%"><feGaussianBlur stdDeviation="3.4" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
{defs.strip()}
</defs>
<style>
text {{font-family:{FONT}}}
@media (prefers-reduced-motion:no-preference) {{
  .pulse {{animation:pulse 2.4s ease-in-out infinite alternate}}
  @keyframes pulse {{to {{opacity:.35}}}}
{css.strip()}
}}
</style>
'''
    data = header + body + "</svg>\n"
    data = "\n".join(line.rstrip() for line in data.splitlines() if line.strip()) + "\n"
    ElementTree.fromstring(data)
    (ROOT / "assets" / f"{name}.svg").write_text(data, encoding="utf-8")


def hero(mobile, suffix):
    w, h = (600, 350) if mobile else (1000, 370)
    x = 27 if mobile else 52
    floor = h-105
    defs = f'''
    <clipPath id="frame"><rect width="{w}" height="{h}" rx="11"/></clipPath>
    <linearGradient id="sky" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset=".72" stop-color="{SKY}"/><stop offset="1" stop-color="{BG}"/></linearGradient>
    <radialGradient id="haze"><stop stop-color="{GLOW}" stop-opacity="{T['sun_opacity']}"/><stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>
    <linearGradient id="sweep" x2="0" y2="1"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".075"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'''
    css = """
    .spin {animation:spin 55s linear infinite}
    .reverse {animation:spin 23s linear reverse infinite}
    .dot {animation:spin 12s linear infinite}
    @keyframes spin {to {transform:rotate(360deg)}}
    .offset-b {animation:split 6s steps(1) infinite}
    .offset-a {animation:split 6s steps(1) infinite reverse}
    @keyframes split {0%,90%,99%,100% {transform:translateX(0)} 92% {transform:translate(-8px,2px)} 94% {transform:translate(12px,-1px)} 96% {transform:translate(-4px,0)}}
    .slice {animation:slice 6s steps(1) infinite}
    @keyframes slice {0%,91%,97%,100% {opacity:0} 92% {opacity:.75;transform:translateX(10px)} 94% {opacity:.36;transform:translateX(-15px)}}
    .cursor {animation:blink 1.15s steps(1) infinite}
    @keyframes blink {50% {opacity:0}}
    .floor {animation:floor 4.2s linear infinite}
    @keyframes floor {0% {transform:translateY(0);opacity:.12} 40% {transform:translateY(10px);opacity:.58} 75% {transform:translateY(35px);opacity:.45} 100% {transform:translateY(76px);opacity:0}}
    .sweep {animation:scan 6s linear infinite}
    @keyframes scan {to {transform:translateY(460px)}}
    .ticker {animation:ticker 38s linear infinite}
    @keyframes ticker {to {transform:translateX(-1210px)}}
    """
    b = '<g clip-path="url(#frame)">\n' + rect(0, 0, w, h, "url(#sky)")
    cx, cy, scale = (492, 131, .73) if mobile else (825, 146, 1)
    b += circle(cx, cy, 245, "url(#haze)")
    # Power lines, distant tower and the perspective floor.
    b += f'<g transform="scale({w/1000} {floor/268})" opacity=".14">\n'
    b += path("M118 268V158M94 172h48M100 186h36M936 268V86M902 106h68M908 126h56M916 146h40M640 268V204M626 214h28", HIGHLIGHT, 2)
    b += path("M-20 150Q48 180 118 172Q380 232 640 214Q778 198 936 106Q980 103 1020 118 M-20 170Q48 197 118 186Q380 248 640 214Q790 218 936 126Q968 122 1020 140M118 172Q520 207 936 146", HIGHLIGHT)
    b += '</g>\n'
    for px, py in [(47,51),(171,90),(290,33),(710,119),(679,197),(567,79),(978,90),(761,42),(592,212)]:
        b += circle(round(px*w/1000), py, 1.6, HIGHLIGHT, 'class="pulse" opacity=".6"')
    for i in range(-15, 16):
        b += path(f"M{w//2+i*18} {floor}l{i*86} 76", GRID, 1.2, attrs='opacity=".26"')
    for i, offset in enumerate([1, 4, 9, 17, 30, 48, 70]):
        b += rect(0, floor, w, 1.3, GRID, f'opacity=".3" transform="translate(0 {offset})" class="floor" style="animation-delay:-{i*.6:.1f}s"')
    b += rect(0, floor, w, 1.5, ACCENT, 'filter="url(#glow)"')
    b += f'<g transform="translate({cx} {cy}) scale({scale})">\n<g class="spin">\n'
    for deg in range(0, 360, 10):
        a = radians(deg)
        r = 103 if deg % 30 == 0 else 110
        b += path(f"M{r*cos(a):.1f} {r*sin(a):.1f}L{116*cos(a):.1f} {116*sin(a):.1f}", ACCENT, 1.7 if r==103 else .8)
    b += '</g>\n'
    b += circle(0, 0, 96, "none", f'stroke="{ACCENT}" stroke-width="1.5" stroke-dasharray="2 7" class="spin"')
    b += circle(0, 0, 78, "none", f'stroke="{HIGHLIGHT}" stroke-width="2.5" stroke-dasharray="36 12 4 12" class="reverse"')
    b += circle(0, 0, 56, BG, f'fill-opacity=".32" stroke="{ACCENT}"')
    b += path("M-120 0H120M0-120V120", ACCENT, attrs='opacity=".24"')
    b += '<g class="dot">' + circle(78, 0, 4, HIGHLIGHT, 'filter="url(#glow)"') + circle(-96, 0, 3, ACCENT) + '</g>\n'
    b += text(0, -23, "NODE", 13, HIGHLIGHT, True, "middle", 3)
    b += text(0, 19, "30", 44, BRIGHT, True, "middle")
    b += text(0, 39, "WIRED", 11, ACCENT, True, "middle", 2) + '</g>\n'
    b += text(30, 32, "NAVI://" + P["username"].upper(), 15, MUTED, spacing=1.4)
    b += circle(w-122, 27, 4.5, ACCENT, 'class="pulse" filter="url(#glow)"')
    b += text(w-30, 32, "GITHUB", 15, ACCENT, True, "end", 2)
    b += text(x, 85 if mobile else 87, "// THE WIRED", 17, HIGHLIGHT, True, spacing=4.5)
    size, y = (50, 145) if mobile else (80, 167)
    for dx, color, klass in [(-2, GLITCH_A, 'offset-a'), (2, GLITCH_B, 'offset-b'), (0, BRIGHT, 'main')]:
        attrs = f'class="{klass}"' + (' filter="url(#glow)"' if dx==2 else '')
        b += text(x+dx-4, y, P["name"], size, color, True, spacing=-1.2, attrs=attrs)
    for off, span in [(1,.53), (22,.21)]:
        b += rect(x+off, int(y-size*span), int(size*6), 3, HIGHLIGHT, 'class="slice" opacity="0"')
    sub = "> " + P["role"]
    sy = 182 if mobile else 214
    b += text(x, sy, sub, 23, ACCENT, True)
    b += rect(x+int(14*len(sub))+7, sy-18, 12, 22, ACCENT, 'class="cursor"')
    if mobile:
        b += text(x, 210, P["identity"], 18, HIGHLIGHT) + text(x, 232, P["focus"], 18, HIGHLIGHT)
    else:
        b += text(x, 245, P["identity"]+"  ·  "+P["focus"], 18, HIGHLIGHT)
    b += rect(0, 0, w, h, 'url(#scan)') + rect(0, -76, w, 76, 'url(#sweep)', 'class="sweep"')
    b += rect(0, h-32, w, 32, BG) + path(f"M0 {h-32}H{w}")
    ticker = "   //   BACKEND ENGINEERING   //   FULL-STACK DEVELOPMENT   //   AI WORKFLOWS   //   OPEN SOURCE   //   BUILD. LEARN. ITERATE."
    b += '<g class="ticker">\n'
    for tx in (0, 1210):
        b += text(tx, h-11, ticker, 14, MUTED, attrs='textLength="1210" lengthAdjust="spacingAndGlyphs" xml:space="preserve"')
    b += '</g></g>\n' + rect(1,1,w-2,h-2,'none',f'rx="10" stroke="{EDGE}" stroke-width="2"')
    b += path(f"M14 39V14h26 M{w-14} 39V14h-26", ACCENT, 2)
    svg("hero"+suffix, w, h, b, P["name"]+" — "+P["role"], css, defs)


def terminal(mobile, suffix):
    w, h = (580, 426) if mobile else (1000, 416)
    x = 25 if mobile else 36
    b = rect(1, 1, w-2, h-2, PANEL, f'rx="11" stroke="{EDGE}" stroke-width="2"')
    b += rect(2, 2, w-4, 42, SURFACE, 'rx="9"') + path(f"M2 44H{w-2}")
    for n, col in enumerate((ACCENT, EDGE, HIGHLIGHT)):
        b += circle(25+n*20, 22, 5.5, col)
    b += text(w//2, 28, "sagar@wired  ~/profile", 17, HIGHLIGHT, anchor="middle")
    b += text(w-25, 28, "zsh", 16, MUTED, anchor="end")
    css = ".cursor {animation:blink 1.2s steps(1) infinite} @keyframes blink {50% {opacity:0}}\n"
    y, index = 84, 0
    for group in P["terminal"]:
        for i, line in enumerate(group):
            size = 20 if mobile else 19
            if i == 0:
                body = text(x, y, "$", size, ACCENT, True) + text(x+25, y, line[2:], size, BRIGHT, True)
            else:
                body = text(x, y, line, size, HIGHLIGHT if index == 1 else TEXT)
            b += body
            y += 33 if mobile else 32
            index += 1
        y += 8
    # The animated prompt never obscures the profile, even during the first frame.
    command = "ls ./projects"
    b += text(x, y, "$", 20, ACCENT, True)
    b += text(x+25, y, command, 20, BRIGHT)
    b += '<g class="typing">'
    b += rect(x+25, y-21, 176, 27, PANEL)
    b += rect(x+25, y-17, 11, 20, ACCENT, 'class="cursor"') + '</g>\n'
    css += """
    .typing {animation:typing 7s steps(13) infinite}
    @keyframes typing {0%,12% {transform:translateX(0)} 42%,88% {transform:translateX(157px)} 100% {transform:translateX(0)}}
    """
    if not mobile:
        b += rect(638, 74, 330, 280, TRACK, f'rx="6" fill-opacity=".38" stroke="{EDGE}" stroke-opacity=".45"')
        b += text(658, 103, "// NAVI NEOFETCH", 15, HIGHLIGHT, True, spacing=2)
        b += path("M658 115H948 M658 237H948")
        # A tiny pixel terminal with a prompt on its display.
        b += path("M757 137h8v-8h76v8h8v62h-8v8h-76v-8h-8z M803 207v12m-28 0h56", ACCENT, 3, BG)
        b += path("M778 153l14 13-14 13m22 1h23", HIGHLIGHT, 5, attrs='filter="url(#glow)"')
        for i, (key, value) in enumerate([("user", P["username"]), ("joined", P["joined"]), ("focus", "Backend + AI")]):
            b += text(658, 265+i*32, key, 16, MUTED)
            b += text(754, 265+i*32, value, 16, HIGHLIGHT, True)
    b += path(f"M1 {h-36}H{w-1}")
    b += text(x, h-13, "TTY0  //  UTF-8", 14, MUTED, spacing=1.3)
    b += text(w-x, h-13, "BUILD. LEARN. ITERATE.", 14, ACCENT, anchor="end", spacing=1.2)
    b += rect(2, 46, w-4, h-50, "url(#scan)")
    svg("terminal"+suffix, w, h, b, "Profile terminal for "+P["name"], css)


def button(key, title, mobile, suffix):
    w, h = (120, 56) if mobile else (250, 57)
    lit = key in ("portfolio", "demo")
    ink, color = (BG, ACCENT) if lit else (HIGHLIGHT, SURFACE)
    b = path(f"M4 13L15 2H{w-4}V{h-13}L{w-15} {h-2}H4Z", ACCENT if lit else EDGE, 2, color)
    if not mobile:
        b += text(20, 35, ">" if lit else "//", 18, BG if lit else ACCENT, True)
        b += path(f"M{w-36} 35l12-12m-11 0h11v11", ink, 2.5)
    label = {"repository":"REPO", "demo":"DEMO"}.get(key, title) if mobile else title
    b += text(w//2, 35, label.upper(), 17 if mobile else 19, ink, True, "middle", .8 if mobile else 2)
    svg("link-"+key+suffix, w, h, b, title)


def divider(index, title, mobile, suffix):
    w, h = (580, 49) if mobile else (1000, 43)
    center = w//2
    half = int(len(title)*6.6)+30
    a, z = center-half, center+half
    b = path(f"M1 {h//2}H{a-40}M{z+40} {h//2}H{w-1}", EDGE, 1.4)
    b += path(f"M{a} 1H{z}l12 {h//2-1}-12 {h//2}H{a}l-12 -{h//2}Z", EDGE, 1.5, PANEL)
    b += text(center, h//2+6, title, 18, ACCENT, True, "middle", 2)
    for x in [a-28, z+28]:
        b += path(f"M{x} {h//2-7}l10 7-10 7-10-7Z", GRID, 1.6, HIGHLIGHT, 'class="pulse"')
    css = ".sweep {animation:dash 5s linear infinite} @keyframes dash {to {stroke-dashoffset:-1000}}"
    b += path(f"M0 {h//2}H{a-40}M{w} {h//2}H{z+40}", ACCENT, 2, attrs='stroke-dasharray="64 436" class="sweep"')
    svg(f"section-{index:02}"+suffix, w, h, b, title, css)


def projects(mobile, suffix):
    for i, (key, project) in enumerate(zip(("elevatecv","careerverse"), P["projects"])):
        name, summary, tools = project
        w, h = (278, 270) if mobile else (500, 214)
        left = 21 if mobile else 28
        b = '<g transform="translate(4)">\n' + box(w-8, h)
        b += text(left, 36, f"// APP 0{i+1}", 16, ACCENT, True, spacing=2)
        b += text(w-left-8, 36, "[ AI ]", 15, HIGHLIGHT, True, "end")
        b += path(f"M{left} 53H{w-left-8}")
        b += text(left, 96 if mobile else 102, name, 24 if mobile else 33, BRIGHT, True, spacing=-.6)
        if mobile:
            for row, words in enumerate(wrap(summary, 19)):
                b += text(left, 135+row*26, words, 19, HIGHLIGHT)
            b += path(f"M{left} 188H{w-left-8}")
            first, second = tools.rsplit(' · ', 1)
            b += text(left, 219, first, 18, ACCENT) + text(left, 245, second, 18, ACCENT)
        else:
            b += text(left, 139, summary, 19, HIGHLIGHT)
            b += text(left, 182, tools, 17, ACCENT)
        b += rect(4, 10, w-16, h-22, 'url(#scan)') + '</g>'
        svg("project-"+key+suffix, w, h, b, name+" — "+summary)


def toolkit(mobile, suffix):
    w, h = (580, 732) if mobile else (1000, 390)
    step = 109 if mobile else 50
    b = panel(w, h, "My creative toolkit", "06 GROUPS")
    for i, (label, items) in enumerate(P["toolkit"]):
        y = 96 + step*i
        b += text(28, y, f"[0{i+1}]", 16, MUTED)
        b += text(84, y, label, 21 if mobile else 18, HIGHLIGHT, True)
        if mobile:
            lines = [items]
            if len(items)>41:
                # Keep complete tool names together on narrow displays.
                parts = items.split(" · ")
                split = min(range(1, len(parts)), key=lambda k: abs(len(" · ".join(parts[:k]))-len(items)/2))
                lines = [" · ".join(parts[:split]), " · ".join(parts[split:])]
            for row, words in enumerate(lines):
                b += text(30, y+31+row*26, words, 20, TEXT)
        else:
            b += text(298, y, items, 18, TEXT)
        if i<5:
            b += path(f"M28 {y+step-24}H{w-28}", EDGE, attrs='opacity=".45"')
    b += rect(4, 15, w-10, h-30, "url(#scan)")
    svg("toolkit"+suffix, w, h, b, "My creative toolkit")


def community(mobile, suffix):
    for i, (key, data) in enumerate(zip(("speaker", "merge", "people"), P["community"])):
        name, year, summary, link = data
        lines = wrap(summary, 43 if mobile else 94)
        w, h = (580, 118+28*len(lines)) if mobile else (1000, 119)
        b = box(w, h)
        b += text(30, 41, name, 23 if mobile else 24, BRIGHT, True)
        b += text(w-30, 40, "[ "+year+" ]", 17, HIGHLIGHT, True, "end")
        for n, line in enumerate(lines):
            b += text(30, 76+n*28, line, 20 if mobile else 17, TEXT)
        b += text(30, h-18, ("↗  " if i else "// ")+link, 18 if mobile else 16, ACCENT, True)
        svg(key+suffix, w, h, b, f"{name} {year}. {summary}")


def footer(mobile, suffix):
    w, h = (580, 151) if mobile else (1000, 159)
    b = rect(1, 1, w-2, h-2, "url(#foot)", f'rx="10" stroke="{EDGE}" stroke-width="2"')
    for x in range(40, w, 40):
        b += path(f"M{x} 2V{h-2}", EDGE, attrs='opacity=".24"')
    for y in [28,58,88,118]:
        b += path(f"M2 {y}H{w-2}", EDGE, attrs='opacity=".18"')
    d = "M1 62H114l10-17 14 46 17-72 14 54 12-11H451l10-17 14 46 17-72 14 54 12-11H768l10-17 14 46 17-72 14 54 12-11H999"
    b += f'<g transform="scale({w/1000} 1)">' + path(d, EDGE, 2)
    b += path(d, ACCENT, 2.4, attrs='class="heartbeat" pathLength="1000" stroke-dasharray="165 835" filter="url(#glow)"')+'</g>\n'
    b += text(w//2, h-38, "LET’S BUILD SOMETHING MEANINGFUL.", 20, HIGHLIGHT, True, "middle", 1.8)
    b += text(w//2, h-14, "EMAIL SAGAR  ↗", 15, ACCENT, True, "middle", 2)
    svg("footer"+suffix, w, h, b, "Email Sagar Gupta", ".heartbeat {animation:beat 5s linear infinite} @keyframes beat {to {stroke-dashoffset:-1000}}")


def small_links():
    # Embedded links keep the same accent on both GitHub backgrounds.
    for key, label, width in (("repositories", "Explore all repositories ↗", 276),
                              ("handle", "@"+P["username"], 164)):
        b = rect(1, 1, width-2, 32, PANEL, f'rx="5" stroke="{EDGE}"')
        b += text(width//2, 22, label, 15, ACCENT, True, "middle")
        svg("link-"+key, width, 34, b, label)


if __name__ == "__main__":
    (ROOT / "assets").mkdir(exist_ok=True)
    small_links()
    for mobile in (False, True):
        suffix = "-mobile" if mobile else ""
        for render in (hero, terminal, projects, toolkit, community, footer):
            render(mobile, suffix)
        for key, label in (("portfolio","Portfolio"), ("linkedin","LinkedIn"), ("email","Email"),
                           ("github","GitHub"), ("repository","Repository"), ("demo","Live demo")):
            button(key, label, mobile, suffix)
        for i, title in enumerate(("FEATURED PROJECTS", "GITHUB SIGNAL", "OPEN SOURCE & COMMUNITY", "CONTRIBUTION SNAKE"), 1):
            divider(i, title, mobile, suffix)
