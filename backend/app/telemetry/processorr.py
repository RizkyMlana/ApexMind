from app.telemetry.car_telemetry import (
    CarTelemetryPacket,
    parse_car_telemetry_packet
)

from app.telemetry.header import parse_packet_header

from app.telemetry.lap_data import (
    LapDataPacket,
    parse_lap_data_packet
)

class TelemetryProcessor:
    def process(self, data:bytes) -> CarTelemetryPacket | LapDataPacket | None:
        header = parse_packet_header(data)
        if header.packet_id == 6:
            return parse_car_telemetry_packet(data)

        if header.packet_id == 2:
            return parse_lap_data_packet(data)
        return None

