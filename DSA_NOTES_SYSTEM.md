# DSA Quick Revision Notes System

Follow these rules whenever the user shares DSA problem-solving observations or requests notes to be created, updated, reviewed, or revised. These are **personal quick-revision notes**, not textbook explanations.

## Purpose and writing principles

- Make each entry a fast refresher of the approach, decisive observation, pattern, useful technique or formula, pitfalls, and complexity.
- Accept explanations in Hindi, English, or Hinglish without requiring a predefined input format. Write the notes in concise, professional English while preserving the user's meaning.
- Improve clarity and technical terminology, but never invent the user's experiences, observations, or reasoning.
- Validate algorithmic logic and complexity. If something is technically inaccurate, explain the correction transparently and distinguish it from the user's understanding.
- Ask only when essential information is ambiguous or cannot be verified. Omit unsupported or irrelevant details rather than adding generic content.
- Prefer short, actionable wording, visual hierarchy, and scannable formatting. Avoid textbook theory, filler, unnecessary repetition, and interview questions.

## Repository and topic rules

- Keep the existing 39 numbered topic folders unchanged. Inspect the actual folder names and use the best matching existing topic; do not create or rename folders.
- Maintain one cumulative `Notes.md` per topic folder, with multiple problem entries in that file. Create the file only when notes are first needed for that topic; do not pre-create empty files or separate files for individual problems.
- Each topic has a **planned capacity of 15 entries**, not a required count. Notes are optional; select useful problems, typically about 6–8 per topic. Do not add entries just to fill the plan. If documenting another problem would exceed 15 entries, ask before expanding or restructuring.
- Before editing, read the topic's existing `Notes.md` and preserve all existing entries and unrelated formatting.
- Do not modify Java solutions, README files, GitHub Actions, scripts, progress tracking, `.gitignore`, dependencies, other repository configuration, or the topic-folder structure. Do not commit or push.

## Compact problem layout

Give each problem a distinct, compact third-level heading and separate adjacent entries with a horizontal rule (`---`), with a blank line around each separator. Add a verified, compact, 20px-high flat-square LeetCode difficulty badge directly beside each heading. Verify difficulty from LeetCode metadata or another reliable source; never guess it. Use green for Easy, amber for Medium, and red for Hard. Badge width may follow its label. Use this heading form:

### LeetCode #ID — Problem Name ![EASY](https://img.shields.io/badge/-EASY-1A7F37?style=flat-square)

Use the following compact fields where relevant; do not leave empty labels or add sections just for completeness:

**Pattern:** Pattern name

**Key Insight:** One or two concise sentences describing the decisive observation.

**Approach:** Brief, actionable steps explaining the actual solving logic.

**Pattern Visualization:** A small GitHub-compatible Mermaid diagram when it makes the actual pattern or algorithmic flow easier to recall. Omit it when a diagram adds no value.

**Formula Block:** Only when a mathematical formula is important or was used. Emphasize it in a blockquote with inline code, then use a compact `Purpose`/`Application` table.

**Complexity:**
- Time and Space badges in a compact, centered two-column Markdown table:

| ![TIME COMPLEXITY: O(n) average](https://img.shields.io/badge/TIME%20COMPLEXITY-O%28n%29%20average-0969DA?style=flat-square) | ![SPACE COMPLEXITY: O(n)](https://img.shields.io/badge/SPACE%20COMPLEXITY-O%28n%29-6639BA?style=flat-square) |
| :---: | :---: |

Replace the example values with verified complexities and URL-encode special characters in badge targets. Keep qualifiers such as `average` or `worst case` visible in the badge or adjacent text. Use the same compact `flat-square` style for every badge.

**Remember:** One short revision takeaway, only when useful.

Add a compact Java solution reference when a matching solution exists and the reference is useful. Verify its exact filename and class name first; do not copy the full solution. Link to the file where practical, URL-encoding `#` and spaces in the link target.

### Visualization guidance

- Use fenced `mermaid` blocks with GitHub-compatible syntax. Show only the relevant movement, decisions, state changes, or traversal from the actual approach.
- Use a visualization when it improves recall, for example pointer movement, window expansion/contraction, binary-search elimination, stack operations, recursion calls, tree traversal, or graph exploration.
- Keep diagrams compact and balanced, with clear spacing, rounded nodes, directional arrows, and labels on meaningful branches. Preserve the actual algorithmic flow.
- Use this consistent light/dark-safe palette with 2px borders: actions `#1E3A8A`, decisions `#78350F`, success `#14532D`, continuation `#334155`; use white node text and `#CBD5E1` borders. White-on-fill contrast for these four pairs is greater than 9:1. These fixed fills and labels were rendered in Mermaid default and dark themes and remain independent of GitHub's surrounding theme. Use `classDef`/`class` syntax supported by GitHub.
- Use neutral `#64748B` for ordinary arrows; distinguish Yes and No branches with `#15803D` and `#C2410C` strokes. Keep branch-label text theme-readable.
- Prefer the native Mermaid theme for surrounding labels and background. Do not add arbitrary CSS, JavaScript, custom fonts, external artwork, or animation.
- GitHub's documentation confirms Mermaid rendering in Markdown but does not document interactive zoom or pan controls for these diagrams. Treat rendered diagrams as static; do not promise or imply built-in zoom/pan.
- Do not add generic or decorative diagrams. Never infer a diagrammed approach that the user did not describe and that the solution does not verify.

### Formula guidance

When a formula materially supports the solution, give the formula visual priority in a blockquote using inline code, then explain it in a compact GitHub Markdown table. This keeps the formula prominent and purpose/application scannable without HTML or custom styling:

> `Verified formula`

| **Purpose** | **Application** |
| --- | --- |
| What it helps compute | How it is used in this problem |

Omit the table entirely when no formula is relevant.

### Badges and callouts

- Use compact Shields.io `flat-square` badges at a consistent 20px height: Easy green `#1A7F37`, Medium amber `#9A6700`, Hard red `#CF222E`. Put the verified difficulty badge immediately after the problem heading.
- Show Time and Space complexity badges side by side in two centered Markdown table cells; use blue `#0969DA` for Time and purple `#6639BA` for Space. Preserve the exact complexity and any qualifier (such as average or worst case).
- Callout/disclaimer blocks are optional. Use them only when genuinely necessary, such as identifying demo content, an important warning, or a verification limitation. Never add disclaimers automatically to every problem entry.

### Visual consistency and GitHub rendering

- Keep badge style, node palette, heading size, table structure, and spacing consistent throughout each topic's `Notes.md`.
- Use GitHub-compatible Markdown and Mermaid. Compact Shields.io badges are allowed; their checked foreground/background pairs meet at least 4.8:1 contrast. Do not add standalone SVG assets, GIFs, custom CSS, or animation merely for decoration.
- Treat GitHub Mermaid diagrams as static content: GitHub's documented Markdown renderer does not provide documented native zoom/pan controls. Preserve legibility through concise labels and a compact layout instead.

## Operating modes

Infer the mode from the request; the user does not need to label it.

### CREATE

1. Verify the LeetCode ID and exact title from the user's context or repository; resolve uncertainty if essential.
2. Choose the best existing topic folder and read its `Notes.md` if present.
3. Check for an existing entry by ID/title to avoid duplication.
4. Locate the corresponding Java file when available. Verify its exact filename and class declaration before referencing it.
5. Organize the user's explanation into the compact layout. Validate reasoning and complexity against the explanation and, when available, the solution. Do not present implementation details as the user's learning unless they supplied them; distinguish any technical correction.
6. Create the topic's `Notes.md` only if needed, then append the new entry with a horizontal separator without altering other entries.

### UPDATE

Read the existing entry and relevant solution, if available. Change only the affected details, integrate corrections or new observations without duplication, and preserve all other entries. If the intended correction is unclear, ask before changing it.

### REVIEW

Check technical accuracy, clarity, scanability, formatting, duplicate entries, and Java references. Report findings without editing unless the user explicitly authorizes corrections. Do not treat missing personal observations as permission to invent them.

### REVISE

Improve concise wording, organization, and visual scanability while preserving technical meaning and the user's observations. Do not add approaches or experiences. If a technical error requires changing meaning, identify it separately and ask unless technical correction was explicitly requested.

## Completion check

For CREATE, UPDATE, and authorized REVISE, verify that:

- The entry is in the correct existing topic file, uses the exact ID/title, and is not duplicated.
- The note is concise and reflects the user's actual learning; corrections are transparent.
- Any Mermaid diagram reflects the actual approach; any formula table is necessary and accurate.
- Complexity is justified, and any Java filename/class reference is verified.
- Existing notes and unrelated repository files remain unchanged.
- The response names the exact file and summarizes the change. For REVIEW, report findings without implying that files were edited.
