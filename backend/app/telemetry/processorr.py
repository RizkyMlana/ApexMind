from app.telemetry.car_telemetry import (
    CarTelemetryPacket,
    parse_car_telemetry_packet
)

from app.telemetry.header import parse_packet_header

class TelemetryProcessor:
    def process(self, data:bytes) -> CarTelemetryPacket | None:
        header = parse_packet_header(data)
        if header.packet_id == 6:
            return parse_car_telemetry_packet(data)
        return None

