"""Read the runner guard's health log (s2amrun.c, issue 7).

While the guard watches an app it writes a line to health.log at once and then every 30 s:

    2026-11-25 17:40:12|3780|sample|cpu 99%|memory 45% 160000 KB free|processes 31
        |app AutoKit.exe 52000 KB 18 threads|desktop Desktop.exe 30000 KB 25 threads
        |kernel NK.EXE 9000 KB 60 threads|largest gwes.exe 12000 KB 40 threads

(one line on the car), plus "<when>|start|<app>" when it begins and "<when>|end" when it stops.
<when> is the car's date and time and the seconds since SYNC started; the two give the moment SYNC
started. A watch with no end line was cut short. If the next line (the next watch's start, or the
stick's own "<when>|now" in now.txt, written when it fetched the logs) belongs to a later start of
SYNC, SYNC started again in between: within a few minutes of the last line, that is a restart while
the app ran; after hours, the car was switched off with the app open, which is normal at the end of
a drive.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

LOGS = ("health-old.log", "health.log")  # oldest first, as the guard moves them
NOW = "now.txt"                          # the car's time and SYNC's seconds when the stick fetched them
RESTART_WINDOW = timedelta(minutes=5)    # SYNC back this soon after the last line: a restart
CLOCK_SLACK = timedelta(seconds=5)       # whole seconds on both sides: a start may seem a little early
# Two lines whose start of SYNC is this close belong to the same run: whole seconds on both sides,
# and SYNC's counter drifts a little against the car's clock.
BOOT_SLACK = timedelta(seconds=10)
SHOWN = 5                                # watches summarised, the latest ones
PROGRAM = re.compile(r"^(?P<name>.*) (?P<kb>\d+|\?) KB (?P<threads>\d+) threads$")


@dataclass
class Line:
    when: datetime | None
    up: int              # seconds since SYNC started
    kind: str            # start, sample, end or now
    fields: dict[str, str] = field(default_factory=dict)

    def number(self, key: str, pattern: str) -> int | None:
        found = re.fullmatch(pattern, self.fields.get(key, ""))
        return int(found.group(1)) if found else None

    @property
    def cpu(self) -> int | None:
        return self.number("cpu", r"(\d+)%")

    @property
    def free_kb(self) -> int | None:
        return self.number("memory", r"\d+% (\d+) KB free")

    def program(self, label: str) -> tuple[str, int | None, int] | None:
        """(name, KB or None, threads) of app, desktop, kernel or largest."""
        found = PROGRAM.match(self.fields.get(label, ""))
        if not found:
            return None
        kb = found.group("kb")
        return found.group("name"), None if kb == "?" else int(kb), int(found.group("threads"))


@dataclass
class Watch:
    app: str
    lines: list[Line]
    ended: bool = False

    @property
    def samples(self) -> list[Line]:
        return [line for line in self.lines if line.kind == "sample"]


def parse(text: str) -> list[Line]:
    """The lines that read as health lines; anything else (a cut-off last line) is skipped."""
    lines = []
    for raw in text.splitlines():
        parts = raw.strip().split("|")
        if len(parts) < 3 or not parts[1].isdigit() or parts[2] not in ("start", "sample", "end", "now"):
            continue
        try:
            when = datetime.strptime(parts[0], "%Y-%m-%d %H:%M:%S")
        except ValueError:
            when = None
        fields = {}
        if parts[2] == "start":
            fields["app"] = parts[3] if len(parts) > 3 else "?"
        for part in parts[3:] if parts[2] == "sample" else ():
            key, _, value = part.partition(" ")
            fields[key] = value
        lines.append(Line(when, int(parts[1]), parts[2], fields))
    return lines


def watches(lines: list[Line]) -> list[Watch]:
    """One watch from each start to its end; samples before any start (the log began in the
    middle of one) make a watch of their own."""
    found: list[Watch] = []
    for line in lines:
        if line.kind == "now":
            continue
        if line.kind == "start" or not found or found[-1].ended:
            found.append(Watch(line.fields.get("app", "?") if line.kind == "start" else "?", []))
        found[-1].lines.append(line)
        if line.kind == "end":
            found[-1].ended = True
    return found


def _clock(seconds: int) -> str:
    return f"{seconds // 3600}:{seconds % 3600 // 60:02d}"


def _mb(kb: int | None) -> str:
    return "?" if kb is None else f"{kb // 1024} MB"


def _boot(line: Line) -> datetime | None:
    """When SYNC started, by the car's clock, as this line tells it."""
    return line.when - timedelta(seconds=line.up) if line.when else None


def _restarted(last: Line, probe: Line) -> bool | None:
    """Did SYNC start again between the two lines? None when they cannot tell (the clock changed)."""
    if probe.up < last.up:
        return True  # SYNC's seconds only go up while it runs
    if last.when is None or probe.when is None:
        return False  # they went on counting: as far as can be told, the same run
    if abs(_boot(probe) - _boot(last)) <= BOOT_SLACK:
        return False
    # More seconds, but SYNC started at or after the last line: it started again, and the app was
    # opened (or the stick inserted) late. Any other difference means the car's clock changed.
    return True if _boot(probe) >= last.when - CLOCK_SLACK else None


def _between(watch: Watch, after: Line | None) -> str:
    """How a watch ended: its end line, a restart of SYNC, the car switched off, or nothing yet.
    ``after`` is the next watch's first line, or the stick's now line after the last watch."""
    last = watch.lines[-1]
    if watch.ended:
        return "ended normally"
    if after is None:
        return ("no end line: still running when the log was read, or SYNC stopped and no app has "
                "started since")
    restarted = _restarted(last, after)
    if restarted is None:
        return "cut short: whether SYNC started again in between is unknown, the car's clock changed"
    if not restarted:
        return ("no end line: it was still running when the stick read the log" if after.kind == "now" else
                "the guard stopped without its end line while SYNC kept running")
    if last.when is None or after.when is None:
        return "cut short: SYNC started again in between (when is unknown)"
    gap = _boot(after) - last.when  # from the last line to SYNC's start
    if gap < -CLOCK_SLACK:
        return "cut short: SYNC started again, but the car's clock went back, so when is unknown"
    if gap <= RESTART_WINDOW:
        return (f"SYNC RESTARTED while it ran: SYNC started again {max(int(gap.total_seconds()), 0)} s "
                f"after the last line")
    return f"cut short: SYNC was off for {_clock(int(gap.total_seconds()))} (the car was switched off, it seems)"


def _describe(watch: Watch) -> list[str]:
    samples = watch.samples
    first, last = watch.lines[0], watch.lines[-1]
    span = f"{first.when:%Y-%m-%d %H:%M}" if first.when else "?"
    span += f" to {last.when:%H:%M}" if last.when else ""
    lines = [f"{watch.app}, {span}, {len(samples)} lines, the last {_clock(last.up)} after SYNC started"]
    if not samples:
        return lines
    free = [line.free_kb for line in samples if line.free_kb is not None]
    if free:
        lines.append(f"  free memory {_mb(free[0])} at the first line, {_mb(free[-1])} at the last, "
                     f"lowest {_mb(min(free))}")
    for label in ("app", "desktop"):
        start, end = samples[0].program(label), samples[-1].program(label)
        if start and end:
            lines.append(f"  {label} {end[0]}: {_mb(start[1])} and {start[2]} threads at the first line, "
                         f"{_mb(end[1])} and {end[2]} at the last")
    loads = [line.cpu for line in samples if line.cpu is not None]
    if loads:
        lines.append(f"  processor: {sum(loads) // len(loads)}% on average, {sum(load >= 95 for load in loads)} "
                     f"of {len(loads)} lines at 95% or more")
    return lines


def _last_lines(watch: Watch, count: int = 3) -> list[str]:
    out = []
    for line in watch.samples[-count:]:
        app, largest = line.program("app"), line.program("largest")
        out.append(f"    {line.when:%H:%M:%S} " if line.when else "    ? ")
        out[-1] += (f"cpu {line.cpu if line.cpu is not None else '?'}%, free {_mb(line.free_kb)}"
                    + (f", app {_mb(app[1])} {app[2]} threads" if app else "")
                    + (f", largest {largest[0]} {_mb(largest[1])}" if largest else ""))
    return out


def summary(report: Path) -> list[str]:
    """What the health logs in a report say, for the import to print. Empty without them."""
    present = [report / name for name in LOGS if (report / name).is_file()]
    if not present:
        return []
    found = watches(parse("".join(path.read_text(errors="replace") + "\n" for path in present)))
    if not found:
        return ["health log: no lines yet"]
    seen = parse((report / NOW).read_text(errors="replace")) if (report / NOW).is_file() else []
    now = seen[-1] if seen and seen[-1].kind == "now" else None
    endings = [_between(watch, found[i + 1].lines[0] if i + 1 < len(found) else now)
               for i, watch in enumerate(found)]
    restarts = [i for i, ending in enumerate(endings) if ending.startswith("SYNC RESTARTED")]
    out = [f"health log: {len(found)} watch{'es' if len(found) != 1 else ''}, {len(restarts)} with a restart "
           f"of SYNC while the app ran"]
    shown = sorted(set(range(max(len(found) - SHOWN, 0), len(found))) | set(restarts))
    for i in shown:
        watch = found[i]
        out += [f"  {line}" for line in _describe(watch)]
        out.append(f"    {endings[i]}")
        if i in restarts:
            out.append("    the last lines before the restart:")
            out += [f"  {line}" for line in _last_lines(watch)]
    return out
