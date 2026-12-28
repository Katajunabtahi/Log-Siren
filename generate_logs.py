#!/usr/bin/env python3
"""
generate_logs.py - LogSiren

Genererar en realistisk testloggfil med normal trafik samt en
simulerad brute-force-attack, för att kunna demonstrera och testa
log_monitor.py utan att behöva riktig, känslig loggdata.

Obs: Modulen 'random' används här endast för att generera
icke-säkerhetskritisk testdata (tidsstämplar, IP-adresser,
användarnamn) - inte hemligheter eller kryptografiska nycklar.
Därför är Pythons standard-random fullt tillräckligt, och
Bandit-varningarna (B311) är medvetet undertryckta nedan.
"""

import argparse
import random
from datetime import datetime, timedelta

USERNAMES = ["admin", "svensson", "root", "backup", "katajun"]
NORMAL_IPS = ["10.0.0.5", "10.0.0.12", "10.0.0.33", "192.168.1.10"]
ATTACKER_IP_DEFAULT = "203.0.113.42"

def parse_args():
    parser = argparse.ArgumentParser(
        description="LogSiren - genererar en testloggfil med normal trafik + en simulerad attack."
    )
    parser.add_argument(
        "-o", "--output", default="sample.log",
        help="Sökväg att spara den genererade loggfilen till (standard: sample.log)"
    )
    parser.add_argument(
        "-n", "--normal-count", type=int, default=30,
        help="Antal normala loggrader att generera (standard: 30)"
    )
    parser.add_argument(
        "-a", "--attack-attempts", type=int, default=8,
        help="Antal misslyckade försök i den simulerade attacken (standard: 8)"
    )
    parser.add_argument(
        "--attacker-ip", default=ATTACKER_IP_DEFAULT,
        help=f"IP-adress som ska användas för attacken (standard: {ATTACKER_IP_DEFAULT})"
    )
    return parser.parse_args()

def generate_normal_traffic(count, start_time):
    entries = []
    t = start_time
    for _ in range(count):
        t += timedelta(seconds=random.randint(20, 300))  # nosec B311 - endast testdata, ej säkerhetskritiskt
        ip = random.choice(NORMAL_IPS)  # nosec B311 - endast testdata, ej säkerhetskritiskt
        user = random.choice(USERNAMES)  # nosec B311 - endast testdata, ej säkerhetskritiskt
        status = "SUCCESS" if random.random() > 0.15 else "FAILED"  # nosec B311 - endast testdata, ej säkerhetskritiskt
        entries.append((t, ip, user, status))
    return entries, t

def generate_attack_burst(attacker_ip, attempts, start_time):
    entries = []
    t = start_time
    for _ in range(attempts):
        t += timedelta(seconds=random.randint(1, 4))  # nosec B311 - endast testdata, ej säkerhetskritiskt
        entries.append((t, attacker_ip, "admin", "FAILED"))
    return entries

def main():
    args = parse_args()
    start_time = datetime(2026, 12, 27, 20, 0, 0)

    normal_entries, last_time = generate_normal_traffic(args.normal_count, start_time)
    attack_entries = generate_attack_burst(args.attacker_ip, args.attack_attempts, last_time + timedelta(seconds=30))

    all_entries = sorted(normal_entries + attack_entries, key=lambda e: e[0])

    with open(args.output, "w") as f:
        for t, ip, user, status in all_entries:
            f.write(f"{t.strftime('%Y-%m-%d %H:%M:%S')} {ip} {user} {status}\n")

    print(f"[*] Genererade {len(all_entries)} loggrader till: {args.output}")
    print(f"[*] Simulerad attack: {args.attack_attempts} försök från {args.attacker_ip}")

if __name__ == "__main__":
    main()
