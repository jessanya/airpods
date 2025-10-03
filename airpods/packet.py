#!/usr/bin/env python3

import logging

from construct import (
    Array,
    Byte,
    Bytes,
    Const,
    ConstError,
    Container,
    Enum,
    GreedyBytes,
    Hex,
    Int8ub,
    Int16ub,
    Padding,
    Rebuild,
    Struct,
    Switch,
    this,
)

logger = logging.getLogger('Packet')

header = (
    'signature' / Const(b'\x04\x00\x04\x00'),
    'type'
    / Hex(
        Enum(
            Byte,
            BATTERY=0x04,
            EAR_DETECTION=0x06,
            SETTINGS=0x09,
            NOTIFICATION_FILTER=0x0F,
            HEAD_TRACKING=0x17,
            RENAME=0x1A,
            METADATA=0x1D,
            SET_SPECIFIC_FEATURES=0x4D,
        )
    ),
)

NotificationFilter = Struct(Const(b'\x00\xff\xff\xff\xff'))

SetSpecificFeatures = Struct(Const(b'\x00\xff\x00\x00\x00\x00\x00\x00\x00'))

Rename = Struct(
    Const(b'\x00\x01'), 'size' / Rebuild(Int8ub, lambda ctx: len(ctx.name)), Padding(1), 'name' / Bytes(this.size)
)

Battery = Struct(
    'count' / Int16ub,  # pyright: ignore[reportOperatorIssue]
    'components'
    / Array(
        this.count,
        Struct(
            'type' / Hex(Enum(Byte, LEFT=0x04, RIGHT=0x02, CASE=0x08)),
            Const(b'\x01'),
            'level' / Int8ub,  # pyright: ignore[reportOperatorIssue]
            'status' / Hex(Enum(Byte, CHARGING=0x01, NOT_CHARGING=0x02, DISCONNECTED=0x04)),
            Const(b'\x01'),
        ),
    ),
)

NoiseControl = Struct('mode' / Enum(Byte, OFF=1, NOISE_CANCELLATION=2, TRANSPARENCY=3, ADAPTIVE=4), Padding(3))

ConversationalAwareness = Struct('mode' / Enum(Byte, ON=1, OFF=2), Padding(3))

Settings = Struct(
    'type' / Hex(Enum(Int16ub, NOISE_CONTROL=0x0D, CONVERSATIONAL_AWARENESS=0x28, ADAPTIVE_NOISE=0x2E)),
    'body'
    / Switch(
        this.type, {'NOISE_CONTROL': NoiseControl, 'CONVERSATIONAL_AWARENESS': ConversationalAwareness}, GreedyBytes
    ),
)

EarDetectionEnum = Enum(Int8ub, IN_EAR=0, NOT_IN_EAR=1, IN_CASE_OPEN=2, IN_CASE_CLOSED=3)  # maybe
EarDetection = Struct(Int8ub, 'left' / EarDetectionEnum, 'right' / EarDetectionEnum)

Packet = Struct(
    *header,
    'body'
    / Switch(
        this.type,
        {
            'BATTERY': Battery,
            'SETTINGS': Settings,
            'RENAME': Rename,
            'NOTIFICATION_FILTER': NotificationFilter,
            'SET_SPECIFIC_FEATURES': SetSpecificFeatures,
            'EAR_DETECTION': EarDetection,
        },
        GreedyBytes,
    ),
)


def parse(data: bytes) -> Container | None | bytes:
    try:
        # print('Raw:', data)
        pkt = Packet.parse(data)
        return pkt
    except ConstError:
        return data
