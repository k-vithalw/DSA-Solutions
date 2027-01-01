"""Builds README graphics from the solutions in this repository."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import math
import re
import time
from pathlib import Path
from xml.sax.saxutils import escape
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TOTAL_TOPICS = 39   # planned topic folders
EASY_PER_TOPIC = 10
MEDIUM_PER_TOPIC = 5
HARD_PER_TOPIC = 0
PLANNED_TARGETS = {
    "Easy": TOTAL_TOPICS * EASY_PER_TOPIC,
    "Medium": TOTAL_TOPICS * MEDIUM_PER_TOPIC,
    "Hard": TOTAL_TOPICS * HARD_PER_TOPIC,
}
GOAL = sum(PLANNED_TARGETS.values())

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "dist"
CACHE_FILE = ROOT / ".cache" / "leetcode-problems.json"
METADATA_DATASET = "olegshulyakov/doocs-leetcode-solutions"
METADATA_FILTER_URL = "https://datasets-server.huggingface.co/filter"
METADATA_SOURCE_URL = f"https://huggingface.co/datasets/{METADATA_DATASET}"
METADATA_TTL = timedelta(days=30)
METADATA_TIMEOUT = 8
METADATA_RETRIES = 1
METADATA_RETRY_DELAY = 0.5
ID_PATTERN = re.compile(r"^#([1-9]\d*)\s+(.+)$")
DIFFICULTY_ANNOTATION_PATTERN = re.compile(
    r"^\s*//\s*Difficulty\s*:\s*([A-Za-z]+)\s*$", re.IGNORECASE | re.MULTILINE
)
W = 840
BG, HEAD, LINE, TEXT, MUTED = "#0f2027", "#203a43", "#2c5364", "#ffffff", "#a9c1cc"
ACCENT, GREEN, ORANGE = "#36bcf7", "#3fdc8a", "#ffa116"
DIFFICULTY_COLORS = {"Easy": GREEN, "Medium": "#f4c542", "Hard": "#ff5b5b"}
KNOWN_PROBLEM_METADATA = {
    1: ("Two Sum", "Easy"),
    11: ("Container With Most Water", "Medium"),
    26: ("Remove Duplicates from Sorted Array", "Easy"),
}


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
    solutions = []
    for folder in ROOT.iterdir():
        match = re.match(r"^(\d+)\.\s*(.+)$", folder.name)
        if folder.is_dir() and match:
            files = sorted(folder.rglob("*.java"))
            solved = len(files)
            topics.append((int(match[1]), match[2].title(), solved))
            solutions.extend(files)
    return sorted(topics), sorted(solutions)


def metadata_timestamp(record):
    try:
        fetched_at = datetime.fromisoformat(record["fetched_at"].replace("Z", "+00:00"))
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        raise ValueError("Invalid fetched_at timestamp in LeetCode metadata cache.") from error
    if fetched_at.tzinfo is None:
        raise ValueError("Cached LeetCode metadata timestamp must include a timezone.")
    return fetched_at


def load_metadata_cache():
    if not CACHE_FILE.exists():
        return {}, False

    try:
        cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
    except OSError as error:
        raise RuntimeError(f"Could not read LeetCode metadata cache {CACHE_FILE}: {error}") from error
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        print(f"Warning: discarding corrupted LeetCode metadata cache {CACHE_FILE}: {error}")
        return {}, True

    if (not isinstance(cache, dict) or type(cache.get("schema_version")) is not int
            or cache["schema_version"] != 1):
        print(f"Warning: discarding unsupported LeetCode metadata cache format: {CACHE_FILE}")
        return {}, True
    problems = cache.get("problems")
    if not isinstance(problems, dict):
        print(f"Warning: discarding malformed LeetCode metadata cache: {CACHE_FILE}")
        return {}, True

    validated = {}
    rejected_entries = False
    for problem_id, record in problems.items():
        if not re.fullmatch(r"[1-9]\d*", problem_id):
            print(f"Warning: rejecting cache entry with invalid LeetCode ID key {problem_id!r}.")
            rejected_entries = True
            continue

        numeric_id = int(problem_id)
        if (not isinstance(record, dict) or type(record.get("id")) is not int
                or record["id"] != numeric_id
                or not isinstance(record.get("title"), str) or not record["title"].strip()
                or not isinstance(record.get("difficulty"), str)
                or record["difficulty"] not in DIFFICULTY_COLORS
                or not isinstance(record.get("fetched_at"), str)):
            print(f"Warning: rejecting mismatched or malformed cache entry for LeetCode ID {numeric_id}.")
            rejected_entries = True
            continue
        try:
            metadata_timestamp(record)
        except ValueError:
            print(f"Warning: rejecting cache entry with invalid timestamp for LeetCode ID {numeric_id}.")
            rejected_entries = True
            continue
        validated[numeric_id] = record
    return validated, rejected_entries


def save_metadata_cache(problems):
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    cache = {
        "schema_version": 1,
        "source": METADATA_SOURCE_URL,
        "license": "CC BY-SA 4.0",
        "problems": {str(problem_id): problems[problem_id] for problem_id in sorted(problems)},
    }
    temporary_file = CACHE_FILE.with_suffix(".json.tmp")
    temporary_file.write_text(json.dumps(cache, indent=2) + "\n", encoding="utf-8")
    temporary_file.replace(CACHE_FILE)


def fallback_problem_metadata(problem_id):
    known_problem = KNOWN_PROBLEM_METADATA.get(problem_id)
    if known_problem is None:
        return None
    title, difficulty = known_problem
    return {
        "id": problem_id,
        "title": title,
        "difficulty": difficulty,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "origin": "built-in fallback",
    }


def fetch_problem_metadata(problem_id):
    failures = []
    for split in ("train", "test"):
        query = urlencode({
            "dataset": METADATA_DATASET,
            "config": "problems",
            "split": split,
            "where": f'"id"={problem_id}',
            "offset": 0,
            "length": 1,
        })
        request = Request(
            f"{METADATA_FILTER_URL}?{query}",
            headers={"User-Agent": "DSA-Solutions-progress-dashboard"},
        )
        request_failed = False
        for attempt in range(METADATA_RETRIES + 1):
            try:
                with urlopen(request, timeout=METADATA_TIMEOUT) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                break
            except (HTTPError, URLError, TimeoutError, OSError, json.JSONDecodeError) as error:
                failures.append(f"{split}: {error}")
                retryable = not isinstance(error, HTTPError) or error.code in {
                    408, 429, 500, 502, 503, 504,
                }
                if not retryable or attempt >= METADATA_RETRIES:
                    request_failed = True
                    break
                time.sleep(METADATA_RETRY_DELAY * (2 ** attempt))

        if request_failed:
            continue

        if not isinstance(payload, dict):
            failures.append(f"{split}: response is not a JSON object")
            continue
        rows = payload.get("rows")
        if not isinstance(rows, list):
            failures.append(f"{split}: response has no rows list")
            continue
        if not rows:
            continue
        if len(rows) != 1 or not isinstance(rows[0], dict) or not isinstance(rows[0].get("row"), dict):
            failures.append(f"{split}: response did not contain exactly one problem record")
            continue

        row = rows[0]["row"]
        if type(row.get("id")) is not int or row["id"] != problem_id:
            failures.append(f"{split}: returned problem ID did not match {problem_id}")
            continue
        title = row.get("title")
        difficulty = row.get("difficulty")
        if (not isinstance(title, str) or not title.strip()
                or not isinstance(difficulty, str) or difficulty not in DIFFICULTY_COLORS):
            failures.append(f"{split}: invalid title or difficulty for problem ID {problem_id}")
            continue
        return {
            "id": problem_id,
            "title": title.strip(),
            "difficulty": difficulty,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }

    if failures:
        raise RuntimeError("; ".join(failures))
    return None


def metadata_is_fresh(record, now):
    age = now - metadata_timestamp(record)
    return timedelta(0) <= age < METADATA_TTL


def resolve_problem_metadata(problem_ids, force_refresh=False):
    cache, rejected_entries = load_metadata_cache()
    resolved = {}
    now = datetime.now(timezone.utc)
    changed = rejected_entries or not CACHE_FILE.exists()

    for problem_id in sorted(problem_ids):
        cached = cache.get(problem_id)
        if cached and not force_refresh and metadata_is_fresh(cached, now):
            resolved[problem_id] = cached
            continue

        fallback = fallback_problem_metadata(problem_id)
        try:
            metadata = fetch_problem_metadata(problem_id)
        except (RuntimeError, HTTPError, URLError, TimeoutError, OSError) as error:
            metadata = None
            message = f"Could not refresh LeetCode ID {problem_id}: {error}"
        else:
            message = f"LeetCode ID {problem_id} is not present in the metadata dataset."

        if metadata is None:
            if cached:
                print(f"Warning: {message}; using cached metadata.")
                resolved[problem_id] = cached
            elif fallback:
                print(f"Warning: {message}; using built-in fallback metadata.")
                resolved[problem_id] = fallback
                cache[problem_id] = fallback
                changed = True
            else:
                print(f"Warning: {message}; leaving it unclassified.")
            continue

        cache[problem_id] = metadata
        resolved[problem_id] = metadata
        changed = True

    if changed:
        save_metadata_cache(cache)
    return resolved


def problem_id_from_filename(path):
    match = ID_PATTERN.fullmatch(path.stem)
    if not match or not match.group(2).strip():
        return None
    return int(match.group(1))


def difficulty_from_solution(path):
    matches = DIFFICULTY_ANNOTATION_PATTERN.findall(path.read_text(encoding="utf-8"))
    if not matches:
        return None

    difficulties = {match.capitalize() for match in matches}
    if len(difficulties) != 1 or not difficulties.issubset(DIFFICULTY_COLORS):
        print(f"Warning: ignoring invalid or conflicting difficulty annotation in {path}.")
        return None
    return difficulties.pop()


def count_difficulties(solutions, force_refresh=False):
    counts = {difficulty: 0 for difficulty in DIFFICULTY_COLORS}
    ids_by_path = {}
    paths_by_id = {}
    manual_difficulties = {}
    ids_needing_metadata = set()
    unclassified = {}

    for path in solutions:
        relative_path = path.relative_to(ROOT).as_posix()
        manual_difficulty = difficulty_from_solution(path)
        problem_id = problem_id_from_filename(path)
        if problem_id is None:
            if manual_difficulty:
                manual_difficulties[relative_path] = manual_difficulty
            else:
                unclassified[relative_path] = (
                    "filename must use '#<LeetCode_ID> <Problem Name>.java' "
                    "or include a '// Difficulty: Easy|Medium|Hard' comment"
                )
            continue
        ids_by_path[relative_path] = problem_id
        paths_by_id.setdefault(problem_id, []).append(relative_path)
        if manual_difficulty:
            manual_difficulties[relative_path] = manual_difficulty
        else:
            ids_needing_metadata.add(problem_id)

    for problem_id, paths in sorted(paths_by_id.items()):
        if len(paths) > 1:
            print(f"Warning: duplicate LeetCode ID {problem_id}: {', '.join(paths)}")

    metadata_by_id = (
        resolve_problem_metadata(ids_needing_metadata, force_refresh)
        if ids_needing_metadata else {}
    )
    for difficulty in manual_difficulties.values():
        counts[difficulty] += 1

    for relative_path, problem_id in ids_by_path.items():
        if relative_path in manual_difficulties:
            continue
        metadata = metadata_by_id.get(problem_id)
        if metadata is None:
            unclassified[relative_path] = f"no reliable metadata for LeetCode ID {problem_id}"
        else:
            counts[metadata["difficulty"]] += 1

    if unclassified:
        print(f"Unclassified solution files: {len(unclassified)}")
        for relative_path, reason in sorted(unclassified.items()):
            print(f"  {relative_path}: {reason}")
    return counts, len(unclassified)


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


def difficulty_ring(counts, total_solved, unclassified):
    cx, cy = 180, 126
    radii = {"Easy": 76, "Medium": 54, "Hard": 32}
    stroke_width = 10
    height = 252
    body = [rect(1, 1, W - 2, height - 2, BG, 18, LINE),
            '<defs><filter id="difficulty-glow" x="-50%" y="-50%" width="200%" height="200%">'
            '<feGaussianBlur stdDeviation="2.5" result="blur"/>'
            '<feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
            text(310, 58, "Solved by difficulty", 20, TEXT, 700),
            text(310, 81, f"Unclassified: {unclassified} | Percentages use planned targets", 13, MUTED)]

    for name, radius in radii.items():
        target = PLANNED_TARGETS[name]
        circumference = 2 * math.pi * radius
        body.append(
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" '
            f'stroke="{HEAD}" stroke-width="{stroke_width}"/>'
        )
        if target:
            progress = min(counts[name] / target, 1)
            if progress >= 1:
                body.append(
                    f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" '
                    f'stroke="{DIFFICULTY_COLORS[name]}" stroke-width="{stroke_width}" '
                    'filter="url(#difficulty-glow)"/>'
                )
            elif progress:
                segment = circumference * progress
                body.append(
                    f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="none" '
                    f'stroke="{DIFFICULTY_COLORS[name]}" stroke-width="{stroke_width}" '
                    f'stroke-linecap="round" stroke-dasharray="{segment:.3f} '
                    f'{circumference - segment:.3f}" transform="rotate(-90 {cx} {cy})" '
                    'filter="url(#difficulty-glow)"/>'
                )

    number_text = str(total_solved)
    digit_count = max(len(number_text.lstrip("-")), 1)
    inner_diameter = 2 * (radii["Hard"] - stroke_width / 2)
    number_size = 27 if digit_count <= 3 else inner_diameter * 0.92 / (0.64 * digit_count)
    number_y = cy + 1
    label_y = max(number_y + 13, number_y + number_size * 0.59 + 2)
    body += [text(cx, number_y, number_text, number_size, TEXT, 700, "middle"),
             text(cx, label_y, "solved", 11, MUTED, 400, "middle")]
    for i, name in enumerate(DIFFICULTY_COLORS):
        y = 111 + i * 46
        target = PLANNED_TARGETS[name]
        percentage = f"{counts[name] / target * 100:.1f}%" if target else "N/A"
        body += [f'<circle cx="316" cy="{y - 5}" r="6" fill="{DIFFICULTY_COLORS[name]}"/>',
                 text(332, y, name, 16, TEXT, 600),
                 text(790, y, f"{counts[name]} / {target} ({percentage})", 15, TEXT, 600, "end")]
    save("difficulty.svg", height, body)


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
    parser = argparse.ArgumentParser(description="Generate the README progress graphics.")
    parser.add_argument(
        "--refresh-metadata",
        action="store_true",
        help="Refresh cached difficulty metadata for solution IDs, even if it is less than 30 days old.",
    )
    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    topics, solutions = count_topics()
    difficulties, unclassified = count_difficulties(solutions, args.refresh_metadata)
    solved = sum(topic[2] for topic in topics)
    progress(topics)
    difficulty_ring(difficulties, solved, unclassified)
    why()
    workflow()
    notes()
    print("Solutions counted:", solved)
