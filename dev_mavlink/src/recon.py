#!/usr/bin/env python3
"""
recon.py — Écoute passive d'un flux MAVLink et inventaire des systèmes.

Se connecte en lecture seule et collecte les HEARTBEAT pendant quelques
secondes, puis liste chaque couple (system, component) vu, avec son type
d'appareil et son autopilote. C'est l'outil qui aurait permis de repérer
l'intrus en direct : un sysid inattendu (42) à côté du drone légitime (1).

Usage :
    python3 recon.py --host 127.0.0.1               # SITL local
    python3 recon.py --host <sandbox> --seconds 10
"""
import argparse
import time

from pymavlink import mavutil


def enum_name(enum, value):
    e = mavutil.mavlink.enums.get(enum, {}).get(value)
    return e.name if e else f"{value}"


def main():
    p = argparse.ArgumentParser(description="Inventaire passif des systèmes MAVLink")
    p.add_argument("--host", required=True)
    p.add_argument("--port", type=int, default=5760)
    p.add_argument("--seconds", type=float, default=8.0, help="durée d'écoute")
    args = p.parse_args()

    conn = mavutil.mavlink_connection(f"tcp:{args.host}:{args.port}")
    print(f"[*] Écoute {args.seconds:.0f}s sur tcp:{args.host}:{args.port}...")

    seen = {}  # (sys, comp) -> (type, autopilot, nb)
    deadline = time.time() + args.seconds
    while time.time() < deadline:
        msg = conn.recv_match(type="HEARTBEAT", blocking=True, timeout=1)
        if not msg:
            continue
        key = (msg.get_srcSystem(), msg.get_srcComponent())
        typ = enum_name("MAV_TYPE", msg.type)
        ap = enum_name("MAV_AUTOPILOT", msg.autopilot)
        if key in seen:
            seen[key][2] += 1
        else:
            seen[key] = [typ, ap, 1]

    print("-" * 70)
    print(f"{'sysid':>5} {'compid':>6}  {'type':<22} {'autopilote':<20} {'HB':>4}")
    for (s, c), (typ, ap, n) in sorted(seen.items()):
        print(f"{s:>5} {c:>6}  {typ:<22} {ap:<20} {n:>4}")
    print("-" * 70)
    print("Indice : une station sol légitime se présente souvent en sysid 255 /")
    print("type GCS. Un sysid isolé avec un type incohérent est suspect.")


if __name__ == "__main__":
    main()
