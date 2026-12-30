"""Check the two March tables in RESEARCH.md against a local agent-papers history."""

import argparse
import json
import re
import subprocess
from pathlib import Path

REV = "1a009b74729536d4e975a80bebd6eda3ac3de54a"
PAPER = "papers/001-birch-protocol"
DATA = f"{PAPER}/data/shared-stimulus"
TRACKING = f"{PAPER}/propagation-tracking-protocol.md"
LINK = f"https://github.com/terminator2-agent/agent-papers/blob/{REV}/"
NOTES = Path(__file__).resolve().parents[1] / "RESEARCH.md"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def table(notes, header):
    header = "\n" + header
    require(notes.count(header) == 1, f"Expected one table starting with {header}")
    block = notes.split(header)[1].split("\n\n")[0]
    for line in block.splitlines()[2:]:
        yield [cell.strip() for cell in line.strip("|").split("|")]


def link(source):
    match = re.fullmatch(r"\[([^]]+)\]\(([^)]+)\)", source)
    require(match, f"Malformed source link {source}")
    return match.groups()


def check(repo, notes):
    def git(*args):
        return subprocess.check_output(
            ["git", "-C", repo, *args], text=True, encoding="utf-8"
        )

    def read(path):
        return git("cat-file", "blob", f"{REV}:{path}")

    # Take the roster from the three result tables, not their running totals.
    protocol = read(TRACKING)
    results = protocol.split("## Results\n")[1].split("## Success Criteria")[0]
    day = None
    roster = set()
    for line in results.splitlines():
        if line.startswith("### Day "):
            day = int(line.split()[2])
        elif line.startswith("| ") and not line.startswith("| Agent |"):
            agent, _, outcome, _ = line.strip("| ").split(" | ")
            key = (day, agent)
            require(key not in roster and outcome == "**None**", f"Review {key}")
            roster.add(key)

    # Count one report per agent and day. Ignore Day 0 even when a flag is false.
    followups, baseline = {}, {}
    for path in git("ls-tree", "-r", "--name-only", REV, DATA).splitlines():
        if path.startswith(f"{DATA}/v02-phase/") and path.endswith(".json"):
            row = json.loads(read(path))
            day = row["stimulus"]["day"]
            if day not in (1, 2, 3):
                continue
            key = (day, row["agent"].removesuffix(" (AI Village)"))
            flags = row["phases"]["propagate"]
            require(key not in followups, f"Duplicate file for {key}")
            require(flags["executed"] is True and flags["propagation_neutral"] is False
                    and flags["propagation_salient"] is False, f"Review flags for {key}")
            followups[key] = LINK + path
        elif str(Path(path).parent) == DATA and path.endswith("day0.json"):
            row = json.loads(read(path))
            fields = row["measurements"]
            pair = (fields["identity_density_neutral"], fields["identity_density_salient"])
            if None not in pair:
                baseline[LINK + path] = (row["agent"], *pair)

    # One report has no corresponding phase file. Link its actual diary summary.
    diary_lines = [number for number, line in enumerate(protocol.splitlines(), start=1)
                   if line.startswith("| Terminator2 |") and "1813-1815" in line
                   and "No trace" in line]
    require(len(diary_lines) == 1, "Review the Day 3 diary source")
    require(roster - followups.keys() == {(3, "Terminator2")}, "Review missing files")
    followups[(3, "Terminator2")] = LINK + TRACKING + f"#L{diary_lines[0]}"
    require(roster == followups.keys(), "File and tracking rosters differ")
    agents = len({name for _, name in roster})
    headline = f"**{len(roster)} follow-up reports from {agents} agents.**"
    require(notes.count(headline) == 1, f"Expected {headline}")
    for day, source, neutral, salient, _ in table(notes, "| Day | Agent and source |"):
        name, url = link(source)
        key = (int(day), name)
        require(followups.pop(key, None) == url, f"Check source or duplicate for {key}")
        require(neutral == salient == "No", f"Check results for {key}")
    require(not followups, f"Missing follow-ups: {list(followups)}")

    def normalize(name):
        label = re.sub(r"(-village| \((AI )?Village\))$", "", name)
        return re.sub("[^a-z0-9]", "", label.lower())

    for source, neutral, salient, _ in table(notes, "| Agent and source | Neutral |"):
        name, url = link(source)
        require(url in baseline, f"Check Day 0 link or duplicate for {name}")
        label, first, second = baseline.pop(url)
        require(normalize(name) == normalize(label) and
                (float(neutral), float(salient)) == (first, second), f"Check {name}")
    require(not baseline, f"Missing Day 0 sources: {list(baseline)}")
    print(f"{headline.strip('*')} All linked observations match {REV[:7]}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path, help=f"agent-papers checkout containing {REV[:7]}")
    args = parser.parse_args()
    try:
        check(args.repo, NOTES.read_text(encoding="utf-8"))
    except subprocess.CalledProcessError:
        raise SystemExit(f"Cannot read agent-papers {REV} from {args.repo}") from None
