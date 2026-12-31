"""Builds README graphics from the solutions in this repository."""
from pathlib import Path
from xml.sax.saxutils import escape
import re

GOAL = 150          # target number of solutions
TOTAL_TOPICS = 39   # planned topic folders

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
W = 840
BG, HEAD, LINE, TEXT, MUTED = "#0f2027", "#203a43", "#2c5364", "#ffffff", "#a9c1cc"
ACCENT, GREEN, ORANGE = "#36bcf7", "#3fdc8a", "#ffa116"


def text(x, y, s, size=15, color=TEXT, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>')


def rect(x, y, w, h, fill, r=14, stroke="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'


def save(name, height, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" '
           f'font-family="Segoe UI, Helvetica, Arial, sans-serif">{"".join(body)}</svg>')
    (OUT / name).write_text(svg, encoding="utf-8")


def count_topics():
    topics = []
    for folder in ROOT.iterdir():
        match = re.match(r"^(\d+)\.\s*(.+)$", folder.name)
        if folder.is_dir() and match:
            solved = len(list(folder.rglob("*.java")))
            topics.append((int(match[1]), match[2].title(), solved))
    return sorted(topics)


def ring(cx, value, total, label, color):
    share = min(value / total, 1)
    length = 2 * 3.14159 * 62
    body = [f'<circle cx="{cx}" cy="100" r="62" fill="none" stroke="{HEAD}" stroke-width="13"/>']
    if share:
        body.append(f'<circle cx="{cx}" cy="100" r="62" fill="none" stroke="{color}" stroke-width="13" '
                    f'stroke-linecap="round" stroke-dasharray="{share * length:.1f} {length:.1f}" '
                    f'transform="rotate(-90 {cx} 100)"/>')
    body += [text(cx, 104, value, 34, TEXT, 700, "middle"),
             text(cx, 126, f"of {total}", 13, MUTED, 400, "middle"),
             text(cx, 196, label, 15, TEXT, 600, "middle")]
    return "".join(body)


def progress(topics):
    solved = sum(t[2] for t in topics)
    started = [t for t in topics if t[2]]
    height = 232 + max(len(started), 1) * 34 + 12
    body = [rect(1, 1, W - 2, height - 2, BG, 18, LINE),
            ring(250, solved, GOAL, "Problems solved", GREEN),
            ring(590, len(started), TOTAL_TOPICS, "Topics started", ACCENT),
            f'<line x1="30" y1="216" x2="{W - 30}" y2="216" stroke="{LINE}"/>']
    top = max((t[2] for t in started), default=1)
    for i, (_, name, n) in enumerate(started):
        y = 234 + i * 34
        body += [text(36, y + 14, name, 14), rect(270, y + 4, 480, 11, HEAD, 6),
                 rect(270, y + 4, max(480 * n / top, 11), 11, ORANGE, 6),
                 text(804, y + 14, n, 14, TEXT, 700, "end")]
    if not started:
        body.append(text(W / 2, 250, "First solutions coming soon", 14, MUTED, 400, "middle"))
    save("progress.svg", height, body)


def why():
    cards = [("Problem solving", "Building logic step by step", ACCENT),
             ("Documentation", "Explaining ideas in simple words", GREEN),
             ("Consistency", "Tracking growth through commits", ORANGE)]
    body = []
    for i, (title, line, color) in enumerate(cards):
        x = 1 + i * 284
        body += [rect(x, 1, 270, 108, BG, 16, LINE), rect(x + 24, 22, 42, 5, color, 3),
                 text(x + 24, 59, title, 19, TEXT, 700), text(x + 24, 86, line, 13.5, MUTED)]
    save("why.svg", 110, body)


def workflow():
    steps = ["Understand", "Solve", "Submit", "Document", "Revise"]
    body = []
    for i, step in enumerate(steps):
        x = 1 + i * 172
        body += [rect(x, 1, 150, 82, BG, 16, LINE),
                 f'<circle cx="{x + 75}" cy="28" r="14" fill="{ACCENT}"/>',
                 text(x + 75, 33, i + 1, 14, BG, 700, "middle"),
                 text(x + 75, 66, step, 15, TEXT, 600, "middle")]
        if i < 4:
            body.append(f'<path d="M{x + 155} 34l10 8-10 8" fill="none" stroke="{ACCENT}" stroke-width="3"/>')
    save("workflow.svg", 84, body)


def notes():
    rows = [("Key insight", "The main idea behind the solution"), ("Approach", "Step-by-step logic"),
            ("Pattern", "Where the same idea can be reused"), ("Edge cases", "Tricky inputs and mistakes to avoid"),
            ("Complexity", "Time and space analysis")]
    height = 48 + len(rows) * 44
    body = ['<clipPath id="c">' + rect(1, 1, W - 2, height - 2, "#000", 16) + "</clipPath>",
            '<g clip-path="url(#c)">', rect(0, 0, W, height, BG, 0), rect(0, 0, W, 48, HEAD, 0),
            text(28, 30, "Section", 15, ACCENT, 700), text(260, 30, "What you will find", 15, ACCENT, 700)]
    for i, (name, detail) in enumerate(rows):
        y = 48 + i * 44
        body += [f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{LINE}"/>',
                 f'<circle cx="32" cy="{y + 22}" r="5" fill="{GREEN}"/>',
                 text(48, y + 27, name, 15, TEXT, 600), text(260, y + 27, detail, 14.5, MUTED)]
    body += ["</g>", rect(1, 1, W - 2, height - 2, "none", 16, LINE)]
    save("notes.svg", height, body)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    topics = count_topics()
    progress(topics)
    why()
    workflow()
    notes()
    print("Solutions counted:", sum(t[2] for t in topics))
