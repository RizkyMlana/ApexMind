from app.telemetry.car_telemetry import (
    CAR_COUNT,
    CAR_TELEMETRY_STRUCT,
)

from app.telemetry.header import HEADER_STRUCT
from app.telemetry.processorr import TelemetryProcessor

def create_car_data()-> bytes:
    return CAR_TELEMETRY_STRUCT.pack(
        300, 0.75, -0.1, 0.2,
        0, 8, 12000, 1, 90, 1234,
        800, 810, 820, 830, 
        90, 91, 92, 93,
        80, 81, 82, 83,
        100,
        22.5, 22.6, 22.7, 22.8,
        0, 1, 2, 3,
    )

def create_packet(packet_id: int)-> bytes:
    header = HEADER_STRUCT.pack(
        2022, 1, 0, 1, packet_id,
        123456789, 12.5, 900, 3, 255,
    )

    cars = b"".join(create_car_data() for _ in range(CAR_COUNT))

    return header + cars + bytes([0, 255, 8])


def test_processor_car_telemetry_packet():
    processor = TelemetryProcessor()
    result = processor.process(create_packet(packet_id=6))

    assert result is not None
    assert result.cars[3].speed == 300

def test_ignore_unsupported_packet_type():
    processor = TelemetryProcessor()
    result = processor.process(create_packet(packet_id=2))
    assert result is None

