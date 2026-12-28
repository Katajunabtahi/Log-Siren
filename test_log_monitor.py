#!/usr/bin/env python3
"""
test_log_monitor.py - LogSiren

Enhetstester för log_monitor.py: testar parse_log_line() och
detect_brute_force() med Pythons inbyggda unittest-modul.

Körs med: python3 -m unittest test_log_monitor.py
"""

import unittest
from datetime import datetime

from log_monitor import parse_log_line, detect_brute_force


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


if __name__ == "__main__":
    unittest.main()
