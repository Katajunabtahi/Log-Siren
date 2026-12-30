#!/usr/bin/env python3
"""
test_log_monitor.py - LogSiren

Enhetstester för log_monitor.py: testar parse_log_line(),
detect_brute_force(), read_log_lines() samt CLI:ns hantering av filfel,
med Pythons inbyggda unittest-modul.

Körs med: python3 -m unittest test_log_monitor.py
"""

import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from io import StringIO
from pathlib import Path
from unittest import mock

from log_monitor import (
    EXIT_IO_ERROR,
    detect_brute_force,
    main,
    parse_log_line,
    read_log_lines,
)


class TestParseLogLine(unittest.TestCase):
    def test_valid_line(self):
        line = "2026-12-27 22:10:05 192.168.1.50 admin FAILED"
        result = parse_log_line(line)
        self.assertIsNotNone(result)
        timestamp, ip, username, status = result
        self.assertEqual(timestamp, datetime(2026, 12, 27, 22, 10, 5))
        self.assertEqual(ip, "192.168.1.50")
        self.assertEqual(username, "admin")
        self.assertEqual(status, "FAILED")

    def test_invalid_line_wrong_number_of_fields(self):
        line = "det här är inte en giltig loggrad"
        self.assertIsNone(parse_log_line(line))

    def test_empty_line(self):
        self.assertIsNone(parse_log_line(""))


class TestDetectBruteForce(unittest.TestCase):
    def test_alert_when_threshold_reached_within_window(self):
        base = datetime(2026, 12, 27, 22, 0, 0)
        entries = [
            (base.replace(second=s), "203.0.113.42", "admin", "FAILED")
            for s in range(0, 10, 2)  # 5 försök på 8 sekunder
        ]
        alerts = detect_brute_force(entries, threshold=5, window=60)
        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["ip"], "203.0.113.42")
        self.assertEqual(alerts[0]["count"], 5)

    def test_no_alert_below_threshold(self):
        base = datetime(2026, 12, 27, 22, 0, 0)
        entries = [
            (base.replace(second=s), "10.0.0.5", "svensson", "FAILED")
            for s in range(0, 6, 2)  # bara 3 försök
        ]
        alerts = detect_brute_force(entries, threshold=5, window=60)
        self.assertEqual(alerts, [])


class TestReadLogLines(unittest.TestCase):
    def test_non_utf8_bytes_do_not_stop_analysis(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logfile = Path(tmpdir) / "latin1.log"
            logfile.write_bytes(
                b"2026-12-27 22:10:05 192.168.1.50 adm\xf6n FAILED\n"
            )
            entries, skipped = read_log_lines(str(logfile))
        self.assertEqual(skipped, 0)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0][1], "192.168.1.50")

    def test_directory_raises_is_a_directory_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with self.assertRaises(IsADirectoryError):
                read_log_lines(tmpdir)


@unittest.skipUnless(sys.platform.startswith("linux"), "LogSiren kräver Linux")
class TestCliFileErrors(unittest.TestCase):
    def run_main(self, *args):
        stdout, stderr = StringIO(), StringIO()
        with mock.patch.object(sys, "argv", ["log_monitor.py", *args]):
            with redirect_stdout(stdout), redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as context:
                    main()
        return context.exception.code, stdout.getvalue(), stderr.getvalue()

    def test_directory_as_log_file_exits_with_io_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            code, stdout, _ = self.run_main("-f", tmpdir)
        self.assertEqual(code, EXIT_IO_ERROR)
        self.assertIn("mapp", stdout)

    def test_missing_output_directory_exits_with_io_error(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            logfile = Path(tmpdir) / "sample.log"
            logfile.write_text(
                "2026-12-27 22:10:05 192.168.1.50 admin FAILED\n",
                encoding="utf-8",
            )
            missing = Path(tmpdir) / "finns-inte" / "rapport.txt"
            code, _, stderr = self.run_main(
                "-f", str(logfile), "-o", str(missing), "--format", "json"
            )
        self.assertEqual(code, EXIT_IO_ERROR)
        self.assertIn("Kunde inte spara rapporten", stderr)


if __name__ == "__main__":
    unittest.main()
