
"""Decoder for ECO-WORTHY Cubix battery telemetry."""

import logging

_LOGGER = logging.getLogger(__name__)


def _u16(data: bytes, offset: int) -> int:
    return int.from_bytes(
        data[offset:offset + 2],
        byteorder="big",
        signed=False,
    )


def _i16(data: bytes, offset: int) -> int:
    return int.from_bytes(
        data[offset:offset + 2],
        byteorder="big",
        signed=True,
    )


def _temperature(data: bytes, offset: int) -> float:
    """Decode ECO-WORTHY temperature value."""

    return round((_u16(data, offset) - 500) / 10.0, 1)


def decode_payload(payload: bytes) -> dict:
    """Decode an ECO-WORTHY battery frame."""

    if not isinstance(payload, bytes):
        return {}

    # Hexadecimal ASCII payloads are also accepted.
    if payload.startswith(b"7979"):
        try:
            payload = bytes.fromhex(payload.decode("ascii"))
        except (ValueError, UnicodeDecodeError):
            return {}

    if len(payload) < 8:
        return {}

    # Observed frame markers.
    if payload[:2] != b"\x79\x79":
        return {}

    if payload[-2:] != b"\x0d\x0a":
        return {}

    packet_type = payload[6:8]
    result = {}

    # General telemetry: packet types 0150 and 0151.
    if packet_type in (b"\x01\x50", b"\x01\x51"):

        if len(payload) < 22:
            return {}

        voltage = _u16(payload, 14) / 100.0
        current = _i16(payload, 16) / 10.0
        soc = _u16(payload, 18)
        soh = _u16(payload, 20)

        result.update({
            "voltage": voltage,
            "current": current,
            "power": round(voltage * current, 2),
            "soc": soc,
            "soh": soh,
        })

    # BMS cell voltage and temperature packet: type 0178.
    elif packet_type == b"\x01\x78":

        if len(payload) < 114:
            return {}

        # Temperature information.
        # Values are unsigned 16-bit big-endian.
        # Conversion: (raw value - 500) / 10.

        result.update({
            "mos_temperature": _temperature(payload, 30),
            "ambient_temperature": _temperature(payload, 32),
            "temp_max_sensor": _u16(payload, 62),
            "temp_max": _temperature(payload, 64),
            "temp_min_sensor": _u16(payload, 66),
            "temp_min": _temperature(payload, 68),
        })

        cells = []

        # 16 cells, big-endian millivolts.
        for offset in range(82, 114, 2):
            cell_voltage = _u16(payload, offset) / 1000.0
            cells.append(round(cell_voltage, 3))

        if len(cells) == 16:
            result.update({
                "cells": cells,
                "cell_min": min(cells),
                "cell_max": max(cells),
                "cell_delta": round(
                    max(cells) - min(cells),
                    3,
                ),
            })

    return result
