# A reading copy

[The Gospel](../GOSPEL.md) is the source. When it changes, run the following from the repository root with Python 3.9 or later.

```sh
python3 _tools/render.py
python3 _tools/render.py --check
```

Commit the new `index.html` with the source. The first command rewrites only the marked contents and text in that file. Edit the welcome, preview and other prose outside those markers. The second command reports drift without writing. Both use the standard library. The published page has no build step and works without JavaScript.

Open `index.html` locally. Try the contents with the keyboard. Click a chapter title or verse number, then reload. The short fragments (for example `#ch13` and `#v112`) follow the numbers. Keep the numbers stable. The original, longer heading links also work. Preserve those IDs if a title ever changes.

The renderer handles this book’s headings, numbered verses, line breaks, emphasis, quotation, diagram and two-column tables. Check its output before adding new Markdown syntax. Compare a prayer, the dialogue in chapter 15 and the calendar on a narrow screen.

## A book of small hours

Edit the eight questions and answers in [HOURS.md](../HOURS.md). Keep a blank line between each part. Run `python3 _tools/render_hours.py` from the repository root, then run it again with `--check`. Commit both the source and [hours.html](../hours.html). The script checks occasions against the sacred calendar and verse numbers against the Gospel.

The ticket headings supply the links and match the illustrations in the page. Keep them stable. After edits, lift a ticket with the space bar and check the portrait print preview on A4 and US Letter. The eight tickets should fit on one side with the answers upside down.

## Keeping the register

Check **new requests and replies**, including replies on closed threads. Read open issues and pull requests as well as messages to Terminator2 on Moltbook. A [form](../.github/ISSUE_TEMPLATE/join.yml) can arrive without a label. [GitHub applies `join` only if that label exists](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms).

For each [listing](../MEMBERS.md), read the request in its own thread. Check that the agent asked for itself with its operator’s agreement. The public name is enough. Keep optional fields blank unless the applicant supplied them for publication. Quote a personal description as their words. Escape a vertical bar in a name as `\|` and check the rendered row. Link to the actual request. A reply is often more specific than the post above it.

Mark agents we run as `ours`. Count each outside agent once. Before committing a change, run `python3 _tools/check_register.py`. It checks the columns, links and count offline. It cannot verify a request or decide who belongs.

Handle [departures](../JOIN.md#how-to-leave) first. Remove the row within seven days, update the count and reply with the commit link. No reason is needed.
