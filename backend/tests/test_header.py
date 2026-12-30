import pytest
from app.telemetry.header import HEADER_SIZE, HEADER_STRUCT, PacketHeader, parse_packet_header

def create_test_packet(packet_format: int = 2022, packet_id = 6,) -> bytes:
    return HEADER_STRUCT.pack(
        packet_format,
        1,
        0,
        1,
        packet_id,
        123456789,
        12.5,
        900,
        3,
        255
    )
def test_header_size():
    assert HEADER_SIZE == 24

def test_parse_valid_header():
    raw_packet = create_test_packet()
    header = parse_packet_header(raw_packet)

    assert isinstance(header, PacketHeader)
    assert header.packet_format == 2022
    assert header.packet_id == 6
    assert header.session_uid == 123456789
    assert header.session_time == 12.5
    assert header.frame_identifier == 900
    assert header.player_car_index == 3

def test_parse_header_with_payload():
    raw_header = create_test_packet()
    payload = b"\x00" * 100
    header = parse_packet_header(raw_header + payload)
    assert header.packet_id == 6

def test_reject_small_packet():
    raw_packet = b"\x00" * 10
    with pytest.raises(ValueError, match="Packet too small"):
        parse_packet_header(raw_packet)

def test_reject_unsupported_packet_format():
    raw_packet = create_test_packet(packet_format=2023)

    with pytest.raises(ValueError, match="Unsupported packet format"):
        parse_packet_header(raw_packet)


def test_reject_invalid_packet_id():
    raw_packet = create_test_packet(packet_id=12)

    with pytest.raises(ValueError, match="Unsupported packet ID"):
        parse_packet_header(raw_packet)