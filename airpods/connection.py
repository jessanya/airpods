#!/usr/bin/env python3

import logging

import bluetooth

logger = logging.getLogger('Connection')

HANDSHAKE = bytes.fromhex('00000400 01 00 02 00 00 00 00 00 00 00 00 00')
ENABLE_NOTIFICATIONS = bytes.fromhex('04000400 0f 00 ff ff ff ff')


class Connection:
    def __init__(self, address: str, logger: logging.Logger | None = None) -> None:
        self.address = address
        self.sock = None

        self.logger = logger or logging.getLogger(f'Connection-{self.address}')

    def connect(self) -> None:
        #  self.sock = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        self.sock = bluetooth.BluetoothSocket(bluetooth.L2CAP)
        self.sock.connect((self.address, 0x1001))  # psm: 0x1001
        self.logger.info(f'Connected to {self.address}')
        self.logger.info('Sending handshake')
        self.send(HANDSHAKE)
        self.logger.info('Enabling notifications')
        self.send(ENABLE_NOTIFICATIONS)

    def send(self, data: bytes) -> None:
        if not self.sock:
            raise ConnectionError('Not connected')
        logger.debug(f'Send: {data}')
        self.sock.send(data)

    def recv(self, bufsize: int = 1024) -> bytes:
        if not self.sock:
            raise ConnectionError('Not connected')
        return self.sock.recv(bufsize)

    def close(self) -> None:
        if self.sock:
            self.sock.close()
            self.logger.info('Connection closed.')
            self.sock = None
