"""Operator registry for the ground-segment uplink service.

Each operator holds an uplink key identifier and the last command counter
accepted from them, used to reject replays. The uplink keys themselves are
provisioned into the HSM out of band and never ship in the package.
"""

from dataclasses import dataclass


@dataclass
class Operator:
    operator_id: int
    name: str
    key_id: str
    last_counter: int = 0


# Operator identifiers authorised to uplink to SAT-ALPHA-3.
REGISTRY = {
    0x11: Operator(0x11, "flight-director", "key-fd-01"),
    0x12: Operator(0x12, "payload-planner", "key-pp-02"),
    0x21: Operator(0x21, "adcs-engineer", "key-adcs-07"),
}
