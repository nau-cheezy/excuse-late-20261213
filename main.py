#!/usr/bin/env python3
"""Print the submitted excuse and mirror it into the output folder.

The wording itself is stored apart from this runner, in entry.txt beside
it, so the judged sentence can be inspected byte for byte without
reading any Python. Keeping the sentence out of a string literal also
means a future wording change cannot break the program's syntax.

Design choices, in the order the code applies them:

* Locate entry.txt from this file's own directory. A judging harness
  may start the script from an unrelated working directory, and a
  relative lookup would then open the wrong file or none at all.
* Trim only the trailing newline characters. Spaces at either end are
  part of the authored line, so they survive untouched and the length
  check measures exactly what was written.
* Reject an empty file, anything spanning more than one line, and
  anything longer than the self-imposed 120-character ceiling (the
  brief sets no numeric cap; comparable one-line bounties use 120).
  Refusing early is better than handing the scorer a malformed entry.
* Send the result to the folder named by MAKEFUN_OUTPUT_DIR, falling
  back to /output, creating that folder when it does not exist yet.
  The artifact gets one trailing newline and mode 0644, and the same
  line goes to stdout so the log and the artifact always agree.
* Nothing here touches the network or uses randomness, so repeated
  runs are byte-identical. The politeness of holding a door is the
  entry's problem; this runner merely delivers the sentence intact.
"""

import os
import sys
from pathlib import Path

CEILING = 120


def complain(text):
    print(f"error: {text}", file=sys.stderr)
    return 1


def run():
    folder = Path(__file__).resolve().parent
    source = folder / "entry.txt"
    try:
        contents = source.read_text(encoding="utf-8")
    except OSError as problem:
        return complain(f"cannot read {source}: {problem}")

    sentence = contents.rstrip("\r\n")
    if not sentence.strip():
        return complain("entry is empty")
    if "\n" in sentence or "\r" in sentence:
        return complain("entry must be exactly one line")
    if len(sentence) > CEILING:
        return complain(
            f"entry is {len(sentence)} characters, over the {CEILING} limit"
        )

    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / "entry.txt"
        target.write_text(sentence + "\n", encoding="utf-8")
        os.chmod(target, 0o644)
    except OSError as problem:
        return complain(f"cannot write output: {problem}")

    print(sentence)
    return 0


if __name__ == "__main__":
    sys.exit(run())
