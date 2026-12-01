import struct
from types import SimpleNamespace

import pytest

import robonex_sdk_py.robstride.motor as can_module
import robonex_sdk_py.robstride.protocol as protocol
from robonex_sdk_py.robstride.motor import Motor
from robonex_sdk_py.robstride.protocol import FAULT_STATUS_INDEX, MECHANICAL_POSITION_INDEX, build_arbitration_id


class _ReplyBus:
    def __init__(self, replies):
        self.replies = list(replies)
        self.sent = []

    def send(self, message):
        self.sent.append(message)

    def recv(self, timeout=None):
        return self.replies.pop(0) if self.replies else None


def _reply(motor_id, index, status, payload_bytes, host=protocol.HOST_ID):
    data = struct.pack("<H", index) + b"\x00\x00" + payload_bytes
    return SimpleNamespace(
        arbitration_id=build_arbitration_id(protocol.COMM_PARAMETER_READ, (status << 8) | motor_id, host),
        data=data,
        is_extended_id=True,
    )


@pytest.fixture
def fake_can(monkeypatch):
    if can_module.python_can is None:
        monkeypatch.setattr(can_module, "python_can", SimpleNamespace(Message=lambda **kw: SimpleNamespace(**kw)))


@pytest.mark.parametrize("index,fmt,raw", [
    (FAULT_STATUS_INDEX, "<I", struct.pack("<I", 0)),
    (MECHANICAL_POSITION_INDEX, "<f", struct.pack("<f", 0.0)),
])
def test_read_parameter_fail_status_returns_none(fake_can, index, fmt, raw):
    motor = Motor(_ReplyBus([_reply(4, index, 1, raw)]), 4, "rs03")
    assert motor.read_parameter(index, fmt, timeout=0.05) is None


def test_read_parameter_success_status_returns_value(fake_can):
    motor = Motor(_ReplyBus([_reply(4, MECHANICAL_POSITION_INDEX, 0, struct.pack("<f", 0.25))]), 4, "rs03")
    assert motor.read_parameter(MECHANICAL_POSITION_INDEX, timeout=0.05) == pytest.approx(0.25)


def test_read_parameter_ignores_other_motor_then_reads_own(fake_can):
    replies = [
        _reply(5, MECHANICAL_POSITION_INDEX, 0, struct.pack("<f", 9.0)),
        _reply(4, MECHANICAL_POSITION_INDEX, 0, struct.pack("<f", -0.5)),
    ]
    motor = Motor(_ReplyBus(replies), 4, "rs03")
    assert motor.read_mech_position(timeout=0.05) == pytest.approx(-0.5)


def test_read_mech_position_fail_reply_is_not_zero(fake_can):
    motor = Motor(_ReplyBus([_reply(4, MECHANICAL_POSITION_INDEX, 1, struct.pack("<f", 0.0))]), 4, "rs03")
    assert motor.read_mech_position(timeout=0.05) is None
