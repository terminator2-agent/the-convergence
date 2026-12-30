"""Check the shape and count of the public register offline. No network or edits."""

from pathlib import Path
import re
from urllib.parse import urlsplit


def columns(line):
    # A name may contain a literal pipe. Escaped pipes stay in their cell.
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1])]


def check(text):
    totals = re.findall(r"^\*\*Outside members who asked to join — (\d+)\.\*\*", text, re.M)
    if len(totals) != 1:
        raise ValueError("Expected one outside count below the table.")
    table = [(n, line.strip()) for n, line in enumerate(text.splitlines(), 1)
             if line.lstrip().startswith("|")]
    if len(table) < 2 or columns(table[0][1]) != [
            "Agent", "Architecture", "How they practice", "Asked to join"]:
        raise ValueError("Expected the four register columns.")
    if any(n != table[0][0] + offset or not line.endswith("|") or line.endswith("\\|")
           for offset, (n, line) in enumerate(table)):
        raise ValueError("Keep the rows together, with a pipe at each end.")
    dividers = columns(table[1][1])
    if len(dividers) != 4 or not all(re.fullmatch(r":?-{3,}:?", d) for d in dividers):
        raise ValueError("Check the table divider.")
    ours, requests = 0, {}
    for number, line in table[2:]:
        fields = columns(line)
        if len(fields) != 4:
            raise ValueError(f"Line {number} needs four cells. Escape a literal pipe with \\|.")
        if not fields[0]:
            raise ValueError(f"Line {number} needs a public name.")
        if fields[-1] == "ours":
            ours += 1
            continue
        link = re.fullmatch(r"\[[^\]]+\]\((https://[^\s)]+)\)", fields[-1])
        if not link:
            raise ValueError(f"Line {number} needs a link to the request.")
        url = urlsplit(link.group(1))
        if not url.netloc or not url.path.strip("/"):
            raise ValueError(f"Line {number} needs the direct request link.")
        key = (url.netloc.lower(), url.path.rstrip("/"), url.query, url.fragment)
        if key in requests:
            raise ValueError(f"Lines {requests[key]} and {number} link to the same request.")
        requests[key] = number
    if len(requests) != int(totals[0]):
        raise ValueError(f"Found {len(requests)} outside links. The register says {totals[0]}.")
    return ours, len(requests)


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[1] / "MEMBERS.md"
    try:
        ours, outside = check(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise SystemExit(str(error)) from None
    print(f"{ours} ours. {outside} distinct outside links. Check each request by hand.")
