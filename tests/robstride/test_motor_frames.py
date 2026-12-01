from types import SimpleNamespace

import numpy as np
import pytest

import robonex_sdk_py.robstride.motor as can_module
from robonex_sdk_py.robstride.motor import Motor
from robonex_sdk_py.robstride.protocol import parse_arbitration_id
from robonex_sdk_py.robstride.specs import MOTOR_SPECS


class RecordingBus:
    def __init__(self, replies=()):
        self.sent = []
        self.replies = list(replies)

    def send(self, message):
        self.sent.append(message)

    def recv(self, timeout=0.0):
        return self.replies.pop(0) if self.replies else None


@pytest.fixture
def bus(monkeypatch):
    monkeypatch.setattr(
        can_module,
        "python_can",
        SimpleNamespace(Message=lambda **fields: SimpleNamespace(**fields)),
    )
    return RecordingBus()


def unpack(data):
    return tuple((data[i] << 8) | data[i + 1] for i in range(0, 8, 2))


def test_motor_encoding_ranges_are_the_published_mit_ranges():
    rs02, rs03 = MOTOR_SPECS["rs02"], MOTOR_SPECS["rs03"]
    assert (rs02.p_min, rs02.p_max, rs02.v_min, rs02.v_max) == (-12.57, 12.57, -44.0, 44.0)
    assert (rs02.t_min, rs02.t_max, rs02.kp_max, rs02.kd_max) == (-17.0, 17.0, 500.0, 5.0)
    assert (rs03.p_min, rs03.p_max, rs03.v_min, rs03.v_max) == (-12.57, 12.57, -20.0, 20.0)
    assert (rs03.t_min, rs03.t_max, rs03.kp_max, rs03.kd_max) == (-60.0, 60.0, 5000.0, 100.0)


@pytest.mark.parametrize(
    "model, kp, kd, torque, expected",
    [
        ("rs03", 150.0, 4.0, 0.0, (1966, 2621, 32767)),
        ("rs03", 1250.0, 75.0, 30.0, (16383, 49151, 49151)),
        ("rs02", 40.0, 2.0, 0.0, (5242, 26214, 32767)),
        ("rs02", 125.0, 3.75, -8.5, (16383, 49151, 16383)),
    ],
)
def test_control_frame_puts_each_field_in_its_slot(bus, model, kp, kd, torque, expected):
    motor = Motor(bus, 4, model)
    motor.control(pos=0.0, vel=0.0, kp=kp, kd=kd, torque=torque)
    message = bus.sent[-1]
    comm_type, data16, motor_id = parse_arbitration_id(message.arbitration_id)
    raw_pos, raw_vel, raw_kp, raw_kd = unpack(message.data)
    assert (comm_type, motor_id, message.is_extended_id) == (0x01, 4, True)
    assert (raw_pos, raw_vel) == (32767, 32767)
    assert (raw_kp, raw_kd, data16) == expected


def test_control_frame_encodes_position_and_velocity_on_the_model_scale(bus):
    Motor(bus, 2, "rs03").control(pos=6.285, vel=-10.0, kp=0.0, kd=0.0)
    Motor(bus, 1, "rs02").control(pos=6.285, vel=-22.0, kp=0.0, kd=0.0)
    rs03_pos, rs03_vel, _, _ = unpack(bus.sent[0].data)
    rs02_pos, rs02_vel, _, _ = unpack(bus.sent[1].data)
    assert rs03_pos == rs02_pos == 49151
    assert rs03_vel == rs02_vel == 16383


def test_enable_stop_and_run_mode_frames(bus):
    motor = Motor(bus, 9, "rs03")
    motor.enable()
    motor.stop(clear_fault=True)
    motor.write_run_mode_operation()
    enable, stop, run_mode = bus.sent
    assert parse_arbitration_id(enable.arbitration_id) == (0x03, 0xFD, 9)
    assert parse_arbitration_id(stop.arbitration_id) == (0x04, 0xFD, 9)
    assert stop.data[0] == 1
    assert parse_arbitration_id(run_mode.arbitration_id) == (0x12, 0xFD, 9)
    assert run_mode.data[0:2] == bytes((0x05, 0x70))
    assert run_mode.data[4] == 0


def test_mechanical_position_read_round_trip(bus):
    payload = bytes((0x19, 0x70, 0, 0)) + np.float32(-0.3857).tobytes()
    bus.replies.append(SimpleNamespace(arbitration_id=(0x11 << 24) | (5 << 8) | 0xFD, data=payload, is_extended_id=True))
    position = Motor(bus, 5, "rs02").read_mech_position(timeout=0.05)
    request = bus.sent[-1]
    assert parse_arbitration_id(request.arbitration_id) == (0x11, 0xFD, 5)
    assert request.data[0:2] == bytes((0x19, 0x70))
    assert position == pytest.approx(-0.3857, abs=1e-6)
