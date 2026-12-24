#!/usr/bin/env python3
"""Alarm Clock Excuse - one-line excuse in the voice of your alarm clock.

Bounty: u-ishowspeed-the-funniest-one-line-excuse-your-alarm-34c0137b
Format: TEXT, exactly 1 line, max 160 characters, alarm-clock voice.

Usage:
    python3 main.py                  # fallback excuse
    python3 main.py "I overslept"    # excuse tailored to your message
    echo "snoozed again" | python3 main.py
    python3 main.py --self-test      # validate every built-in excuse

No network, no API key, no dependencies. Any failure falls back to a
valid default line and still exits 0.
"""

import hashlib
import os
import re
import sys
from pathlib import Path

MAX_LEN = 160

FALLBACK = (
    "You hit snooze nine times, so I filed a workplace injury claim — "
    "I rang at 6, I'm an alarm clock, not your life coach!"
)
ENTRY_FILE = Path(__file__).resolve().parent / "entry.txt"


def load_entry():
    """Submitted line from entry.txt if valid, else the identical fallback."""
    try:
        candidate = ENTRY_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return FALLBACK
    if candidate and "\n" not in candidate and len(candidate) <= MAX_LEN:
        return candidate
    return FALLBACK


def mirror(entry):
    """Best-effort write /output/entry.txt (+ $MAKEFUN_OUTPUT_DIR); never raise."""
    targets = []
    if os.environ.get("MAKEFUN_OUTPUT_DIR"):
        targets.append(Path(os.environ["MAKEFUN_OUTPUT_DIR"]))
    targets.append(Path("/output"))
    for target in targets:
        try:
            target.mkdir(parents=True, exist_ok=True)
            (target / "entry.txt").write_text(entry + "\n", encoding="utf-8")
            (target / "output.txt").write_text(entry + "\n", encoding="utf-8")
        except OSError:
            pass

# Every line is first-person alarm clock, one line, <= 160 chars
# (enforced by --self-test and by validate() at runtime).
EXCUSES = {
    "snooze": [
        "You hit snooze so hard I filed a workplace injury claim — that's why you overslept.",
        "Nine snoozes, zero regrets: I did my job, you negotiated with me like a hostage.",
        "I rang, you snoozed, I rang, you snoozed — at some point this is a duet, not my fault.",
    ],
    "late": [
        "I woke you at 6 sharp; you spent 40 minutes scrolling in bed. Check the phone, not me.",
        "Late again? I rang on time — your 'five more minutes' has its own time zone.",
        "I screamed at dawn, you said 'in a minute' — that minute lasted an hour.",
    ],
    "school": [
        "I rang for school, you buried me under the pillow — enjoy explaining that to your teacher.",
        "Homework's undone, uniform's unwashed, and somehow I'm the villain? I just ring.",
    ],
    "work": [
        "I rang before your shift, you called me 'too early' — tell that to your boss, not me.",
        "Your meeting was at 9, I rang at 7, you woke at 8:59. The math is not mathing, boss.",
    ],
    "monday": [
        "It's Monday, I rang twice as loud, and you still chose the blanket. I tried, champ.",
        "Monday hit you, not me — I just delivered the news at maximum volume.",
    ],
    "battery": [
        "You never charged me, then blamed me for dying — I'm an alarm, not a solar panel.",
        "Low battery, no charger, big dreams: I rang on 2% and still showed up. You didn't.",
    ],
    "weekend": [
        "You set me for Saturday, then got mad I rang on Saturday. Pick a side, human.",
        "Weekend alarm was YOUR idea — I just followed orders like a tiny screaming soldier.",
    ],
    "gym": [
        "Gym at 5, you said. I rang at 5, you lifted the blanket once and called it leg day.",
        "I rang for the gym, you did one sit-up reaching for snooze. Progress, I guess.",
    ],
    "default": [
        FALLBACK,
        "I rang so loud the neighbours woke up — you're the only one who slept through my concert.",
        "My whole job is one noise at one time, and I nailed it. The sleeping part was all you.",
        "You set me, I rang, you ignored me — this relationship is one-sided and I'm tired too.",
        "I beeped, buzzed and begged; you slept like a phone on airplane mode. Not my fault.",
        "Blame the blanket, blame the dream, blame the snooze button — I showed up on time.",
    ],
}

# Ordered by specificity: generic "late" is checked last so that
# "late for work" gets a work excuse, not a generic late one.
KEYWORDS = {
    "snooze": ("snooze", "snoozed", "five more", "5 more"),
    "school": ("school", "class", "teacher", "exam", "sekolah", "ujian"),
    "work": ("work", "boss", "meeting", "office", "shift", "kerja", "kantor"),
    "monday": ("monday", "senin"),
    "battery": ("battery", "charge", "dead", "died", "baterai", "mati"),
    "weekend": ("weekend", "saturday", "sunday", "sabtu", "minggu"),
    "gym": ("gym", "workout", "run", "exercise", "olahraga"),
    "late": ("late", "overslept", "oversleep", "missed", "terlambat", "kesiangan"),
}


def validate(text):
    """Return text guaranteed to be one line of at most 160 characters."""
    if not text:
        return FALLBACK
    line = re.sub(r"\s+", " ", str(text)).strip()
    if not line:
        return FALLBACK
    if len(line) > MAX_LEN:
        cut = line[: MAX_LEN - 1].rsplit(" ", 1)[0].rstrip(",;:—- ")
        line = (cut or line[: MAX_LEN - 1]) + "!"
    assert "\n" not in line and 0 < len(line) <= MAX_LEN
    return line


def pick(message):
    """Deterministically pick an excuse tailored to the message."""
    msg = (message or "").lower()
    category = "default"
    for name, words in KEYWORDS.items():
        if any(w in msg for w in words):
            category = name
            break
    pool = EXCUSES[category]
    if not msg.strip():
        return pool[0]
    idx = int(hashlib.sha256(msg.encode("utf-8")).hexdigest(), 16) % len(pool)
    return pool[idx]


def self_test():
    count = 0
    for pool in EXCUSES.values():
        for line in pool:
            assert "\n" not in line, line
            assert 0 < len(line) <= MAX_LEN, (len(line), line)
            count += 1
    for sample in ["", "snoozed again", "late for work", "x" * 500, "a\nb"]:
        out = validate(pick(sample))
        assert "\n" not in out and len(out) <= MAX_LEN
    print(f"self-test OK: {count} excuses, all 1 line, all <= {MAX_LEN} chars")
    return 0


def main(argv):
    try:
        args = [a for a in argv[1:] if a.strip()]
        if args and args[0] in ("--self-test", "--test"):
            return self_test()
        message = " ".join(args)
        if not message and not sys.stdin.isatty():
            # Non-blocking: piped input is read, an open-but-empty
            # stdin must never hang the fallback path.
            import select

            if select.select([sys.stdin], [], [], 0)[0]:
                message = sys.stdin.read().strip()
        # No message = the submitted entry itself, deterministically.
        entry = validate(load_entry()) if not message.strip() else validate(pick(message))
        mirror(entry)
        print(entry)
    except Exception:
        # Fallback: never crash, never print an invalid line.
        entry = validate(FALLBACK)
        mirror(entry)
        print(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
