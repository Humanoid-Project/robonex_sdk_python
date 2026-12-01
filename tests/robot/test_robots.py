import math
from dataclasses import replace

import pytest

from robonex_sdk_py.robot.joints import JOINT_BY_ID
from robonex_sdk_py.robot.robot import FootRollClip, validate_robot
from robonex_sdk_py.robot.robots import ROBOTS, get_robot
from robonex_sdk_py.safety.limits import joint_limit_for, stop_limit_for
from robonex_sdk_py.ver3.robot import VER3


STOP_DEG = {
    1: (-46.8, 44.5), 2: (-89.2, 113.8), 3: (-145.0, 13.9), 4: (-63.6, 4.2), 5: (-38.6, 31.2), 6: (-36.2, 28.1),
    7: (-44.5, 46.8), 8: (-113.8, 89.2), 9: (-13.9, 145.0), 10: (-4.2, 63.6), 11: (-31.2, 38.6), 12: (-28.1, 36.2),
}


def test_stop_limits_are_the_2026_11_17_measurement_and_contain_the_command_limits():
    assert set(VER3.stop_limits) == set(STOP_DEG)
    for motor_id, (lower, upper) in STOP_DEG.items():
        assert VER3.stop_limits[motor_id] == (math.radians(lower), math.radians(upper))
        assert stop_limit_for(motor_id) == VER3.stop_limits[motor_id]
        joint = JOINT_BY_ID[motor_id]
        assert VER3.stop_limits[motor_id][0] <= joint.lower < joint.upper <= VER3.stop_limits[motor_id][1]


def test_ver3_is_the_only_robot():
    assert set(ROBOTS) == {"ver3"} and get_robot() is VER3 and get_robot("ver3") is VER3
    for retired in ("ver2", "ver2_edu"):
        with pytest.raises(ValueError, match="unknown robot"):
            get_robot(retired)
        with pytest.raises(ValueError):
            joint_limit_for(1, robot=retired)


def test_foot_roll_clip_pairs_the_ankle_motors():
    assert VER3.foot_roll.limit == math.radians(12.0)
    assert VER3.foot_roll.pairs == ((5, 6, 1.0), (11, 12, -1.0))
    assert VER3.motor_ids == tuple(range(1, 13)) + tuple(range(16, 28))


@pytest.mark.parametrize("change,match", [
    (dict(motor_ids=VER3.motor_ids[1:]), "missing leg motor 1"),
    (dict(motor_ids=VER3.motor_ids + (1,)), "repeats"),
    (dict(motor_ids=VER3.motor_ids + (99,)), "not registered"),
    (dict(stop_limits={k: v for k, v in VER3.stop_limits.items() if k != 4}), "no stop limit"),
    (dict(stop_limits={**VER3.stop_limits, 4: (-1.0, -0.5)}), "not inside its stop limit"),
    (dict(stop_limits={**VER3.stop_limits, 16: (-1.0, 1.0)}), "non-leg motor"),
    (dict(foot_roll=FootRollClip(0.2, VER3.foot_roll.coeffs, ((5, 16, 1.0),))), "foot-roll pair"),
    (dict(foot_roll=None), "no foot-roll clip"),
])
def test_validate_robot_rejects_broken_tables(change, match):
    with pytest.raises(ValueError, match=match):
        validate_robot(replace(VER3, **change))
