import pytest

from app.telemetry.header import HEADER_STRUCT
from app.telemetry.lap_data import (
    CAR_COUNT,
    LAP_DATA_STRUCT,
    PACKET_SIZE,
    parse_lap_data,
    parse_lap_data_packet,
)


def create_lap_data(
    car_position: int = 1,
    current_lap: int = 5,
) -> bytes:
    return LAP_DATA_STRUCT.pack(
        90000,       # last_lap_time_ms
        45000,       # current_lap_time_ms
        30000,       # sector1_time_ms
        25000,       # sector2_time_ms
        1200.5,      # lap_distance
        8500.5,      # total_distance
        0.0,         # safety_car_delta
        car_position,
        current_lap,
        0,           # pit_status
        1,           # num_pit_stops
        1,           # sector
        0,           # current_lap_invalid
        0,           # penalties
        2,           # warnings
        0,           # unserved drive through
        0,           # unserved stop go
        3,           # grid_position
        4,           # driver_status
        2,           # result_status
        0,           # pit_lane_timer_active
        0,           # pit_lane_time_in_lane_ms
        0,           # pit_stop_timer_ms
        0,           # pit_stop_should_serve_pen
    )


def create_test_packet(
    player_car_index: int = 3,
    packet_id: int = 2,
) -> bytes:
    header = HEADER_STRUCT.pack(
        2022, 1, 0, 1, packet_id,
        123456789,
        12.5,
        900,
        player_car_index,
        255,
    )

    cars = b"".join(
        create_lap_data(
            car_position=index + 1,
            current_lap=5,
        )
        for index in range(CAR_COUNT)
    )

    trailer = bytes([255, 255])

    return header + cars + trailer


def test_lap_data_struct_size():
    assert LAP_DATA_STRUCT.size == 43


def test_packet_size():
    assert PACKET_SIZE == 972


def test_parse_single_lap_data():
    telemetry = parse_lap_data(create_lap_data())

    assert telemetry.last_lap_time_ms == 90000
    assert telemetry.current_lap_time_ms == 45000
    assert telemetry.sector1_time_ms == 30000
    assert telemetry.sector2_time_ms == 25000
    assert telemetry.lap_distance == pytest.approx(1200.5)
    assert telemetry.total_distance == pytest.approx(8500.5)
    assert telemetry.car_position == 1
    assert telemetry.current_lap_num == 5
    assert telemetry.pit_status == 0
    assert telemetry.num_pit_stops == 1


def test_parse_lap_data_with_offset():
    first_car = create_lap_data(car_position=1)
    second_car = create_lap_data(car_position=2)

    raw_data = first_car + second_car

    result = parse_lap_data(
        raw_data,
        offset=LAP_DATA_STRUCT.size,
    )

    assert result.car_position == 2


def test_parse_complete_packet():
    packet = parse_lap_data_packet(create_test_packet())

    assert len(packet.cars) == 22
    assert packet.header.packet_id == 2
    assert packet.time_trial_pb_car_index == 255
    assert packet.time_trial_rival_car_index == 255


def test_player_car_index():
    packet = parse_lap_data_packet(create_test_packet())

    player_index = packet.header.player_car_index
    player = packet.cars[player_index]

    assert player_index == 3
    assert player.car_position == 4


def test_reject_invalid_packet_size():
    raw_packet = create_test_packet()

    with pytest.raises(ValueError, match="Invalid packet size"):
        parse_lap_data_packet(raw_packet[:-1])


def test_reject_wrong_packet_id():
    raw_packet = create_test_packet(packet_id=6)

    with pytest.raises(ValueError, match="Expected packet ID"):
        parse_lap_data_packet(raw_packet)


def test_reject_invalid_player_index():
    raw_packet = create_test_packet(player_car_index=22)

    with pytest.raises(ValueError, match="Invalid player car index"):
        parse_lap_data_packet(raw_packet)