#!/usr/bin/env python3
"""Entrypoint for the predicted-stocks-week-01 sandbox run.

make.fun executes this file twice in a network-isolated
container and expects identical output both times. All it does
is copy the bind-by-receipt file PREDICTED.json from the repo
root (mounted at /bot) to /output/PREDICTED.json with mode
0644. Live trading runs elsewhere (bot.py, NYSE hours, against
api.predicted.gg); scoring reads the signed window snapshot
from predicted.gg after the deadline. Standard library only,
no clock, no randomness: deterministic bytes.
"""
import os
import sys

SOURCES = (
    "/bot/PREDICTED.json",
    os.path.join(os.path.dirname(os.path.abspath(__file__)),
                 "PREDICTED.json"),
    os.path.join(os.getcwd(), "PREDICTED.json"),
)
DESTINATION = "/output/PREDICTED.json"


def locate():
    for candidate in SOURCES:
        if os.path.isfile(candidate):
            return candidate
    raise FileNotFoundError("PREDICTED.json missing: "
                            + ", ".join(SOURCES))


def emit(source, destination=DESTINATION):
    """Byte-for-byte copy, 0644, never clearing /output.

    Plain open() rather than tempfile.mkstemp: mkstemp's 0600
    mode would leave the file unreadable to the grader.
    """
    folder = os.path.dirname(destination)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(source, "rb") as handle:
        payload = handle.read()
    if not payload.strip():
        raise ValueError("bind file is empty")
    with open(destination, "wb") as handle:
        handle.write(payload)
    os.chmod(destination, 0o644)
    return len(payload)


def main():
    source = locate()
    size = emit(source)
    print(f"{source} -> {DESTINATION}: {size} bytes, mode 0644")
    return 0


if __name__ == "__main__":
    sys.exit(main())
