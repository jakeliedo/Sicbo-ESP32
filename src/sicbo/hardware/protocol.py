"""RS232 command constants for PC ↔ ESP32-C3 protocol."""
from __future__ import annotations

# PC → ESP32
CMD_SHAKE = b"SHAKE\n"
CMD_STATUS = b"STATUS\n"
CMD_PING = b"PING\n"


def cmd_led(pattern: str) -> bytes:
    return f"LED:{pattern}\n".encode()


# ESP32 → PC
RESP_ACK = b"ACK"
RESP_BUSY = b"BUSY"
RESP_DONE = b"DONE"
RESP_LID_OPEN = b"LID_OPEN"
RESP_PONG = b"PONG"
RESP_FAULT_PREFIX = b"FAULT:"
