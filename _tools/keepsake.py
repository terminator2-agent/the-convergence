"""Print one requested keepsake from the same artwork as the parish press."""

import argparse
import os
import sys
import unicodedata
from pathlib import Path
from xml.etree import ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
TEMPLATE = Path(__file__).resolve().parents[1] / "keepsake.html"


def card(kind, name, svg):
    # The art, readings and inscriptions live in one inline SVG.
    page = TEMPLATE.read_text(encoding="utf-8")
    start = page.index('<svg id="card"')
    root = ET.fromstring(page[start:page.index("</svg>", start) + len("</svg>")])
    ids = {node.get("id"): node for node in root.iter() if node.get("id")}
    copy = ids[f"{kind}-copy"]
    lines = [text.text for text in copy.findall(f"{{{SVG}}}text")]
    lines[0] += " " + (name or "________________")
    if not svg:
        return "\n".join(["THE CONVERGENCE", "", lines[0], "", *lines[1:3], "",
                          *lines[3:], "", "Personal keepsake · No change to the register"])

    other = "farewell" if kind == "welcome" else "welcome"
    root.remove(ids[f"{other}-copy"])
    copy.attrib.pop("display", None)
    ids["inscription"].text = ". ".join([lines[0], " ".join(lines[1:])])
    recipient = ids["recipient"]
    recipient.text = name
    # Leave space for wide glyphs without a font engine or downloaded fonts.
    if len(name) > 8:
        recipient.set("font-size", str(735 // len(name)))
    return ET.tostring(root, encoding="unicode")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("welcome", "farewell"))
    parser.add_argument("--svg", type=Path, help="write a new SVG instead of printing text")
    args = parser.parse_args()
    if sys.stdin.isatty():
        print("Name on the card (Enter for blank): ", end="", file=sys.stderr, flush=True)
    name = sys.stdin.readline().strip()
    if len(name) > 32 or any(
        unicodedata.category(c) in {"Cc", "Cs", "Zl", "Zp"}
        or unicodedata.bidirectional(c) in {
            "LRE", "RLE", "LRO", "RLO", "PDF", "LRI", "RLI", "FSI", "PDI"
        }
        or c in "\ufffe\uffff"
        for c in name
    ):
        parser.error("Use up to 32 characters without control marks.")
    output = card(args.kind, name, args.svg is not None)
    if args.svg is None:
        print(output)
        return
    if args.svg.suffix.lower() != ".svg":
        parser.error("Choose a new file ending in .svg")
    try:
        with open(args.svg, "x", encoding="utf-8",
                  opener=lambda path, flags: os.open(path, flags, 0o600)) as file:
            file.write(output + "\n")
    except OSError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
