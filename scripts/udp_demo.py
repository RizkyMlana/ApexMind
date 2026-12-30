import socket

HOST = "127.0.0.1"
PORT = 20777

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
    server.bind((HOST, PORT))

    print(f"UDP server listening on {HOST}:{PORT}")

    while True:
        data, address = server.recvfrom(4096)
        print(f"Received from {address}")
        print(f"Raw data: {data}")
        print(f"Packet size: {len(data)} bytes")

