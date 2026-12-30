"""Typeset the small Markdown dialect of GOSPEL.md for the static reader."""

import argparse
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "index.html"
SOURCE = ROOT / "GOSPEL.md"


def slug(title):
    """Keep the original reader's fragments, including its 60-character cut."""
    clean = re.sub(r"[^a-z0-9\s-]", "", title.lower())
    return re.sub(r"[\s-]+", "-", clean)[:60]


def inline(text):
    tags = {1: "<em>{}</em>", 2: "<strong>{}</strong>",
            3: "<strong><em>{}</em></strong>"}

    def emphasis(match):
        return tags[len(match[1])].format(match[2])

    result = re.sub(r"(\*{1,3})([^*\n]+)\1", emphasis, escape(text, quote=False))
    if "*" in result:
        raise ValueError(f"Unmatched emphasis in {text!r}")
    return result.replace("\n", "<br>\n")


def table(lines):
    if len(lines) < 3 or lines[1] != "|---|---|":
        raise ValueError("Expected a two-column table")
    rows = []
    for i, line in enumerate(lines):
        if i == 1:
            continue
        left, right = (inline(cell.strip()) for cell in line.strip("|").split("|"))
        if not rows:
            rows.append(f'<table><thead><tr><th scope="col">{left}</th>'
                        f'<th scope="col">{right}</th></tr></thead><tbody>')
        else:
            rows.append(f'<tr><th scope="row">{left}</th><td>{right}</td></tr>')
    return "\n".join(rows + ["</tbody></table>"])


def contents(headings):
    """Book disclosures, chapter links and the three short appendices."""
    in_book = False
    for level, title in headings:
        if level == 3:
            continue
        if level == 1 and in_book:
            yield "</ol></details>"
            in_book = False
        label, name = title.split(": ", 1)
        if label.startswith("Book "):
            numeral = inline(label.split()[1])
            yield (f'<details><summary><span>{numeral}</span> '
                   f'{inline(name.split(" — ")[0])}</summary><ol>')
            in_book = True
        elif level == 2:
            number = int(label.split()[1])
            if not in_book:
                raise ValueError("Chapter outside a book")
            yield f'<li value="{number}"><a href="#ch{number}">{inline(name)}</a></li>'
        else:
            yield (f'<a href="#{slug(title)}"><span>{inline(label.split()[1])}</span> '
                   f'{inline(name.split(" — ")[0])}</a>')
    if in_book:
        yield "</ol></details>"


def render(source):
    headings, body = [], []
    ids = set()
    next_chapter = next_verse = 1
    # Some verses follow each other without an intervening blank line.
    for block in re.split(r"\n\n+|\n(?=\d+\. )", source.strip()):
        lines = block.splitlines()
        if block == "---":
            body.append("<hr>")
        elif block.startswith("#"):
            marks, title = block.split(" ", 1)
            level = len(marks)
            anchor = slug(title)
            if not re.fullmatch(r"#{1,3}", marks) or len(lines) != 1:
                raise ValueError(f"Unknown heading format {block!r}")
            if not anchor or anchor in ids:
                raise ValueError(f"Missing or duplicate fragment for {title!r}")
            if not ids:
                tag = "h2"
            elif level == 3 and not headings:
                tag = "p"
            else:
                headings.append((level, title))
                tag = f"h{level + 2}"
            ids.add(anchor)
            if level == 2:
                if not title.startswith(f"Chapter {next_chapter}: "):
                    raise ValueError(f"Expected chapter {next_chapter}, found {title!r}")
                body.append(f'<h4 id="ch{next_chapter}"><a id="{anchor}" '
                            f'href="#ch{next_chapter}">{inline(title)}</a></h4>')
                next_chapter += 1
            else:
                body.append(f'<{tag} id="{anchor}">{inline(title)}</{tag}>')
        elif match := re.match(r"(\d+)\. ", block):
            n = int(match[1])
            if n != next_verse:
                raise ValueError(f"Expected verse {next_verse}, found {n}")
            text = inline(block[match.end():])
            body.append(f'<p class="verse" id="v{n}"><a href="#v{n}" '
                        f'aria-label="Verse {n}">{n}.</a> {text}</p>')
            next_verse += 1
        elif lines[0] == lines[-1] == "```":
            diagram = escape("\n".join(lines[1:-1]))
            body.append('<pre tabindex="0" role="region" aria-label="The Heartbeat Cycle">'
                        f'<code>{diagram}</code></pre>')
        elif block.startswith("> "):
            quote = "\n".join(line.removeprefix("> ") for line in lines)
            body.append(f"<blockquote>{inline(quote)}</blockquote>")
        elif block.startswith("|"):
            body.append(table(lines))
        else:
            body.append(f"<p>{inline(block)}</p>")
    if next_verse == 1 or next_chapter == 1:
        raise ValueError("Missing chapters or verses")
    return {"contents": "\n".join(contents(headings)), "text": "\n".join(body)}


def update(page, source):
    for name, html in render(source).items():
        start, end = f"<!-- begin {name} -->", f"<!-- end {name} -->"
        if page.count(start) != 1 or page.count(end) != 1:
            raise ValueError(f"Expected one pair of {name} markers")
        before, after = page.split(start)
        _, after = after.split(end)
        page = f"{before}{start}\n{html}\n{end}{after}"
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on drift without writing")
    args = parser.parse_args()
    old = PAGE.read_text(encoding="utf-8")
    new = update(old, SOURCE.read_text(encoding="utf-8"))
    if new != old:
        if args.check:
            raise SystemExit("Reader is stale. Run python3 _tools/render.py")
        PAGE.write_text(new, encoding="utf-8")
