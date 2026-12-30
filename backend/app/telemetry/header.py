import struct
from dataclasses import dataclass

HEADER_STRUCT = struct.Struct("<HBBBBQfIBB")
HEADER_SIZE = HEADER_STRUCT.size
SUPPORTED_PACKET_FORMAT = 2022

VALID_PACKET_IDS = frozenset(range(12))


@dataclass(frozen=True, slots=True)
class PacketHeader:
    packet_format: int
    game_major_version: int
    game_minor_version: int
    packet_version: int
    packet_id: int
    session_uid: int
    session_time: float
    frame_identifier: int
    player_car_index: int
    secondary_player_car_index: int

def parse_packet_header(data: bytes) -> PacketHeader:
    if len(data) < HEADER_SIZE:
        raise ValueError(
            f"Packet too small: expected at least {HEADER_SIZE} bytes, "
            f"got {len(data)}"
        )
    values = HEADER_STRUCT.unpack_from(data)
    header = PacketHeader(*values)

    if header.packet_format != SUPPORTED_PACKET_FORMAT:
        raise ValueError(
            f"Unsupported packet format: {header.packet_format}"
        )
    if header.packet_id not in VALID_PACKET_IDS:
        raise ValueError(
            f"Unsupported packet ID: {header.packet_id}"
        )
    return header