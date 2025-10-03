# Simple Airpods script
Simple script to set airpods name and get notification packets (such as battery)

## Requirements
* PyBluez
* bluetoothctl

## Usage
```
% ./main.py -h
usage: main.py [-h] [-m MAC] [-l] [-n NAME] [-b] [-v]

options:
  -h, --help       show this help message and exit
  -m, --mac MAC    specify mac instead of attempting to detect
  -l, --listen     listen for and print packets
  -n, --name NAME  new name to set
  -b, --battery    print battery packet and exit
  -v, --verbose
```

## TODO
* Move away from the deprecated PyBluez
