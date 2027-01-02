import struct
from dataclasses import dataclass

from app.telemetry.header import(
    HEADER_SIZE,
    PacketHeader,
    parse_packet_header
)

LAP_DATA_STRUCT = struct.Struct("<IIHHfff14BHHB")
TRAILER_STRUCT = struct.Struct("<BB")

CAR_COUNT = 22
PACKET_ID = 2
PACKET_SIZE = 972

@dataclass(frozen=True, slots=True)
class LapData:
    last_lap_time_ms: int
    current_lap_time_ms: int
    sector1_time_ms: int
    sector2_time_ms: int
    lap_distance: float
    total_distance: float
    safety_car_delta: float
    car_position: int
    current_lap_num: int
    pit_status: int
    num_pit_stops: int
    sector: int
    current_lap_invalid: int
    penalties: int
    warnings: int
    num_unserved_drive_through_pens: int
    num_unserved_stop_go_pens: int
    grid_position: int
    driver_status: int
    result_status: int
    pit_lane_timer_active: int
    pit_lane_time_in_lane_ms: int
    pit_stop_timer_ms: int
    pit_stop_should_serve_pen: int

@dataclass(frozen=True, slots=True)
class LapDataPacket:
    header: PacketHeader
    cars: tuple[LapData, ...]
    time_trial_pb_car_index: int
    time_trial_rival_car_index:int


def parse_lap_data(
        data: bytes,
        offset: int = 0,
) -> LapData:
    if offset < 0 or offset +LAP_DATA_STRUCT.size > len(data):
        raise ValueError("Insufficient data for LapData")

    values = LAP_DATA_STRUCT.unpack_from(data, offset)

    return LapData(
        last_lap_time_ms=values[0],
        current_lap_time_ms=values[1],
        sector1_time_ms=values[2],
        sector2_time_ms=values[3],
        lap_distance=values[4],
        total_distance=values[5],
        safety_car_delta=values[6],
        car_position=values[7],
        current_lap_num=values[8],
        pit_status=values[9],
        num_pit_stops=values[10],
        sector=values[11],
        current_lap_invalid=values[12],
        penalties=values[13],
        warnings=values[14],
        num_unserved_drive_through_pens=values[15],
        num_unserved_stop_go_pens=values[16],
        grid_position=values[17],
        driver_status=values[18],
        result_status=values[19],
        pit_lane_timer_active=values[20],
        pit_lane_time_in_lane_ms=values[21],
        pit_stop_timer_ms=values[22],
        pit_stop_should_serve_pen=values[23],
    )

def parse_lap_data_packet(data: bytes) -> LapDataPacket:
    if len(data) != PACKET_SIZE:
        raise ValueError(
            f"Invalid packet size: expected {PACKET_SIZE}, "
            f"got {len(data)}"
        )

    header = parse_packet_header(data)

    if header.packet_id != PACKET_ID:
        raise ValueError(
            f"Expected packet ID {PACKET_ID}, got {header.packet_id}"
        )

    if header.player_car_index >= CAR_COUNT:
        raise ValueError(
            f"Invalid player car index: {header.player_car_index}"
        )

    cars = tuple(
        parse_lap_data(
            data,
            offset=HEADER_SIZE + index * LAP_DATA_STRUCT.size,
        )
        for index in range(CAR_COUNT)
    )

    trailer_offset = HEADER_SIZE + (
        CAR_COUNT * LAP_DATA_STRUCT.size
    )

    trailer = TRAILER_STRUCT.unpack_from(data, trailer_offset)

    return LapDataPacket(
        header=header,
        cars=cars,
        time_trial_pb_car_index=trailer[0],
        time_trial_rival_car_index=trailer[1],
    )