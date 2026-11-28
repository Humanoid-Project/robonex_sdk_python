import math
from types import SimpleNamespace

import pytest

import robonex_common.can as can_module
from robonex_common import limits, models
from robonex_common.can import Motor
from robonex_common.joints import AUXILIARY_JOINTS, MOTOR_BY_ID, MOTOR_LIMITS_BY_ID
from robonex_common.motors import BLOCKED_MOTOR_MODELS, MOTOR_PHYSICS, RATED_TORQUE, MotorBlockedError
from robonex_common.protocol import COMM_ENABLE, COMM_OPERATION, COMM_PARAMETER_READ, COMM_STOP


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


CAD_DEG = {
    17: (-45.0, 7.7), 22: (-7.7, 45.0),
    18: (-29.0, 45.0), 23: (-45.0, 29.0),
    19: (-35.0, 34.7), 24: (-34.7, 35.0),
    27: (-18.6, 33.9),
}


def test_cad_limits_replace_the_placeholders():
    for motor_id, bounds in CAD_DEG.items():
        assert MOTOR_LIMITS_BY_ID[motor_id] == pytest.approx(tuple(math.radians(v) for v in bounds), abs=1e-6)
    for motor_id in (16, 21):
        assert MOTOR_LIMITS_BY_ID[motor_id] == pytest.approx((-math.radians(100), math.radians(100)), abs=1e-6)
    for motor_id in (20, 25):
        assert MOTOR_LIMITS_BY_ID[motor_id] == pytest.approx((-math.radians(45), math.radians(45)), abs=1e-6)
    assert MOTOR_LIMITS_BY_ID[26] == pytest.approx((-math.radians(30), math.radians(30)), abs=1e-6)


def test_every_aux_limit_contains_the_hold_pose_and_stays_consent_gated():
    for joint in AUXILIARY_JOINTS:
        assert joint.lower < 0.0 < joint.upper
    assert limits.CAD_LIMIT_MOTOR_IDS == tuple(sorted(CAD_DEG))
    assert {limits.limit_status(i) for i in CAD_DEG} == {"cad"}
    assert {limits.limit_status(i) for i in (16, 20, 21, 25, 26)} == {"placeholder"}
    assert limits.placeholder_motor_ids(range(16, 28)) == tuple(range(16, 28))
    with pytest.raises(limits.PlaceholderLimitError, match="27"):
        limits.require_placeholder_consent([27], allowed=False)
    models._check(models.VER3)


def test_rs10p_is_blocked():
    assert set(BLOCKED_MOTOR_MODELS) == {"rs10p"}
    assert limits.BLOCKED_MOTOR_IDS == (17, 22)
    assert {MOTOR_BY_ID[i].motor_model for i in limits.BLOCKED_MOTOR_IDS} == {"rs10p"}
    with pytest.raises(MotorBlockedError, match="17, 22"):
        limits.require_not_blocked([1, 17, 22, 27])
    limits.require_not_blocked([1, 16, 18, 27])


@pytest.mark.parametrize("call", [
    lambda m: m.enable(),
    lambda m: m.control(0.0, 0.0, 1.0, 0.1),
    lambda m: m.write_parameter_f32(0x700B, 1.0),
    lambda m: m.write_parameter_u8(0x7005, 0),
    lambda m: m.write_run_mode_operation(),
    lambda m: m.set_active_report(True),
    lambda m: m._send(0x06, 0xFD, bytes(8)),
    lambda m: m._send(0x07, 0xFD, bytes(8)),
    lambda m: m._send(0x16, 0xFD, bytes(8)),
])
def test_rs10p_motor_sends_no_command(fake_can, call):
    bus = _Bus()
    motor = Motor(bus, 17, "rs10p")
    with pytest.raises(MotorBlockedError):
        call(motor)
    assert bus.sent == []


def test_rs10p_motor_may_still_stop_and_read(fake_can):
    bus = _Bus()
    motor = Motor(bus, 17, "rs10p")
    motor.stop()
    assert motor.read_parameter(0x7019, timeout=0.01) is None
    assert [(m.arbitration_id >> 24) & 0x1F for m in bus.sent] == [COMM_STOP, COMM_PARAMETER_READ]


def test_other_models_are_not_blocked(fake_can):
    for name in ("rs00", "rs02", "rs03", "rs05"):
        bus = _Bus()
        motor = Motor(bus, 18, name)
        motor.enable()
        motor.control(0.0, 0.0, 1.0, 0.1)
        assert [(m.arbitration_id >> 24) & 0x1F for m in bus.sent] == [COMM_ENABLE, COMM_OPERATION]


def test_official_armature_and_rs05_rated_torque():
    assert MOTOR_PHYSICS["rs00"]["armature"] == 0.001
    assert MOTOR_PHYSICS["rs05"]["armature"] == 0.0007
    assert MOTOR_PHYSICS["rs10p"]["armature"] == 0.00625
    for name in ("rs00", "rs05", "rs10p"):
        assert MOTOR_PHYSICS[name]["frictionloss"] == MOTOR_PHYSICS[name]["static_friction"] == 0.0
    assert RATED_TORQUE == {"rs02": 6.0, "rs03": 13.0, "rs05": 1.2, "rs00": 3.6, "rs10p": 9.5}


def test_rs10p_block_also_applies_to_a_spec_object(fake_can):
    from robonex_common.motors import MOTOR_SPECS
    bus = _Bus()
    motor = Motor(bus, 22, MOTOR_SPECS["rs10p"])
    with pytest.raises(MotorBlockedError):
        motor.enable()
    motor._send(0x00, 0xFD, bytes(8))
    assert [(m.arbitration_id >> 24) & 0x1F for m in bus.sent] == [0x00]


def test_require_not_blocked_refuses_unknown_ids():
    with pytest.raises(ValueError, match="not a registered motor"):
        limits.require_not_blocked([14])
