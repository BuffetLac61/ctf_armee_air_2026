#!/usr/bin/env python3
"""
decode_frame.py — Décode une trame MAVLink brute (hex) copiée depuis Wireshark.

Dans Wireshark, clic droit sur le champ Data > Copier > ...en tant que flux
d'octets hexadécimaux, puis colle la chaîne en argument. L'outil affiche
l'en-tête octet par octet (le travail qu'on faisait à la main) PUIS le
payload décodé en champs nommés par pymavlink.

Exemples (trames réelles de la capture) :
    python3 decode_frame.py fd1c00005101011e00002c210300673785bdf02d953c8a9d9e3f05c687bca29cf73bed6f7cbc0c01
    python3 decode_frame.py fd200000b02a014c00000000803f000070410000000000000000000000000000000000000000b0000101f814
"""
import sys

from pymavlink import mavutil


def decode(hexstr):
    data = bytes.fromhex(hexstr.replace(" ", "").replace(":", ""))
    if not data or data[0] not in (0xFD, 0xFE):
        sys.exit("[!] La trame doit commencer par fd (MAVLink 2) ou fe (MAVLink 1).")

    mav2 = data[0] == 0xFD

    # --- En-tête, à la main, pour rester lisible ---
    print(f"Longueur totale : {len(data)} octets")
    print(f"magic           : {data[0]:02x} ({'MAVLink 2' if mav2 else 'MAVLink 1'})")
    print(f"len (payload)   : {data[1]}")
    if mav2:
        print(f"incompat_flags  : {data[2]:02x} ({'SIGNÉE' if data[2] & 1 else 'non signée'})")
        print(f"compat_flags    : {data[3]:02x}")
        seq, sysid, compid = data[4], data[5], data[6]
        msgid = int.from_bytes(data[7:10], "little")
        hdr = 10
    else:
        seq, sysid, compid = data[2], data[3], data[4]
        msgid = data[5]
        hdr = 6
    print(f"seq             : {seq}")
    print(f"sysid / compid  : {sysid} / {compid}")
    print(f"msgid           : {msgid}")

    # --- Payload décodé par pymavlink (connaît le format de chaque message) ---
    parser = mavutil.mavlink.MAVLink(None)
    parser.robust_parsing = True
    msg = None
    for b in data:
        m = parser.parse_char(bytes([b]))
        if m is not None and m.get_type() != "BAD_DATA":
            msg = m
    print("-" * 60)
    if msg is None:
        print("[!] pymavlink n'a pas pu décoder le payload (CRC invalide ?).")
        print("    Un CRC faux est lui-même un indice : trame forgée à la main.")
        return
    print(f"Message         : {msg.get_type()}")
    for k, v in msg.to_dict().items():
        if k == "mavpackettype":
            continue
        print(f"  {k:16s}: {v}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    decode(sys.argv[1])
