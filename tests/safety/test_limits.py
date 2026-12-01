import math

import pytest

from robonex_sdk_py.robot.joints import AUXILIARY_JOINTS, JOINT_BY_ID, MOTOR_LIMITS_BY_ID
from robonex_sdk_py.safety.limits import exceeds_stop_limit, joint_limit_for, stop_limit_for


def test_joint_limit_margin_is_validated():
    joint = JOINT_BY_ID[3]
    assert joint_limit_for(3) == pytest.approx((joint.lower + 0.05, joint.upper - 0.05))
    with pytest.raises(ValueError):
        joint_limit_for(3, margin=(joint.upper - joint.lower))


def test_auxiliary_motors_fall_back_to_their_motor_limits():
    for joint in AUXILIARY_JOINTS:
        assert stop_limit_for(joint.motor_id) == MOTOR_LIMITS_BY_ID[joint.motor_id]
        assert stop_limit_for(joint.motor_id) == joint_limit_for(joint.motor_id, 0.0)


def test_stop_limit_for_rejects_bad_input():
    with pytest.raises(KeyError):
        stop_limit_for(99)
    with pytest.raises(ValueError):
        stop_limit_for(4, -0.01)
    with pytest.raises(ValueError):
        stop_limit_for(4, 2.0)
    with pytest.raises(ValueError):
        stop_limit_for(4, robot="ver2")


def test_exceeds_stop_limit_edges():
    lower, upper = stop_limit_for(4)
    assert not exceeds_stop_limit(0.0, 4)
    assert exceeds_stop_limit(lower, 4) and exceeds_stop_limit(upper, 4)
    assert not exceeds_stop_limit(math.nextafter(upper, 0.0), 4)
    assert exceeds_stop_limit(upper - 0.005, 4, 0.01)
    assert not exceeds_stop_limit(float("nan"), 4)
