import pytest
from app.telemetry.car_telemetry import CAR_COUNT, CAR_TELEMETRY_STRUCT, PACKET_SIZE, parse_car_telemetry, parse_car_telemetry_packet

from app.telemetry.header import HEADER_STRUCT, HEADER_SIZE

def create_car_data(speed: int = 300) -> bytes:
    return CAR_TELEMETRY_STRUCT.pack(
        speed,
        0.75,
        -0.1,
        0.2,
        0,
        8,
        12000,
        1,
        90,
        1234,
        800, 810, 820, 830,
        90, 91, 92, 93,
        80, 81, 82, 83,
        100,
        22.5, 22.6, 22.7, 22.8,
        0, 1, 2, 3,
    )

def create_test_packet(packet_id: int = 6) -> bytes:
    header = HEADER_STRUCT.pack(
        2022,1,0,1, packet_id,
        123456789,
        12.5,
        900,
        3,
        255
    )
    cars = b"".join(
        create_car_data(speed=100 + index)
        for index in range(CAR_COUNT)
    )
    trailer = bytes([0, 255, 8])
    return header + cars + trailer


def test_car_telemetry_struct_size():
    assert CAR_TELEMETRY_STRUCT.size == 60

def test_packet_size():
    assert HEADER_SIZE + (
        CAR_COUNT * CAR_TELEMETRY_STRUCT.size
    ) + 3 == PACKET_SIZE == 1347

def test_parse_single_car_telemetry():
    raw_data = create_car_data()
    telemetry = parse_car_telemetry(raw_data)

    assert telemetry.speed == 300
    assert telemetry.throttle == pytest.approx(0.75)
    assert telemetry.steer == pytest.approx(-0.1)
    assert telemetry.brake == pytest.approx(0.2)
    assert telemetry.gear == 8
    assert telemetry.engine_rpm == 12000
    assert telemetry.drs == 1
    assert telemetry.rev_lights_bit_value == 1234
    assert telemetry.brakes_temperature == (800, 810, 820, 830)
    assert telemetry.tyres_surface_temperature == (90, 91, 92, 93)

def test_parse_car_telemetry_with_offset():
    first_car = create_car_data(speed=100)
    second_car = create_car_data(speed=200)

    raw_data = first_car + second_car
    telemetry = parse_car_telemetry(
        raw_data,
        offset=CAR_TELEMETRY_STRUCT.size,
    )

    assert telemetry.speed == 200

def test_parse_complete_packet():
    raw_packet = create_test_packet()
    packet = parse_car_telemetry_packet(raw_packet)

    assert len(packet.cars) == 22
    assert packet.header.packet_id == 6
    assert packet.mfd_panel_index == 0
    assert packet.mfd_panel_index_secondary_player == 255
    assert packet.suggested_gear == 8

def test_player_car_index():
    raw_packet = create_test_packet()
    packet = parse_car_telemetry_packet(raw_packet)
    player_index = packet.header.player_car_index
    player_telemetry = packet.cars[player_index]

    assert player_index == 3
    assert player_telemetry.speed == 103

def test_reject_invalid_packet_size():
    raw_packet = create_test_packet()

    with pytest.raises(ValueError, match="Invalid packet size"):
        parse_car_telemetry_packet(raw_packet[:-1])

def test_reject_wrong_packet_id():
    raw_packet = create_test_packet(packet_id=2)

    with pytest.raises(ValueError, match="Expected packet ID"):
        parse_car_telemetry_packet(raw_packet)
