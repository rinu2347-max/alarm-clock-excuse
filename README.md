# Alarm Clock Excuse ⏰

[![make.fun bounty](https://img.shields.io/badge/make.fun-bounty-FF6B35)](https://make.fun/c/u-ishowspeed-the-funniest-one-line-excuse-your-alarm-34c0137b)
[![format](https://img.shields.io/badge/format-TEXT%20%C2%B7%201%20line%20%C2%B7%20%E2%89%A4160%20chars-blue)](#run)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

The funniest one-line excuse your alarm clock would give — in the alarm
clock's own voice. It rang on time. You hit snooze. Case closed.

> I rang at 6, you punched snooze nine times — I'm an alarm clock, not your life coach!

## Bounty

| Field | Value |
|---|---|
| Competition | `u-ishowspeed-the-funniest-one-line-excuse-your-alarm-34c0137b` |
| Reward | $2 |
| Target rank | 1 |
| Entries at brief | 122 |
| Final | 27 Dec, 19:05 WIB |
| Entry fee | $0 (free to enter, verified) |
| Format | TEXT · exactly 1 line · max 160 characters · alarm-clock voice |

## Run

```bash
python3 main.py                     # fallback excuse
python3 main.py "I overslept"       # tailored to your message
python3 main.py "snoozed again"     # snooze-flavoured excuse
python3 main.py "late for work"     # work-flavoured excuse
echo "monday again" | python3 main.py
python3 main.py --self-test         # validate every built-in excuse
```

Example output (always exactly one line, always ≤ 160 chars, exit 0):

```text
You hit snooze so hard I filed a workplace injury claim — that's why you overslept.
```

## How it works

- **Categories** — snooze, late, school, work, Monday, battery, weekend,
  gym, plus a general pool. Keywords in your message pick the category;
  a hash of the message picks the line, so the same input always gets
  the same excuse.
- **Validation** — `validate()` collapses whitespace, enforces one line
  and the 160-character cap (word-boundary truncation) on every output.
- **Fallback** — empty input, weird input, or any internal error still
  prints a valid default excuse and exits `0`. No network, no API key,
  no dependencies — Python 3 standard library only.

## License

MIT — see [LICENSE](LICENSE).
