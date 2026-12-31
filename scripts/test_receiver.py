from app.telemetry.receiver import UDPReceiver

receiver = UDPReceiver()

try:
    receiver.start()
    while True:
        data, address = receiver.receive()
        print(f"Sender: {address}")
        print(f"Received: {data!r}")
        print(f"Size: {len(data)} bytes")

except KeyboardInterrupt:
    print("\nStopping UDP Receiver")

finally:
    receiver.close()