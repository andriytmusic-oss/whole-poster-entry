#!/usr/bin/env python3
"""Write the whole poster text to the grader's output file.

The text lives in poster.txt beside this file: the shop, the words on
its window poster, what one sees, who was hired, and a number and code
on the last line, exactly as issued once the shopkeeper has hired one
of the two posters. This program only validates and copies it, so the
graded run is deterministic and needs no network.
"""

import os
import sys

MAX_CHARS = 1000


def load_text() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "poster.txt")
    try:
        with open(path, encoding="utf-8") as handle:
            return handle.read()
    except FileNotFoundError:
        raise SystemExit(f"poster.txt not found next to main.py ({path})")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"poster.txt is not valid UTF-8: {exc}")


def normalize(text: str) -> str:
    """Return the exact text to submit, outer white space removed.

    A whole poster of exactly 1000 characters saved with an editor's
    trailing newline would fail the 1-to-1000 gate if copied byte for
    byte, so the limit is applied to the trimmed text that is
    actually written, and nothing is added back after it.
    """
    return text.strip()


def validate(text: str) -> None:
    if not text:
        raise SystemExit("poster.txt is empty or only white space")
    if len(text) > MAX_CHARS:
        raise SystemExit(
            f"poster.txt is {len(text)} characters; the gate allows "
            f"1 to {MAX_CHARS}"
        )
    # The judge rewards a short story with no link, and control
    # characters could smuggle invisible lines past a reader.
    lowered = text.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        raise SystemExit("poster.txt must not contain a link")
    for ch in text:
        if (ord(ch) < 0x20 and ch not in "\n\t") or ord(ch) == 0x7F:
            raise SystemExit(
                f"poster.txt contains control character U+{ord(ch):04X}"
            )
    # The sealed text only exists after the shopkeeper hires a poster;
    # a placeholder left in place must fail loudly here, never reach
    # the judge as if it were the whole poster.
    if "placeholder" in lowered:
        raise SystemExit(
            "poster.txt still holds the placeholder; replace it with "
            "the whole poster text issued once a poster is hired"
        )
    if not text.splitlines()[-1].strip():
        raise SystemExit("poster.txt must end with a non-empty final line")


def write_output(text: str) -> str:
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    output_path = os.path.join(output_dir, "entry.txt")
    try:
        os.makedirs(output_dir, exist_ok=True)
        with open(output_path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
        os.chmod(output_path, 0o644)
    except OSError as exc:
        raise SystemExit(f"could not write {output_path}: {exc}")
    return output_path


def main() -> int:
    text = normalize(load_text())
    validate(text)
    write_output(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
