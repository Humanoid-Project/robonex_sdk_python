import math

from robonex_sdk_py.robot.joints import MOTOR_BY_ID
from robonex_sdk_py.robot.robots import get_robot

DEFAULT_LIMIT_MARGIN_RAD = 0.05


def joint_limit_for(motor_id, margin=DEFAULT_LIMIT_MARGIN_RAD, robot="ver3"):
    get_robot(robot)
    joint = MOTOR_BY_ID.get(motor_id)
    if joint is None:
        raise KeyError(f"no joint limit for motor {motor_id}")
    if not margin >= 0.0 or not math.isfinite(margin) or joint.lower + margin >= joint.upper - margin:
        raise ValueError(f"invalid joint-limit margin for motor {motor_id}: {margin}")
    return joint.lower + margin, joint.upper - margin


def exceeds_joint_limit(position, motor_id, margin=DEFAULT_LIMIT_MARGIN_RAD, robot="ver3"):
    lower, upper = joint_limit_for(motor_id, margin, robot)
    return not (lower < position < upper)


def stop_limit_for(motor_id, margin=0.0, robot="ver3"):
    model = get_robot(robot)
    joint = MOTOR_BY_ID.get(motor_id)
    if joint is None:
        raise KeyError(f"no stop limit for motor {motor_id}")
    lower, upper = model.stop_limits.get(motor_id, (joint.lower, joint.upper))
    if not margin >= 0.0 or not math.isfinite(margin) or lower + margin >= upper - margin:
        raise ValueError(f"invalid stop-limit margin for motor {motor_id}: {margin}")
    return lower + margin, upper - margin


def exceeds_stop_limit(position, motor_id, margin=0.0, robot="ver3"):
    lower, upper = stop_limit_for(motor_id, margin, robot)
    return not (lower < position < upper)
