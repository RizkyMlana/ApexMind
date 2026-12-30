from app.telemetry.header import HEADER_FORMAT, parse_packet_header
import struct


raw_header = HEADER_FORMAT.pack(
    2022,
    1,
    0,
    1,
    6,
    123456789,
    12.5,
    900,
    0,
    255
)

header = parse_packet_header(raw_header)

print(header)
print(f"Header size: {HEADER_FORMAT.size} bytes")
print(f"Packet ID: {header.packet_id}")
print(f"Session time: {header.session_time}")
print(f"Frame: {header.frame_identifier}")

