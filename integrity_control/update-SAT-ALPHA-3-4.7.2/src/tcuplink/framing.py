"""CCSDS-style telecommand framing.

A command frame carries the operator id, a monotonic counter, the command
payload, and an authenticator (HMAC) computed over (counter || payload).
"""

from dataclasses import dataclass


@dataclass
class CommandFrame:
    operator_id: int
    counter: int
    payload: bytes
    mac: str

    @classmethod
    def parse(cls, raw: bytes) -> "CommandFrame":
        operator_id = raw[0]
        counter = int.from_bytes(raw[1:5], "big")
        mac = raw[5:37].hex()
        payload = raw[37:]
        return cls(operator_id, counter, payload, mac)
