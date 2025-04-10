#/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import asyncio
import logging
import subprocess

from bluetooth import find_service

from airpods.AirPods import AirPods

logging.basicConfig(
    level=logging.DEBUG,
    format='[%(asctime)s] [%(levelname)s] %(name)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger('Main')

async def main(args):
    airpods = AirPods(args.mac)
    await airpods.start(args)

def get_connected_devices():
    try:
        return [x.split(' ')[1] for x in subprocess.check_output(['bluetoothctl', 'info']).decode().split('\n') if x.startswith('Device')]
    except subprocess.CalledProcessError:
        return []

AIRPOD_PROFILE = '4B6F7C74-07F4-49DE-B0B9-AB4304728F29'
def is_airpod(address):
    services = find_service(address=address)
    return any(any(x[0] == AIRPOD_PROFILE for x in service['profiles']) for service in services)

if __name__ == '__main__':

    parser = argparse.ArgumentParser()
    parser.add_argument('-m', '--mac', type=str)
    parser.add_argument('-l', '--listen', action='store_true', help='Listen for and print packets')
    parser.add_argument('-n', '--name', type=str, help='New name to set')
    args = parser.parse_args()
    if args.mac and not is_airpod(args.mac):
        logger.error('Not an AirPod')
        exit(1)

    if not args.mac:
        for device in get_connected_devices():
            if is_airpod(device):
                logger.info(f'Found AirPod @ {device}')
                args.mac = device

    if not args.mac:
        logger.error('AirPods not found')
        exit(1)

    loop = asyncio.new_event_loop()
    loop.run_until_complete(main(args))
