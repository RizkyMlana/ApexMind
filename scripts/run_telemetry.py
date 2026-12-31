from app.telemetry.processorr import TelemetryProcessor
from app.telemetry.receiver import UDPReceiver

receiver = UDPReceiver()
processor = TelemetryProcessor()

try:
    receiver.start()
    print("Waiting for F1 22 telemetry")

    while True:
        data, address = receiver.receive()

        try:
            result = processor.process(data)
            if result is None:
                continue
            player_index = result.header.player_car_index
            player = result.cars[player_index]

            print(
                f"Speed: {player.speed} km/h | "
                f"Throttle: {player.throttle:.2f} | "
                f"Brake: {player.brake:.2f} | "
                f"Gear: {player.gear} | "
                f"RPM: {player.engine_rpm}"
            )
        except ValueError as error:
            print(f"Invalid telemetry receiver....")
except KeyboardInterrupt:
    print("\nStopping telemetry receiver....")

finally: 
    receiver.close()