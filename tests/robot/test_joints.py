import math

import pytest

from robonex_sdk_py.robot.buses import DEFAULT_BUS_MAP
from robonex_sdk_py.robot.joints import (
    ALL_MOTORS,
    AUXILIARY_JOINTS,
    GROUP_ID_RANGES,
    JOINT_BY_ID,
    MOTOR_BY_ID,
    motor_ids_by_channel,
)
from robonex_sdk_py.robstride.specs import MOTOR_SPECS
from robonex_sdk_py.ver3.robot import VER3


MOTOR_TABLE = {
    1: ("left_hip_yaw", "rs02", "left_leg"), 2: ("left_hip_pitch", "rs03", "left_leg"),
    3: ("left_hip_roll", "rs03", "left_leg"), 4: ("left_knee_pitch", "rs03", "left_leg"),
    5: ("left_ankle_upper", "rs02", "left_leg"), 6: ("left_ankle_lower", "rs02", "left_leg"),
    7: ("right_hip_yaw", "rs02", "right_leg"), 8: ("right_hip_pitch", "rs03", "right_leg"),
    9: ("right_hip_roll", "rs03", "right_leg"), 10: ("right_knee_pitch", "rs03", "right_leg"),
    11: ("right_ankle_upper", "rs02", "right_leg"), 12: ("right_ankle_lower", "rs02", "right_leg"),
    16: ("left_shoulder_pitch", "rs02", "left_arm"), 17: ("left_shoulder_roll", "rs10p", "left_arm"),
    18: ("left_shoulder_yaw", "rs00", "left_arm"), 19: ("left_elbow", "rs00", "left_arm"),
    20: ("left_wrist_roll", "rs05", "left_arm"), 21: ("right_shoulder_pitch", "rs02", "right_arm"),
    22: ("right_shoulder_roll", "rs10p", "right_arm"), 23: ("right_shoulder_yaw", "rs00", "right_arm"),
    24: ("right_elbow", "rs00", "right_arm"), 25: ("right_wrist_roll", "rs05", "right_arm"),
    26: ("neck_yaw", "rs05", "head"), 27: ("neck_pitch", "rs05", "head"),
}


STOP_DEG = {
    1: (-46.8, 44.5), 2: (-89.2, 113.8), 3: (-145.0, 13.9), 4: (-63.6, 4.2), 5: (-38.6, 31.2), 6: (-36.2, 28.1),
    7: (-44.5, 46.8), 8: (-113.8, 89.2), 9: (-13.9, 145.0), 10: (-4.2, 63.6), 11: (-31.2, 38.6), 12: (-28.1, 36.2),
}


COMMAND_DEG = {
    1: (-45.8, 43.5), 2: (-88.2, 112.8), 3: (-144.0, 12.9), 4: (-62.6, 0.0), 5: (-37.6, 29.0), 6: (-34.0, 27.1),
    7: (-43.5, 45.8), 8: (-112.8, 88.2), 9: (-12.9, 144.0), 10: (0.0, 62.6), 11: (-29.0, 37.6), 12: (-27.1, 34.0),
}


ARM_DEG = {16: (-85.0, 175.0), 17: (-88.0, 3.0), 18: (-88.0, 84.0), 19: (-106.0, 38.0), 20: (-180.0, 180.0),
           21: (-175.0, 85.0), 22: (-3.0, 88.0), 23: (-84.0, 88.0), 24: (-38.0, 106.0), 25: (-180.0, 180.0)}
CAD_DEG = {27: (-18.6, 33.9)}


def test_motor_table():
    assert {j.motor_id: (j.hardware_name, j.motor_model, j.group) for j in ALL_MOTORS} == MOTOR_TABLE
    assert set(JOINT_BY_ID) == set(range(1, 13))
    assert all(j.motor_model in MOTOR_SPECS for j in ALL_MOTORS)


def test_group_ranges_hold_every_motor_and_leave_reserved_ids_free():
    for joint in ALL_MOTORS:
        assert joint.motor_id in GROUP_ID_RANGES[joint.group]
    used = set(MOTOR_BY_ID)
    assert not used & {13, 14, 15, 28}
    assert motor_ids_by_channel(ALL_MOTORS, DEFAULT_BUS_MAP) == {
        "can0": (1, 2, 3, 4, 5, 6), "can1": (7, 8, 9, 10, 11, 12), "can2": (16, 17, 18, 19, 20),
        "can3": (21, 22, 23, 24, 25), "can4": (26, 27)}


def test_command_limits_are_the_measured_stops_minus_margin():
    for motor_id, (lower, upper) in COMMAND_DEG.items():
        joint = JOINT_BY_ID[motor_id]
        assert (math.degrees(joint.lower), math.degrees(joint.upper)) == pytest.approx((lower, upper), abs=1e-4)


def test_arm_limits_are_the_bench_values_and_neck_limits_the_cad_and_provisional_values():
    for motor_id, (lower, upper) in {**ARM_DEG, **CAD_DEG}.items():
        joint = MOTOR_BY_ID[motor_id]
        assert (math.degrees(joint.lower), math.degrees(joint.upper)) == pytest.approx((lower, upper), abs=6e-5)
    for motor_id, half in ((26, 30.0),):
        joint = MOTOR_BY_ID[motor_id]
        assert (joint.lower, joint.upper) == pytest.approx((-math.radians(half), math.radians(half)), abs=1e-6)
    for joint in AUXILIARY_JOINTS:
        assert joint.lower < 0.0 < joint.upper


@pytest.mark.parametrize("left,right", [(1, 7), (2, 8), (3, 9), (4, 10), (5, 11), (6, 12),
                                        (16, 21), (17, 22), (18, 23), (19, 24), (20, 25)])
def test_right_side_mirrors_the_left(left, right):
    a, b = MOTOR_BY_ID[left], MOTOR_BY_ID[right]
    assert b.hardware_name == "right_" + a.hardware_name[len("left_"):]
    assert a.motor_model == b.motor_model
    assert (b.lower, b.upper) == pytest.approx((-a.upper, -a.lower))
    if left in STOP_DEG:
        assert VER3.stop_limits[right] == pytest.approx((-VER3.stop_limits[left][1], -VER3.stop_limits[left][0]))


def test_wrist_hardware_name_follows_the_robot_model_and_old_name_still_resolves():
    from robonex_sdk_py.robot.joints import HARDWARE_NAME_ALIASES, JOINT_BY_HARDWARE_NAME, MOTOR_BY_HARDWARE_NAME

    assert MOTOR_BY_ID[20].hardware_name == "left_wrist_roll"
    assert MOTOR_BY_ID[25].hardware_name == "right_wrist_roll"
    assert HARDWARE_NAME_ALIASES == {"left_wrist_yaw": "left_wrist_roll", "right_wrist_yaw": "right_wrist_roll"}
    assert MOTOR_BY_HARDWARE_NAME["left_wrist_yaw"] is MOTOR_BY_HARDWARE_NAME["left_wrist_roll"] is MOTOR_BY_ID[20]
    assert MOTOR_BY_HARDWARE_NAME["right_wrist_yaw"] is MOTOR_BY_HARDWARE_NAME["right_wrist_roll"] is MOTOR_BY_ID[25]
    assert all(MOTOR_BY_HARDWARE_NAME[joint.hardware_name] is joint for joint in ALL_MOTORS)
    assert len(MOTOR_BY_HARDWARE_NAME) == len(ALL_MOTORS) + len(HARDWARE_NAME_ALIASES)
    assert set(JOINT_BY_HARDWARE_NAME) == {joint.hardware_name for joint in JOINT_BY_ID.values()}
