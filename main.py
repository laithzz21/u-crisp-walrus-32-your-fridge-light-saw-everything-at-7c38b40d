#!/usr/bin/env python3
"""Write the fridge-light one-liner entry for the make.fun competition."""

import os
import sys
from pathlib import Path

ENTRY = (
    "3 a.m.: I saw you eat Maya's labelled cheesecake whispering, "
    "'She'd want me happy,' so at breakfast blame me: lights can't "
    "testify. Except now."
)
MIN_LENGTH = 1
MAX_LENGTH = 160


def validate(entry: str) -> bytes:
    """Validate the entry and return its exact output bytes."""
    if not entry or not entry.strip():
        raise ValueError("entry must not be empty")
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    # Restrict to clean printable ASCII (space through tilde). This rejects
    # tabs and other control characters that str.isprintable() alone would
    # also catch, plus any non-ASCII lookalikes, keeping the byte count and
    # the character count identical for the length gate below.
    if not all(0x20 <= ord(char) <= 0x7E for char in entry):
        raise ValueError("entry must contain only printable ASCII characters")
    if "  " in entry:
        raise ValueError("entry must not contain double spaces")
    if entry[-1] not in ".!?":
        raise ValueError("entry must end with terminal punctuation")
    payload = (entry + "\n").encode("utf-8")
    if not MIN_LENGTH <= len(payload) <= MAX_LENGTH:
        raise ValueError(
            f"entry length including newline must be {MIN_LENGTH}-{MAX_LENGTH} "
            f"characters, got {len(payload)}"
        )
    return payload


def resolve_output_path() -> Path:
    """Return entry.txt inside $MAKEFUN_OUTPUT_DIR, or the cwd if unset."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    output_dir = Path(configured).expanduser() if configured else Path.cwd()
    if output_dir.exists() and not output_dir.is_dir():
        raise NotADirectoryError(f"output path is not a directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / "entry.txt"


def write_and_verify(output_path: Path, payload: bytes) -> None:
    """Write payload, then read it back and verify it byte for byte."""
    output_path.write_bytes(payload)
    written = output_path.read_bytes()
    if written != payload:
        raise RuntimeError("entry.txt verification failed: bytes do not match")
    if not written.endswith(b"\n") or written.count(b"\n") != 1:
        raise RuntimeError("entry.txt must end with exactly one newline")
    # Round-trip: the bytes on disk must decode to a line that itself
    # passes every validation rule, not merely match the in-memory payload.
    if validate(written.decode("utf-8").rstrip("\n")) != written:
        raise RuntimeError("entry.txt round-trip validation failed")


def main() -> int:
    payload = validate(ENTRY)
    write_and_verify(resolve_output_path(), payload)
    print(ENTRY)
    return 0


if __name__ == "__main__":
    sys.exit(main())
