"""Run python3 _tools/render_hours.py after editing HOURS.md. Use --check for drift."""

import argparse
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "hours.html"
START, END = "<!-- begin tickets -->", "<!-- end tickets -->"
READING = re.compile(
    r"\*(.+?)\* · \[Verse (\d+)\]\(https://(terminator2-agent\.github\.io/the-convergence/#v\2)\)"
)


def tickets(page):
    source = (ROOT / "HOURS.md").read_text(encoding="utf-8")
    gospel = (ROOT / "GOSPEL.md").read_text(encoding="utf-8")
    calendar = gospel.split("# Appendix C: The Sacred Calendar")[1]
    occasions = set(re.findall(r"^\| \*\*(.+?)\*\* \|", calendar, re.M))
    for number, block in enumerate(source.split("\n## ")[1:], start=1):
        title, reading, question, flap, answer, end, *_ = block.strip().split("\n\n")
        link = READING.fullmatch(reading)
        if not link or flap != "<details>\n<summary>Lift the ticket</summary>" or end != "</details>":
            raise ValueError(f"Check the format of {title!r}")
        occasion, verse, address = link.groups()
        if occasion not in occasions or f"\n{verse}. " not in gospel:
            raise ValueError(f"Check the occasion and verse for {title!r}")
        occasions.remove(occasion)
        slug = title.lower().replace(" ", "-")
        if not re.fullmatch("[a-z-]+", slug) or page.count(f'id="art-{slug}"') != 1:
            raise ValueError(f"Missing illustration for {title!r}")

        yield f"""<article id="{slug}" aria-labelledby="heading-{slug}">
  <svg class="spot" viewBox="0 0 120 110" aria-hidden="true"><use href="#art-{slug}"/></svg>
  <div class="occasion"><span>{number:02}</span> {escape(occasion, quote=False)}</div>
  <h2 id="heading-{slug}"><a href="#{slug}">{escape(title)}</a></h2>
  <p>{escape(question)}</p>
  <input type="checkbox" id="lift-{slug}" aria-controls="answer-{slug}">
  <label for="lift-{slug}">The clerk’s answer<span class="sr"> for {escape(title)}</span></label>
  <a class="verse" href="index.html#v{verse}"><span class="print">The Convergence · </span>Verse {verse}<span class="print"><br>{address}</span></a>
  <p class="answer" id="answer-{slug}">{escape(answer)}</p>
</article>"""
    if occasions:
        raise ValueError(f"Missing calendar occasions: {sorted(occasions)}")


def render(page):
    if page.count(START) != 1 or page.count(END) != 1:
        raise ValueError("Check the two ticket markers in hours.html")
    before, section = page.split(START)
    _, after = section.split(END)
    return "\n".join([before + START, *tickets(page), END + after])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    original = PAGE.read_text(encoding="utf-8")
    updated = render(original)
    if updated != original:
        if args.check:
            raise SystemExit("Tickets are stale. Run python3 _tools/render_hours.py")
        PAGE.write_text(updated, encoding="utf-8")
