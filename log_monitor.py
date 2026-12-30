#!/usr/bin/env python3
"""
log_monitor.py - LogSiren

Analyserar en loggfil efter upprepade misslyckade inloggningsförsök
inom ett tidsfönster, och slår larm om ett hot upptäcks.

Förväntat loggformat per rad:
    TIMESTAMP IP ANVÄNDARNAMN STATUS
    Exempel: 2026-12-27 22:10:05 192.168.1.50 admin FAILED
"""

import argparse
import json
import platform
import sys
from collections import defaultdict
from datetime import datetime

EXIT_OK_NO_ALERTS = 0
EXIT_OK_ALERTS_FOUND = 1
EXIT_INVALID_ARGS = 2  # argparse's egen standard vid felaktiga flaggor
EXIT_FILE_NOT_FOUND = 3
EXIT_PERMISSION_DENIED = 4
EXIT_UNSUPPORTED_ENVIRONMENT = 5
EXIT_IO_ERROR = 6

VERSION = "1.0.0"


MIN_PYTHON = (3, 8)


def check_environment():
    """
    Verifierar att scriptet körs i en miljö som stöds, dvs. med en
    tillräckligt ny Python-version. Avslutar kontrollerat med ett tydligt
    felmeddelande istället för att riskera en okontrollerad krasch med
    ett kryptiskt syntaxfel på en för gammal Python-version.
    """
    if platform.system() != "Linux":
        print("[!] LogSiren stöder för närvarande endast Linux (t.ex. Kali Linux).")
        sys.exit(EXIT_UNSUPPORTED_ENVIRONMENT)

    if sys.version_info < MIN_PYTHON:
        current = f"{sys.version_info.major}.{sys.version_info.minor}"
        required = f"{MIN_PYTHON[0]}.{MIN_PYTHON[1]}"
        print(f"[!] LogSiren kräver Python {required} eller senare (du kör {current}).")
        sys.exit(EXIT_UNSUPPORTED_ENVIRONMENT)


def parse_args():
    parser = argparse.ArgumentParser(
        description="LogSiren - upptäcker misstänkta inloggningsmönster i loggfiler."
    )
    parser.add_argument(
        "--version", action="version", version=f"log_monitor.py {VERSION}",
        help="Visa scriptets version och avsluta"
    )
    parser.add_argument(
        "-f", "--file", required=True,
        help="Sökväg till loggfilen som ska analyseras"
    )
    parser.add_argument(
        "-t", "--threshold", type=int, default=5,
        help="Antal misslyckade försök som krävs för ett larm (standard: 5)"
    )
    parser.add_argument(
        "-w", "--window", type=int, default=60,
        help="Tidsfönster i sekunder att leta efter mönster inom (standard: 60)"
    )
    parser.add_argument(
        "-o", "--output",
        help="Valfri sökväg att spara larmrapporten till"
    )
    parser.add_argument(
        "--format", choices=["text", "json"], default="text",
        help="Utdataformat: text (standard) eller json"
    )
    return parser.parse_args()


def validate_args(args):
    """
    Kontrollerar att threshold och window är minst 1. Skriver annars ett
    felmeddelande och avslutar med EXIT_INVALID_ARGS.
    """
    if args.threshold < 1:
        print("[!] --threshold måste vara minst 1")
        sys.exit(EXIT_INVALID_ARGS)
    if args.window < 1:
        print("[!] --window måste vara minst 1")
        sys.exit(EXIT_INVALID_ARGS)


def parse_log_line(line):
    """
    Tolkar en loggrad i formatet: TIMESTAMP IP ANVÄNDARNAMN STATUS
    Returnerar (datetime, ip, username, status), eller None om raden
    inte går att tolka (t.ex. felaktigt format).
    """
    parts = line.strip().split()
    if len(parts) != 5:
        return None
    try:
        timestamp = datetime.strptime(f"{parts[0]} {parts[1]}", "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return None
    ip, username, status = parts[2], parts[3], parts[4]
    return timestamp, ip, username, status


def read_log_lines(filepath):
    valid_entries = []
    skipped = 0
    with open(filepath, "r") as f:
        for line in f:
            if not line.strip():
                continue
            entry = parse_log_line(line)
            if entry is None:
                skipped += 1
                continue
            valid_entries.append(entry)
    return valid_entries, skipped


def detect_brute_force(entries, threshold, window):
    """
    Går igenom alla FAILED-poster i kronologisk ordning per IP-adress.
    Om `threshold` eller fler misslyckade försök sker inom `window`
    sekunder från samma IP, skapas ett larm. Räknaren nollställs efter
    varje larm för att undvika att samma pågående attack larmar om
    och om igen.
    """
    alerts = []
    failed_attempts = defaultdict(list)  # ip -> [(timestamp, username), ...]

    for timestamp, ip, username, status in sorted(entries, key=lambda e: e[0]):
        if status != "FAILED":
            continue

        failed_attempts[ip].append((timestamp, username))
        failed_attempts[ip] = [
            (t, u) for (t, u) in failed_attempts[ip]
            if (timestamp - t).total_seconds() <= window
        ]

        if len(failed_attempts[ip]) >= threshold:
            alerts.append({
                "ip": ip,
                "count": len(failed_attempts[ip]),
                "first_attempt": failed_attempts[ip][0][0],
                "last_attempt": timestamp,
                "usernames": sorted(set(u for _, u in failed_attempts[ip])),
            })
            failed_attempts[ip] = []

    return alerts


def format_alert(alert):
    return (
        f"[!!!] LARM: {alert['count']} misslyckade inloggningsförsök från {alert['ip']} "
        f"mellan {alert['first_attempt']} och {alert['last_attempt']} "
        f"(användarnamn: {', '.join(alert['usernames'])})"
    )


def alert_to_json(alert):
    """Gör ett larm om till ett JSON-serialiserbart dict (datetime -> sträng)."""
    return {
        "ip": alert["ip"],
        "count": alert["count"],
        "first_attempt": alert["first_attempt"].strftime("%Y-%m-%d %H:%M:%S"),
        "last_attempt": alert["last_attempt"].strftime("%Y-%m-%d %H:%M:%S"),
        "usernames": alert["usernames"],
    }


def write_report(filepath, content):
    """Sparar rapporten och hanterar fil- och behörighetsfel."""
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
    except PermissionError:
        print(f"[!] Saknar behörighet att skriva rapporten: {filepath}", file=sys.stderr)
        sys.exit(EXIT_PERMISSION_DENIED)
    except (IsADirectoryError, OSError) as error:
        print(f"[!] Kunde inte spara rapporten {filepath}: {error}", file=sys.stderr)
        sys.exit(EXIT_IO_ERROR)


def write_report(filepath, content):
    """Sparar rapporten och hanterar skrivfel."""
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
    except PermissionError:
        print(
            f"[!] Saknar behörighet att skriva rapporten: {filepath}",
            file=sys.stderr
        )
        sys.exit(EXIT_PERMISSION_DENIED)
    except OSError as error:
        print(
            f"[!] Kunde inte spara rapporten {filepath}: {error}",
            file=sys.stderr
        )
        sys.exit(EXIT_IO_ERROR)


def main():
    check_environment()
    args = parse_args()
    validate_args(args)

    try:
        entries, skipped = read_log_lines(args.file)
    except FileNotFoundError:
        print(f"[!] Hittar inte filen: {args.file}")
        sys.exit(EXIT_FILE_NOT_FOUND)
    except PermissionError:
        print(f"[!] Saknar behörighet att läsa filen: {args.file}")
        sys.exit(EXIT_PERMISSION_DENIED)

    if args.format == "text":
        print(f"[*] Analyserade {len(entries)} giltiga rader ({skipped} rader hoppades över).")

    alerts = detect_brute_force(entries, args.threshold, args.window)

    if args.format == "json":
        # Inget annat skrivs till stdout i json-läge, så utdatan går att
        # mata vidare till andra verktyg (t.ex. med en pipe).
        payload = json.dumps([alert_to_json(a) for a in alerts], indent=2, ensure_ascii=False)
        print(payload)
        if args.output:
            write_report(args.output, payload + "\n")
        sys.exit(EXIT_OK_ALERTS_FOUND if alerts else EXIT_OK_NO_ALERTS)

    if not alerts:
        print("[OK] Inga misstänkta mönster upptäcktes.")
        sys.exit(EXIT_OK_NO_ALERTS)

    report_lines = [format_alert(a) for a in alerts]
    for line in report_lines:
        print(line)

    if args.output:
        write_report(args.output, "\n".join(report_lines) + "\n")
        print(f"[*] Larmrapport sparad till: {args.output}")

    sys.exit(EXIT_OK_ALERTS_FOUND)


if __name__ == "__main__":
    main()
