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
