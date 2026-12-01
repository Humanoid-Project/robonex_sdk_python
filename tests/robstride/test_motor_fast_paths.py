import struct

import numpy as np
import pytest

import robonex_sdk_py.robstride.motor as can_module
from robonex_sdk_py.robstride.motor import FeedbackHub, Motor
from robonex_sdk_py.robstride.protocol import (
    COMM_FEEDBACK,
    COMM_OPERATION,
    HOST_ID,
    build_arbitration_id,
    uint_to_float,
)
from robonex_sdk_py.robstride.specs import MOTOR_SPECS

NAN, INF = float("nan"), float("inf")


def _bits(value):
    if isinstance(value, np.ndarray):
        return ("ndarray", value.dtype.str, value.shape, value.tobytes())
    if isinstance(value, np.generic):
        return (type(value).__name__, value.tobytes())
    if isinstance(value, float):
        return ("float", struct.pack("<d", value))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(_bits(item) for item in value))
    return (type(value).__name__, repr(value))


def _reference_clamp(value, lower, upper):
    bounded = min(upper, value)
    if value != value or value == INF or value == -INF:
        raise ValueError
    return max(lower, bounded)


def _reference_float_to_uint(value, lower, upper, bits):
    value = _reference_clamp(value, lower, upper)
    return int((value - lower) / (upper - lower) * ((1 << bits) - 1))


class _Bus:
    def __init__(self):
        self.sent = []
        self.queue = []

    def send(self, message):
        self.sent.append(message)

    def recv(self, timeout=0.0):
        return self.queue.pop(0) if self.queue else None


def _reference_control_frame(motor_id, spec, pos, vel, kp, kd, torque):
    raw = [
        _reference_float_to_uint(pos, spec.p_min, spec.p_max, 16),
        _reference_float_to_uint(vel, spec.v_min, spec.v_max, 16),
        _reference_float_to_uint(kp, 0.0, spec.kp_max, 16),
        _reference_float_to_uint(kd, 0.0, spec.kd_max, 16),
    ]
    data = bytes(byte for value in raw for byte in ((value >> 8) & 0xFF, value & 0xFF))
    data16 = _reference_float_to_uint(torque, spec.t_min, spec.t_max, 16)
    return build_arbitration_id(COMM_OPERATION, data16, motor_id), data


@pytest.mark.skipif(can_module.python_can is None, reason="python-can is not installed")
def test_control_frames_match_the_byte_by_byte_encoding():
    rng = np.random.default_rng(9)
    bus = _Bus()
    odd = [NAN, INF, -INF, 1e9, -1e9, 0, 3, np.float32(1.5), np.float64(-2.5), True]
    for index in range(20000):
        name = list(MOTOR_SPECS)[index % len(MOTOR_SPECS)]
        spec = MOTOR_SPECS[name]
        motor = Motor(bus, 1 + index % 27, name)
        args = [float(value) for value in rng.uniform((-14, -60, -10, -1, -70), (14, 60, 5200, 110, 70))]
        if index % 3 == 0:
            args = [np.float64(value) for value in args]
        if index % 7 == 0:
            args[index % 5] = odd[index // 7 % len(odd)]
        if any(value != value or value in (INF, -INF) for value in args):
            with pytest.raises(ValueError):
                motor.control(*args)
            assert bus.sent == []
            continue
        motor.control(*args)
        message = bus.sent.pop()
        assert (message.arbitration_id, bytes(message.data)) == _reference_control_frame(motor.motor_id, spec, *args)
        assert message.is_extended_id and message.dlc == 8


def _reference_feedback(spec, data, data16):
    return (
        uint_to_float((data[0] << 8) | data[1], spec.p_min, spec.p_max, 16),
        uint_to_float((data[2] << 8) | data[3], spec.v_min, spec.v_max, 16),
        uint_to_float((data[4] << 8) | data[5], spec.t_min, spec.t_max, 16),
        ((data[6] << 8) | data[7]) / 10.0,
        (data16 >> 8) & 0x3F,
    )


def test_feedback_decoding_matches_uint_to_float_for_every_buffer_kind():
    rng = np.random.default_rng(10)
    kinds = (bytes, bytearray, list, tuple, lambda raw: memoryview(bytes(raw)))
    for index in range(20000):
        name = list(MOTOR_SPECS)[index % len(MOTOR_SPECS)]
        motor = Motor(None, 4, name)
        raw = [int(value) for value in rng.integers(0, 256, (8, 8, 8, 9, 12)[index % 5])]
        data16 = int(rng.integers(0, 1 << 16))
        result = motor.ingest_feedback(kinds[index % len(kinds)](raw), data16=data16, now=float(index))
        expected = _reference_feedback(MOTOR_SPECS[name], raw, data16)
        assert _bits(result) == _bits((float(index), *expected))
        assert motor.last_mode_status == (data16 >> 14) & 0x03
    motor = Motor(None, 4, "rs02")
    for short in (b"", bytes(7), [1, 2, 3]):
        assert motor.ingest_feedback(short) is None and motor.last_position is None


@pytest.mark.skipif(can_module.python_can is None, reason="python-can is not installed")
def test_hub_routes_only_feedback_addressed_to_the_host():
    rng = np.random.default_rng(11)
    message_type = can_module.python_can.Message
    motors = [Motor(None, motor_id, "rs02") for motor_id in range(2, 8)]
    hub = FeedbackHub(_Bus(), motors)
    for index in range(20000):
        comm_type = int(rng.choice([COMM_FEEDBACK, COMM_FEEDBACK, 0x01, 0x11, 0x18, 0x1F]))
        data16 = int(rng.integers(0, 1 << 16)) & ~0xFF | int(rng.integers(0, 12))
        destination = int(rng.choice([HOST_ID, HOST_ID, 0xFE, 3]))
        extended = index % 17 != 0
        arbitration_id = build_arbitration_id(comm_type, data16, destination)
        data = bytes(int(value) for value in rng.integers(0, 256, 8 if index % 9 else 6))
        message = message_type(arbitration_id=arbitration_id if extended else arbitration_id & 0x7FF,
                               data=data, is_extended_id=extended)
        before = {motor.motor_id: motor.last_feedback_time for motor in motors}
        routed = hub.route(message, now=float(index + 1))
        wanted = hub.motors.get(data16 & 0xFF) if extended and comm_type == COMM_FEEDBACK and destination == HOST_ID else None
        assert routed is (wanted if len(data) >= 8 else None)
        for motor in motors:
            updated = motor is wanted and len(data) >= 8
            assert motor.last_feedback_time == (float(index + 1) if updated else before[motor.motor_id])
        if wanted is not None and len(data) >= 8:
            assert _bits((wanted.last_position, wanted.last_velocity, wanted.last_torque, wanted.last_temp,
                          wanted.last_fault)) == _bits(_reference_feedback(wanted.spec, data, data16))


@pytest.mark.skipif(can_module.python_can is None, reason="python-can is not installed")
def test_control_rejects_a_non_integer_raw_value_without_chaining(monkeypatch):
    monkeypatch.setattr(can_module, "float_to_uint", lambda *args: 1.5)
    with pytest.raises(struct.error) as caught:
        Motor(_Bus(), 1, "rs02").control(0.0, 0.0, 1.0, 1.0)
    assert caught.value.__context__ is None


def test_feedback_decoding_includes_mode_status():
    motor = Motor(None, 1, MOTOR_SPECS["rs02"])
    data16 = (2 << 14) | (5 << 8) | 1
    payload = bytes.fromhex("8000800080000190")
    result = motor.ingest_feedback(payload, data16=data16, now=12.5)
    assert result[0] == 12.5
    assert motor.last_mode_status == 2
    assert motor.last_fault == 5
    assert motor.last_temp == 40.0
