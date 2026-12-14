"""Draws the profile images in assets/. Needs the GitHub CLI, signed in or with GH_TOKEN set."""
import datetime
import json
import pathlib
import subprocess
import textwrap
from xml.sax.saxutils import escape

USER = "Nitish33"
ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
ORANGE, GOLD, BG, CARD, BORDER, MUTED, TEXT = (
    "#e8833a", "#e5b567", "#0f131c", "#161b26", "#2b3240", "#8b96a8", "#e6e9ef")
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
PINS = [
    ("sidekito", "React Native debugger for macOS: network mocking, Redux, element inspector and MCP.", "Tauri app", "#a371f7"),
    ("PagerAnimations", "Page transition animations for Android.", "Java", ORANGE),
    ("AnimatedTextExample", "TextView animation examples for Android.", "Java", ORANGE),
    ("ViewPagerPOC", "A ViewPager in React Native built with PanResponder.", "JavaScript", "#f1e05a"),
]
LEAF = "M12 2l2 5 4-2-1 5 5 1-4 3 2 4-6-1-1 6h-2l-1-6-6 1 2-4-4-3 5-1-1-5 4 2z"


def text(x, y, value, size, color, weight=400):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}">{escape(value)}</text>')


def save(name, width, height, body, label, style=""):
    (ASSETS / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" '
        f'height="{height}" font-family="{FONT}" role="img" aria-label="{escape(label)}">'
        f"<style>{style}</style>{body}</svg>\n")


def header():
    greeting = "Hi, I'm Nitish"
    leaves = ""
    for x, size, color, delay, seconds in [
            (500, 1.0, "#c2410c", 0, 7), (570, .7, "#b45309", 2.5, 9), (640, .8, "#d97706", 1, 8),
            (700, 1.2, "#ea580c", 3.5, 10), (760, .9, "#c2410c", 5, 7.5)]:
        leaves += (f'<g transform="translate({x} 0)"><g class="leaf" style="animation-delay:-{delay}s;'
                   f'animation-duration:{seconds}s"><path transform="scale({size})" d="{LEAF}" fill="{color}"/></g></g>')
    body = (f'<rect width="850" height="190" rx="12" fill="{BG}"/>{leaves}'
            f'<g class="a">{text(40, 78, greeting, 40, ORANGE, 800)}</g>'
            f'<g class="b">{text(40, 118, "I build mobile apps with React Native,", 20, TEXT)}</g>'
            f'<g class="c">{text(40, 148, "and tools that make them easier to debug.", 20, GOLD, 600)}</g>')
    style = ("@keyframes fall{0%{transform:translate(0,-30px) rotate(0);opacity:0}10%,80%{opacity:.9}"
             "100%{transform:translate(50px,200px) rotate(300deg);opacity:0}}"
             ".leaf{animation:fall 8s linear infinite}"
             "@keyframes in{from{opacity:0;transform:translateX(-16px)}to{opacity:1;transform:none}}"
             ".a{animation:in .6s ease-out both}.b{animation:in .6s .5s ease-out both}"
             ".c{animation:in .6s 1s ease-out both}"
             "@media (prefers-reduced-motion:reduce){*{animation:none!important}.leaf{display:none}}")
    save("header.svg", 850, 190, body, "Hi, I'm Nitish. I build mobile apps with React Native, and tools that make them easier to debug.", style)


def heading(name, title):
    save(name, 850, 44, f'<rect width="850" height="44" rx="8" fill="{BG}"/>{text(18, 29, title, 20, GOLD, 700)}', title)


def button(name, label, fill, color, width):
    body = (f'<rect x="1" y="1" width="{width - 2}" height="36" rx="7" fill="{fill}" stroke="{ORANGE}"/>'
            f'<text x="{width / 2}" y="24" text-anchor="middle" font-size="14" font-weight="600" fill="{color}">{label}</text>')
    save(name, width, 38, body, label)


def pin(repo, description, language, dot):
    body = (f'<rect x=".5" y=".5" width="419" height="139" rx="10" fill="{CARD}" stroke="{BORDER}"/>'
            f'{text(18, 32, repo, 17, ORANGE, 700)}')
    for row, line in enumerate(textwrap.wrap(description, 52)[:3]):
        body += text(18, 60 + row * 20, line, 14, MUTED)
    body += f'<circle cx="24" cy="117" r="6" fill="{dot}"/>{text(38, 122, language, 13, MUTED)}'
    save(f"pin-{repo}.svg", 420, 140, body, f"{repo}: {description}")


def contributions():
    query = ('{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions '
             'weeks{contributionDays{contributionCount weekday date}}}}}}' % USER)
    output = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"],
                            check=True, capture_output=True, text=True).stdout
    calendar = json.loads(output)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    colors = ["#2a3140", "#b7862f", "#d9622b", "#c2362b", "#8a241f"]
    cells, months, last_month, last_x = "", "", None, -99
    for week, days in enumerate(calendar["weeks"]):
        x = 24 + week * 15.2
        month = datetime.date.fromisoformat(days["contributionDays"][0]["date"]).strftime("%b")
        if month != last_month:
            if x - last_x >= 40:
                months += text(round(x, 1), 28, month, 11, MUTED)
                last_x = x
            last_month = month
        for day in days["contributionDays"]:
            count = day["contributionCount"]
            level = 0 if count == 0 else 1 if count <= 2 else 2 if count <= 4 else 3 if count <= 8 else 4
            cells += (f'<rect x="{x:.1f}" y="{38 + day["weekday"] * 15.2:.1f}" width="12" height="12" '
                      f'rx="2.5" fill="{colors[level]}"/>')
    total = f'{calendar["totalContributions"]} contributions in the last year'
    body = (f'<rect x=".5" y=".5" width="849" height="169" rx="10" fill="{CARD}" stroke="{BORDER}"/>'
            f'{months}{cells}{text(24, 158, total, 12, MUTED)}')
    save("contributions.svg", 850, 170, body, total)


ASSETS.mkdir(exist_ok=True)
header()
heading("title-sidekito.svg", "Sidekito")
heading("title-pins.svg", "Pinned repositories")
heading("title-activity.svg", "Contribution activity")
button("btn-site.svg", "sidekito.com", "#d9542b", "#ffffff", 150)
button("btn-download.svg", "Download for Mac", BG, ORANGE, 170)
for entry in PINS:
    pin(*entry)
contributions()
