from dataclasses import dataclass, field

from robonex_sdk_py.robot.joints import ACTUATED_JOINTS, JOINT_BY_ID, MOTOR_BY_ID


@dataclass(frozen=True)
class FootRollClip:
    limit: float
    coeffs: tuple[float, ...]
    pairs: tuple[tuple[int, int, float], ...]


@dataclass(frozen=True)
class Robot:
    name: str
    motor_ids: tuple[int, ...]
    stop_limits: dict = field(default_factory=dict)
    foot_roll: FootRollClip | None = None


def validate_robot(robot):
    def fail(what):
        raise ValueError(f"robot {robot.name}: {what}")

    if len(set(robot.motor_ids)) != len(robot.motor_ids):
        fail("repeats a motor ID")
    for motor_id in robot.motor_ids:
        if motor_id not in MOTOR_BY_ID:
            fail(f"motor ID {motor_id} is not registered")
    for joint in ACTUATED_JOINTS:
        if joint.motor_id not in robot.motor_ids:
            fail(f"is missing leg motor {joint.motor_id}")
        if joint.motor_id not in robot.stop_limits:
            fail(f"has no stop limit for leg motor {joint.motor_id}")
        lower, upper = robot.stop_limits[joint.motor_id]
        if not lower <= joint.lower < joint.upper <= upper:
            fail(f"command limit of motor {joint.motor_id} is not inside its stop limit")
    for motor_id in robot.stop_limits:
        if motor_id not in JOINT_BY_ID:
            fail(f"gives a stop limit for non-leg motor {motor_id}")
    roll = robot.foot_roll
    if roll is None or not roll.pairs or not roll.limit > 0.0:
        fail("has no foot-roll clip")
    for upper_id, lower_id, sign in roll.pairs:
        if upper_id not in JOINT_BY_ID or lower_id not in JOINT_BY_ID or sign not in (1.0, -1.0):
            fail("foot-roll pair is not two leg motors with sign +-1")
