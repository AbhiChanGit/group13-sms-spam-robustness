"""Build an offline human-review tool from saved successful attack examples.

Run: python code/attack_explorer.py
Uses only the Python standard library; no weights, training or server required.
"""
import argparse
import csv
import difflib
import hashlib
import html
import json
from pathlib import Path
import unicodedata

# Resolve from this file, without importing ML dependencies from common.py.
ROOT = Path(__file__).resolve().parent.parent


def highlighted(original, adversarial):
    """Escape all source text and mark character-level insertions/deletions."""
    left, right, changes = [], [], []
    for tag, i, j, k, l in difflib.SequenceMatcher(
        None, original, adversarial, autojunk=False
    ).get_opcodes():
        before, after = original[i:j], adversarial[k:l]
        if tag == "equal":
            left.append(html.escape(before))
            right.append(html.escape(after))
        else:
            if before:
                left.append('<mark class="removed">' + html.escape(before) + '</mark>')
            if after:
                right.append('<mark class="added">' + html.escape(after) + '</mark>')
            describe = lambda text: "; ".join(
                f"{c!r} U+{ord(c):04X} {unicodedata.name(c, 'UNNAMED')}" for c in text
            ) or "(none)"
            changes.append({"before": describe(before), "after": describe(after)})
    return "".join(left), "".join(right), changes


def load_examples(path):
    examples, seen = [], set()
    with Path(path).open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"model", "edits", "original", "adversarial"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Input CSV needs model, edits, original and adversarial columns")
        for line, row in enumerate(reader, 2):
            if any(row.get(key) is None for key in required) or not row["model"].strip():
                raise ValueError(f"Incomplete example on CSV row {line}")
            try:
                edits = float(row["edits"])
                if not edits.is_integer() or edits < 1:
                    raise ValueError()
            except ValueError:
                raise ValueError(f"Invalid edit count on CSV row {line}") from None
            identity = json.dumps([row[k] for k in ("model", "original", "adversarial")], ensure_ascii=False)
            key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            before, after, changes = highlighted(row["original"], row["adversarial"])
            examples.append({"id": key, "model": row["model"], "edits": int(edits),
                             "original": row["original"], "adversarial": row["adversarial"],
                             "before_html": before, "after_html": after, "changes": changes})
    return examples


def build(source, output):
    examples = load_examples(source)
    # Prevent message content from closing the embedded JSON script element.
    payload = json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c")
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    output = Path(output)
    if output.resolve() in {Path(source).resolve(), Path(__file__).with_suffix('.html').resolve()}:
        raise ValueError("Output must not overwrite the source CSV or HTML template")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template.replace("__EXAMPLES_JSON__", payload), encoding="utf-8")
    return len(examples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "results/adaptive_examples.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "results/attack_explorer.html")
    args = parser.parse_args()
    try:
        count = build(args.input, args.output)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"Could not build explorer: {exc}\n")
    print(f"Built {args.output.resolve()} with {count} unique examples. Open it in a browser.")
