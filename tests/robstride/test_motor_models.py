from types import SimpleNamespace

import pytest

import robonex_sdk_py.robstride.motor as can_module
from robonex_sdk_py.robstride.motor import Motor
from robonex_sdk_py.robstride.protocol import COMM_ENABLE, COMM_OPERATION


class _Bus:
    def __init__(self):
        self.sent = []

    def send(self, message):
        self.sent.append(message)

    def recv(self, timeout=None):
        return None


@pytest.fixture
def fake_can(monkeypatch):
    if can_module.python_can is None:
        monkeypatch.setattr(can_module, "python_can", SimpleNamespace(Message=lambda **kw: SimpleNamespace(**kw)))


def test_no_motor_model_is_blocked(fake_can):
    for name in ("rs00", "rs02", "rs03", "rs05", "rs10p"):
        bus = _Bus()
        motor = Motor(bus, 18, name)
        motor.enable()
        motor.control(0.0, 0.0, 1.0, 0.1)
        assert [(m.arbitration_id >> 24) & 0x1F for m in bus.sent] == [COMM_ENABLE, COMM_OPERATION]
