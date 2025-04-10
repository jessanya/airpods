#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import bluetooth
import logging
logger = logging.getLogger('Connection')
from typing import Optional

HANDSHAKE = bytes.fromhex('00000400 01 00 02 00 00 00 00 00 00 00 00 00')

class Connection:
    def __init__(self, address: str, logger: Optional[logging.Logger]=None):
        self.address = address
        self.sock = None
 
        self.logger = logger or logging.getLogger(f'Connection-{self.address}')

    def connect(self):
        self.sock = bluetooth.BluetoothSocket(bluetooth.L2CAP)
        self.sock.connect((self.address, 0x1001)) # psm: 0x1001
        self.logger.info(f'Connected to {self.address}, sending handshake')
        self.send(HANDSHAKE)

    def send(self, data: bytes):
        if not self.sock:
            raise ConnectionError('Not connected')
        logger.debug(f'Send: {data}')
        self.sock.send(data)

    def recv(self, bufsize: int = 1024) -> bytes:
        if not self.sock:
            raise ConnectionError('Not connected')
        return self.sock.recv(bufsize) 

    def close(self):
        if self.sock:
            self.sock.close()
            self.logger.info('Connection closed.')
            self.sock = None
