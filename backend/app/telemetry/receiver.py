import socket
from collections.abc import Callable

class UDPReceiver:
    def __init__(self, host: str = "127.0.0.1", port: int = 20777, buffer_size: int = 4096) -> None:
        self.host = host
        self.port = port
        self.buffer_size = buffer_size
        self._socket: socket.socket | None = None
    def start(self):
        if self._socket is not None:
            raise RuntimeError("UDP Receiver is already")
        udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            udp_socket.bind((self.host, self.port))
        except OSError:
            udp_socket.close()
            raise
        self._socket = udp_socket
        print(f"UDP Receiver listening on {self.host}:{self.port}")
    def receive(self) -> tuple[bytes, tuple[str, int]]:
        if self._socket is None:
            raise RuntimeError("UDP Receiver has not been started")
        return self._socket.recvfrom(self.buffer_size)
    
    def close(self) -> None:
        if self._socket is not None:
            self._socket.close()
            self._socket = None

