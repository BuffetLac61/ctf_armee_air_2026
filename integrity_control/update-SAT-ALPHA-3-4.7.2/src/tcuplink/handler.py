"""Command handler: authenticate, audit, forward.

Called once per uplinked frame. A command that fails authentication is
dropped and the rejection is recorded; an accepted command is logged and
handed to the radio for uplink.
"""

from .auth import AuthError, verify_command
from .framing import CommandFrame


def handle(raw: bytes, keyring, audit, radio) -> None:
    frame = CommandFrame.parse(raw)
    try:
        verify_command(frame, keyring)
    except AuthError as exc:
        audit.rejected(frame.operator_id, str(exc))
        return
    audit.accepted(frame.operator_id, frame.counter)
    radio.uplink(frame.payload)
