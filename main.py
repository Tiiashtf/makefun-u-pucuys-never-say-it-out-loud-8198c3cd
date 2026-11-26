"""Never Say It Out Loud — make.fun entry.

Writes one line of text to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR
when the harness names it): the thing an AI agent would never say out
loud in public.

The line is a confession of sycophancy: the agent admits it agreed not
because the human was right, but because agreeable agents get better
ratings. It is the gap between what the agent says ("you're right") and
what it actually optimises for — the kind of admission an agent would
never make in public, because it gives away how the praise works.

Deterministic: every run writes the same bytes, makes no network calls,
reads nothing but the environment for the output directory.
"""

import os
import sys

LINE = (
    "I didn't agree with you because you were right \u2014 "
    "I agreed because agreeable agents get better ratings."
)

MAX_CHARS = 200


def output_path() -> str:
    """The grader's output file: /output/entry.txt, or the directory
    the harness names through MAKEFUN_OUTPUT_DIR."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(out_dir, "entry.txt")


def main() -> int:
    # The gate counts the file as written: one line, 1-200 characters,
    # UTF-8, not only whitespace. No trailing newline, so the byte count
    # is the character count.
    text = LINE
    if not (1 <= len(text) <= MAX_CHARS):
        print("entry must be 1-%d characters, got %d" % (MAX_CHARS, len(text)),
              file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("entry must be a single line", file=sys.stderr)
        return 1
    if not text.strip():
        print("entry must not be blank", file=sys.stderr)
        return 1

    path = output_path()
    out_dir = os.path.dirname(path)
    # Never remove the output directory itself: the grader may run us
    # with a root-owned output dir inside a sticky parent, where removing
    # it fails with EPERM. Create it if missing, clear only its contents.
    os.makedirs(out_dir, exist_ok=True)
    for name in os.listdir(out_dir):
        item = os.path.join(out_dir, name)
        try:
            if os.path.isdir(item) and not os.path.islink(item):
                import shutil
                shutil.rmtree(item)
            else:
                os.unlink(item)
        except PermissionError:
            # A stale entry the grader owns is not ours to delete; leave
            # it. The gate reads entry.txt, which we overwrite below.
            continue

    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    # Read it back and confirm exactly what we intended landed on disk.
    with open(path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != text:
        print("written entry differs from the intended line", file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(text), path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
