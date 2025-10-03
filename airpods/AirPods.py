#!/usr/bin/env python3

import argparse
import asyncio
import logging

from .connection import Connection
from .packet import Packet, parse

logger = logging.getLogger('AirPods')


class AirPods:
    def __init__(self, address: str) -> None:
        self.connection = Connection(address)
        self.connection.connect()

    async def start(self, args: argparse.Namespace) -> None:
        self._running = True
        try:
            if args.name is not None:
                await self.rename(args.name)
            # self.connection.send(Packet.build({'type': 'NOTIFICATION_FILTER', 'body': None}))
            # self.connection.send(Packet.build({'type': 'SET_SPECIFIC_FEATURES', 'body': None}))
            # self.connection.send(
            #     Packet.build(
            #         {'type': 'SETTINGS', 'body': {'type': 'CONVERSATIONAL_AWARENESS', 'body': {'mode': 'ON'}}}
            #     )
            # )
            if args.listen or args.battery:
                while self._running:
                    pkt = parse(self.connection.recv())
                    if pkt is None or isinstance(pkt, bytes):
                        continue
                    if args.listen or args.battery and pkt.type == 'BATTERY':
                        print(pkt)

                        if not args.listen:
                            break

        except (KeyboardInterrupt, asyncio.CancelledError):
            pass
        finally:
            await self.cleanup()

    async def rename(self, name: str | bytes) -> None:
        if isinstance(name, str):
            name = name.encode()
        logger.info(f'Renaming to: {name!r}')
        data = Packet.build({'type': 'RENAME', 'body': {'name': name}})
        self.connection.send(data)

    async def cleanup(self) -> None:
        self.connection.close()
