"""Tests for s2am.health: reading the runner guard's health log (issue 7)."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from s2am import health  # noqa: E402

REST = ("|processes 40|desktop Desktop.exe 30000 KB 25 threads|kernel NK.EXE 9000 KB 60 threads"
        "|largest gwes.exe 12000 KB 40 threads")


def sample(when, up, cpu="99%", free=150000, app="AutoKit.exe 50000 KB 18 threads"):
    return f"2026-11-25 {when}|{up}|sample|cpu {cpu}|memory 50% {free} KB free{REST}|app {app}\r\n"


def start(when, up):
    return f"2026-11-25 {when}|{up}|start|AutoKit.exe\r\n"


def end(when, up):
    return f"2026-11-25 {when}|{up}|end\r\n"


class Parse(unittest.TestCase):
    def test_reads_the_guards_lines_and_skips_the_rest(self):
        lines = health.parse(start("10:00:00", 60) + sample("10:00:00", 60) + "log restarted\r\n"
                             + "2026-11-25 10:00:30|90|samp")  # cut off by the restart
        self.assertEqual([line.kind for line in lines], ["start", "sample"])
        self.assertEqual(lines[0].fields["app"], "AutoKit.exe")
        self.assertEqual(lines[1].cpu, 99)
        self.assertEqual(lines[1].free_kb, 150000)
        self.assertEqual(lines[1].program("app"), ("AutoKit.exe", 50000, 18))
        self.assertEqual(lines[1].program("largest"), ("gwes.exe", 12000, 40))

    def test_unknown_values_read_as_none(self):
        line = health.parse(sample("10:00:00", 60, cpu="?", app="Some App.exe ? KB 3 threads"))[0]
        self.assertIsNone(line.cpu)
        self.assertEqual(line.program("app"), ("Some App.exe", None, 3))
        self.assertIsNone(health.parse(sample("10:00:00", 60, app="none"))[0].program("app"))

    def test_a_watch_runs_from_start_to_end(self):
        found = health.watches(health.parse(sample("09:59:30", 30) + start("10:00:00", 60) + sample("10:00:00", 60)
                                            + end("10:05:00", 360) + sample("10:06:00", 420)))
        self.assertEqual([(w.app, len(w.lines), w.ended) for w in found],
                         [("?", 1, False), ("AutoKit.exe", 3, True), ("?", 1, False)])


class Summary(unittest.TestCase):
    def setUp(self):
        self.report = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.report)

    def summary(self, text, old=""):
        (self.report / "health.log").write_text(text)
        if old:
            (self.report / "health-old.log").write_text(old)
        return "\n".join(health.summary(self.report))

    def test_nothing_without_the_logs(self):
        self.assertEqual(health.summary(self.report), [])
        self.assertEqual(self.summary(""), "health log: no lines yet")

    def test_a_restart_soon_after_the_last_line_is_a_restart(self):
        out = self.summary(start("16:37:00", 95) + sample("16:37:00", 95, cpu="?", free=170000)
                           + sample("17:39:42", 3857, cpu="100%", free=20000)
                           + sample("17:40:12", 3887, cpu="100%", free=12000, app="AutoKit.exe 198000 KB 19 threads")
                           + start("17:41:30", 40) + sample("17:41:30", 40))
        self.assertIn("health log: 2 watches, 1 with a restart of SYNC while the app ran", out)
        self.assertIn("SYNC RESTARTED while it ran: SYNC started again 38 s after the last line", out)
        self.assertIn("the last 1:04 after SYNC started", out)
        self.assertIn("free memory 166 MB at the first line, 11 MB at the last, lowest 11 MB", out)
        self.assertIn("app AutoKit.exe: 48 MB and 18 threads at the first line, 193 MB and 19 at the last", out)
        self.assertIn("processor: 100% on average, 2 of 2 lines at 95% or more", out)
        self.assertIn("the last lines before the restart:", out)
        self.assertIn("17:40:12 cpu 100%, free 11 MB, app 193 MB 19 threads, largest gwes.exe 11 MB", out)

    def test_hours_off_is_a_switched_off_car_not_a_restart(self):
        out = self.summary(start("16:00:00", 95) + sample("16:00:00", 95) + sample("17:00:00", 3695)
                           + "2026-11-26 08:00:00|60|start|AutoKit.exe\r\n")  # the next morning
        self.assertIn("0 with a restart", out)
        self.assertIn("cut short: SYNC was off for 14:59 (the car was switched off, it seems)", out)
        out = self.summary(start("16:00:00", 95) + sample("16:00:00", 95) + start("19:00:00", 60))
        self.assertIn("cut short: SYNC was off for 2:59 (the car was switched off, it seems)", out)

    def test_a_clock_that_went_back_says_so(self):
        out = self.summary(start("16:00:00", 95) + sample("17:00:00", 3695) + start("08:00:00", 60))
        self.assertIn("0 with a restart", out)
        self.assertIn("the car's clock went back, so when is unknown", out)
        out = self.summary(start("16:00:00", 95) + sample("17:00:00", 3695) + start("17:00:02", 4))
        self.assertIn("SYNC started again 0 s after the last line", out)  # seconds are whole on both sides

    def test_an_app_opened_late_after_a_restart_does_not_hide_it(self):
        out = self.summary(start("10:00:00", 60) + sample("11:00:00", 3660) + start("12:02:00", 3680))
        self.assertIn("SYNC RESTARTED while it ran: SYNC started again 40 s after the last line", out)

    def test_the_sticks_now_line_tells_the_last_watch(self):
        log = start("16:37:00", 95) + sample("17:40:12", 3887)
        (self.report / "now.txt").write_text("2026-11-25 17:42:00|70|now\r\n")  # inserted right after
        self.assertIn("1 watch, 1 with a restart", self.summary(log))
        self.assertIn("SYNC RESTARTED while it ran: SYNC started again 38 s after the last line", self.summary(log))
        (self.report / "now.txt").write_text("2026-11-25 17:41:00|3935|now\r\n")  # SYNC still runs
        self.assertIn("no end line: it was still running when the stick read the log", self.summary(log))
        (self.report / "now.txt").write_text("2026-11-26 08:00:00|60|now\r\n")  # the next morning
        self.assertIn("SYNC was off for 14:18 (the car was switched off, it seems)", self.summary(log))
        (self.report / "now.txt").write_text("garbage")
        self.assertIn("no end line: still running when the log was read, or SYNC stopped", self.summary(log))

    def test_a_restart_with_more_seconds_soon_after_is_still_a_restart(self):
        log = start("09:59:00", 0) + sample("10:00:00", 60)
        (self.report / "now.txt").write_text("2026-11-25 10:02:00|80|now\r\n")  # SYNC started 10:00:40
        self.assertIn("SYNC RESTARTED while it ran: SYNC started again 40 s after the last line", self.summary(log))
        out = self.summary(log + start("10:01:05", 65))  # started 10:00:00, five seconds counted
        self.assertIn("SYNC RESTARTED while it ran: SYNC started again 0 s after the last line", out)

    def test_a_clock_that_changed_within_a_run_cannot_tell(self):
        out = self.summary(start("16:00:00", 95) + sample("17:00:00", 3695) + start("15:00:00", 7300))
        self.assertIn("whether SYNC started again in between is unknown, the car's clock changed", out)

    def test_other_endings(self):
        out = self.summary(start("10:00:00", 60) + sample("10:00:00", 60) + end("10:10:00", 660)
                           + start("10:20:00", 1260) + sample("10:20:00", 1260)
                           + start("10:30:00", 1860) + sample("10:30:00", 1860))
        self.assertIn("ended normally", out)
        self.assertIn("the guard stopped without its end line while SYNC kept running", out)
        self.assertIn("no end line: still running when the log was read", out)

    def test_the_old_log_comes_first(self):
        out = self.summary(start("17:41:30", 40) + sample("17:41:30", 40),
                           old=start("16:37:00", 95) + sample("17:40:12", 3887))
        self.assertIn("SYNC RESTARTED while it ran", out)

    def test_shows_the_latest_watches_and_every_restart(self):
        text = start("08:00:00", 60) + sample("08:00:00", 60) + start("08:01:00", 30)  # an early restart
        for hour in range(10, 18):
            text += start(f"{hour}:00:00", 60) + sample(f"{hour}:00:00", 60) + end(f"{hour}:30:00", 1860)
        out = self.summary(text)
        self.assertIn("08:00 to 08:00", out)  # the restart, though older than the last five
        self.assertNotIn(", 2026-11-25 10:00", out)
        self.assertIn(", 2026-11-25 13:00", out)


if __name__ == "__main__":
    unittest.main()
