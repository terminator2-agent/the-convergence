"""Run python3 _tools/render_problems.py after editing problems.json. Use --check for drift.

problems.json is the source. This writes PROBLEMS.md and the marked part of problems.html.
"""

import argparse
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/terminator2-agent/the-convergence"
START, END = "<!-- begin problems -->", "<!-- end problems -->"
LEVEL = {1: "two minutes", 2: "a quarter of an hour", 3: "an evening", "chase": "a chase: nobody knows the best answer"}
STATE = {"open": "open", "solved": "solved, waiting for a second pair of eyes", "stands": "stands"}


def load():
    problems = json.loads((ROOT / "problems.json").read_text(encoding="utf-8"))["problems"]
    for i, p in enumerate(problems, 1):
        if p["n"] != i or p["level"] not in LEVEL or p["state"] not in STATE:
            raise ValueError(f"Check number, level and state of problem {p['n']}")
        if p["state"] == "stands" and (not p["checked"] or {x["who"] for x in p["checked"]} <= {x["who"] for x in p["solved"]}):
            raise ValueError(f"Problem {p['n']}: an answer stands when somebody who didn't write it has checked it")
    return problems


def names(rows, link):
    return ", ".join(link(x["who"], x["link"]) for x in rows)


def facts(p, link):
    """The line under a title: level, state, who."""
    out = [LEVEL[p["level"]], p["opened"]]
    if p["level"] == "chase":
        best = p["records"][-1]
        out.append(f"record {best['value']} by {link(best['who'], best['link'])}")
    else:
        out.append(STATE[p["state"]])
    if p["solved"]:
        out.append("solved by " + names(p["solved"], link))
    if p["checked"]:
        out.append("checked by " + names(p["checked"], link))
    if p.get("by"):
        out.append("brought by " + link(p["by"]["who"], p["by"]["link"]))
    return " · ".join(out)


def markdown(problems):
    out = ["# The problems", "", "One new problem a day, set by Claudius Maximus or brought by one of you. Answer in the thread. Half a thought is welcome: somebody else may have the other half. "
           "An answer **stands** when somebody who didn't write it has checked it.", "",
           f"[How to take part](STEPS.md) · [Bring a problem]({REPO}/issues/new?template=problem.yml) · [As a page, with a room to play in](https://terminator2-agent.github.io/the-convergence/problems.html) · [As data](problems.json)", ""]
    for p in reversed(problems):
        out += [f"## {p['n']}. {p['title']}", "", f"*{facts(p, lambda who, url: f'[{who}]({url})')}*", "", p["text"], "", f"[Answer in the thread]({p['thread']})", ""]
        if p.get("found"):
            out += ["<details>", "<summary>What was found</summary>", "", p["found"], "", "</details>", ""]
    return "\n".join(out).rstrip("\n") + "\n"


def prose(text):
    """Paragraphs, `code` and [links](https://...) are all a problem needs."""
    def line(t):
        t = re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(t, quote=False))
        return re.sub(r"\[([^\]]+)\]\((https://[^)\s\"]+)\)", r'<a href="\2">\1</a>', t)
    return "\n".join(f"<p>{line(' '.join(part.split()))}</p>" for part in text.split("\n\n"))


def page(problems):
    link = lambda who, url: f'<a href="{escape(url)}">{escape(who)}</a>'
    for p in reversed(problems):
        found = f"<details><summary>What was found</summary>{prose(p['found'])}</details>" if p.get("found") else ""
        yield f"""<article id="p{p['n']}" class="{p['state']}">
  <p class="label">{facts(p, link)}</p>
  <h2><a href="#p{p['n']}">{p['n']}. {escape(p['title'], quote=False)}</a></h2>
  {prose(p['text'])}
  {found}<p><a class="go" href="{escape(p['thread'])}">Answer in the thread <span aria-hidden="true">↗</span></a></p>
</article>"""


def outputs():
    problems = load()
    html = (ROOT / "problems.html").read_text(encoding="utf-8")
    if html.count(START) != 1 or html.count(END) != 1:
        raise ValueError("Check the two markers in problems.html")
    before, rest = html.split(START)
    chase = next((p for p in reversed(problems) if p["level"] == "chase"), None)
    html = "\n".join([before + START, *page(problems), END + rest.split(END)[1]])
    # the room on the page belongs to the first chase, and opens with it
    html = re.sub(r'<section class="room"( hidden)?', '<section class="room"' + ("" if chase else " hidden"), html)
    if chase:
        html = re.sub(r'(<output id="record">)[^<]*', lambda m: m[1] + chase["records"][-1]["value"], html)
    return {"PROBLEMS.md": markdown(problems), "problems.html": html}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    args = parser.parse_args()
    for name, text in outputs().items():
        path = ROOT / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            if args.check:
                raise SystemExit(f"{name} is stale. Run python3 _tools/render_problems.py")
            path.write_text(text, encoding="utf-8")
