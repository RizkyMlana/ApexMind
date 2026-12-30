import struct
from dataclasses import dataclass
from app.telemetry.header import HEADER_SIZE, PacketHeader, parse_packet_header

CAR_TELEMETRY_STRUCT = struct.Struct("<HfffBbHBBH4H4B4BH4f4B")

CAR_COUNT = 22
PACKET_ID = 6

PACKET_SIZE = 1347
TRAILER_STRUCT = struct.Struct("<BBb")


@dataclass(frozen=True, slots= True)
class CarTelemetry:
    speed: int
    throttle: float
    steer: float
    brake: float
    clutch: int
    gear: int
    engine_rpm: int
    drs: int
    rev_lights_percent: int
    rev_lights_bit_value: int
    brakes_temperature: tuple[int, ...]
    tyres_surface_temperature: tuple[int, ...]
    tyres_inner_temperature: tuple[int, ...]
    engine_temperature: int
    tyres_pressure: tuple[float, ...]
    surface_type: tuple[int, ...]

@dataclass(frozen=True, slots=True)
class CarTelemetryPacket:
    header: "PacketHeader"
    cars: tuple[CarTelemetry, ...]
    mfd_panel_index: int
    mfd_panel_index_secondary_player: int
    suggested_gear = int

def parse_car_telemetry(data: bytes, offset: int = 0) -> CarTelemetry:
    values = CAR_TELEMETRY_STRUCT.unpack_from(data, offset)

    return CarTelemetry(
        speed=values[0],
        throttle=values[1],
        steer=values[2],
        brake=values[3],
        clutch=values[4],
        gear=values[5],
        engine_rpm=values[6],
        drs=values[7],
        rev_lights_percent=values[8],
        rev_lights_bit_value=values[9],
        brakes_temperature=tuple(values[10:14]),
        tyres_surface_temperature=tuple(values[14:18]),
        tyres_inner_temperature=tuple(values[18:22]),
        engine_temperature=values[22],
        tyres_pressure=tuple(values[23:27]),
        surface_type=tuple(values[27:31]),
    )

def parse_car_telemetry_packet(data: bytes) -> CarTelemetryPacket:
    if len(data) != PACKET_SIZE:
        raise ValueError(
            f"Invalid packet size: expected {PACKET_SIZE}, got {len(data)}"
        )
    header = parse_packet_header(data)
    if header.packet_id != PACKET_ID:
        raise ValueError(
            f"Expected packet ID {PACKET_ID}, got {header.packet_id}"
        )

    cars = tuple(
        parse_car_telemetry(
            data, 
            HEADER_SIZE + (index * CAR_TELEMETRY_STRUCT.size),
        )
        for index in range(CAR_COUNT)
    )
    trailer_offset = HEADER_SIZE + (
        CAR_COUNT * CAR_TELEMETRY_STRUCT.size
    )

    trailer = TRAILER_STRUCT.unpack_from(data, trailer_offset)

    return CarTelemetryPacket(
        header=header,
        cars=cars,
        mfd_panel_index=trailer[0],
        mfd_panel_index_secondary_player=trailer[1],
        suggested_gear = trailer[2]
    )
""
