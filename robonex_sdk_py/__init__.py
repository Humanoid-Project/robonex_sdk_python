__version__ = "3.3.0"

import importlib

_LAZY = {
    "BUS_MAP_FILE": "robonex_sdk_py.robot.buses",
    "CAN_BITRATE": "robonex_sdk_py.robot.buses",
    "DEFAULT_BUS_MAP": "robonex_sdk_py.robot.buses",
    "GROUPS": "robonex_sdk_py.robot.buses",
    "BusMapError": "robonex_sdk_py.robot.buses",
    "bus_map": "robonex_sdk_py.robot.buses",
    "channel_for_group": "robonex_sdk_py.robot.buses",
    "ACTUATED_JOINTS": "robonex_sdk_py.robot.joints",
    "ALL_MOTORS": "robonex_sdk_py.robot.joints",
    "AUXILIARY_JOINTS": "robonex_sdk_py.robot.joints",
    "GROUP_ID_RANGES": "robonex_sdk_py.robot.joints",
    "HARDWARE_NAME_ALIASES": "robonex_sdk_py.robot.joints",
    "JOINT_BY_HARDWARE_NAME": "robonex_sdk_py.robot.joints",
    "JOINT_BY_ID": "robonex_sdk_py.robot.joints",
    "MOTOR_BY_HARDWARE_NAME": "robonex_sdk_py.robot.joints",
    "MOTOR_BY_ID": "robonex_sdk_py.robot.joints",
    "MOTOR_LIMITS_BY_ID": "robonex_sdk_py.robot.joints",
    "JointSpec": "robonex_sdk_py.robot.joints",
    "channel_for_motor_id": "robonex_sdk_py.robot.joints",
    "motor_ids_by_channel": "robonex_sdk_py.robot.joints",
    "FootRollClip": "robonex_sdk_py.robot.robot",
    "Robot": "robonex_sdk_py.robot.robot",
    "ROBOTS": "robonex_sdk_py.robot.robots",
    "get_robot": "robonex_sdk_py.robot.robots",
    "FeedbackHub": "robonex_sdk_py.robstride.motor",
    "Motor": "robonex_sdk_py.robstride.motor",
    "drain": "robonex_sdk_py.robstride.motor",
    "DEFAULT_INTERFACE": "robonex_sdk_py.robstride.protocol",
    "FAULT_BIT_NAMES": "robonex_sdk_py.robstride.protocol",
    "FAULT_STATUS_BIT_NAMES": "robonex_sdk_py.robstride.protocol",
    "FEEDBACK_FAULT_BIT_NAMES": "robonex_sdk_py.robstride.protocol",
    "HOST_ID": "robonex_sdk_py.robstride.protocol",
    "OVERTEMP_FAULT_C": "robonex_sdk_py.robstride.protocol",
    "build_arbitration_id": "robonex_sdk_py.robstride.protocol",
    "clamp": "robonex_sdk_py.robstride.protocol",
    "decode_fault_bits": "robonex_sdk_py.robstride.protocol",
    "decode_fault_status_bits": "robonex_sdk_py.robstride.protocol",
    "decode_feedback_fault_bits": "robonex_sdk_py.robstride.protocol",
    "float_to_uint": "robonex_sdk_py.robstride.protocol",
    "parse_arbitration_id": "robonex_sdk_py.robstride.protocol",
    "uint_to_float": "robonex_sdk_py.robstride.protocol",
    "ARMATURE": "robonex_sdk_py.robstride.specs",
    "DEFAULT_VELOCITY_ACCELERATION": "robonex_sdk_py.robstride.specs",
    "DEFAULT_VELOCITY_LIMIT_CURRENT": "robonex_sdk_py.robstride.specs",
    "MOTOR_SPECS": "robonex_sdk_py.robstride.specs",
    "NO_LOAD_SPEED": "robonex_sdk_py.robstride.specs",
    "PEAK_TORQUE": "robonex_sdk_py.robstride.specs",
    "RATED_TORQUE": "robonex_sdk_py.robstride.specs",
    "SPINNING_RATED_TORQUE": "robonex_sdk_py.robstride.specs",
    "VELOCITY_LIMIT": "robonex_sdk_py.robstride.specs",
    "MotorSpec": "robonex_sdk_py.robstride.specs",
    "clip_foot_roll": "robonex_sdk_py.safety.foot_roll",
    "foot_roll": "robonex_sdk_py.safety.foot_roll",
    "DEFAULT_LIMIT_MARGIN_RAD": "robonex_sdk_py.safety.limits",
    "exceeds_joint_limit": "robonex_sdk_py.safety.limits",
    "exceeds_stop_limit": "robonex_sdk_py.safety.limits",
    "joint_limit_for": "robonex_sdk_py.safety.limits",
    "stop_limit_for": "robonex_sdk_py.safety.limits",
    "DEFAULT_IMU_BAUDRATE": "robonex_sdk_py.sensors.imu",
    "DEFAULT_IMU_PORT": "robonex_sdk_py.sensors.imu",
    "EXPECTED_UPRIGHT_GRAVITY": "robonex_sdk_py.sensors.imu",
    "MOUNT_ROLL_DEG": "robonex_sdk_py.sensors.imu",
    "VER3": "robonex_sdk_py.ver3.robot",
}


_SUBPACKAGES = {module.split(".")[1] for module in _LAZY.values()}


def __getattr__(name):
    if name in _SUBPACKAGES:
        for module in _LAZY.values():
            if module.startswith(f"{__name__}.{name}."):
                importlib.import_module(module)
        return importlib.import_module(f"{__name__}.{name}")
    module = _LAZY.get(name)
    if module is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(importlib.import_module(module), name)
    globals()[name] = value
    return value


def __dir__():
    return sorted(set(globals()) | set(_LAZY) | _SUBPACKAGES)


__all__ = [
    "ARMATURE",
    "ACTUATED_JOINTS",
    "ALL_MOTORS",
    "AUXILIARY_JOINTS",
    "BUS_MAP_FILE",
    "BusMapError",
    "CAN_BITRATE",
    "DEFAULT_BUS_MAP",
    "DEFAULT_IMU_BAUDRATE",
    "DEFAULT_IMU_PORT",
    "DEFAULT_INTERFACE",
    "DEFAULT_LIMIT_MARGIN_RAD",
    "DEFAULT_VELOCITY_ACCELERATION",
    "DEFAULT_VELOCITY_LIMIT_CURRENT",
    "EXPECTED_UPRIGHT_GRAVITY",
    "FAULT_BIT_NAMES",
    "FAULT_STATUS_BIT_NAMES",
    "FEEDBACK_FAULT_BIT_NAMES",
    "FeedbackHub",
    "FootRollClip",
    "GROUPS",
    "GROUP_ID_RANGES",
    "HARDWARE_NAME_ALIASES",
    "HOST_ID",
    "JOINT_BY_HARDWARE_NAME",
    "JOINT_BY_ID",
    "JointSpec",
    "MOTOR_BY_HARDWARE_NAME",
    "MOTOR_BY_ID",
    "MOTOR_LIMITS_BY_ID",
    "MOTOR_SPECS",
    "MOUNT_ROLL_DEG",
    "Motor",
    "MotorSpec",
    "NO_LOAD_SPEED",
    "OVERTEMP_FAULT_C",
    "PEAK_TORQUE",
    "RATED_TORQUE",
    "ROBOTS",
    "Robot",
    "SPINNING_RATED_TORQUE",
    "VELOCITY_LIMIT",
    "VER3",
    "__version__",
    "build_arbitration_id",
    "bus_map",
    "channel_for_group",
    "channel_for_motor_id",
    "clamp",
    "clip_foot_roll",
    "decode_fault_bits",
    "decode_fault_status_bits",
    "decode_feedback_fault_bits",
    "drain",
    "exceeds_joint_limit",
    "exceeds_stop_limit",
    "float_to_uint",
    "foot_roll",
    "get_robot",
    "joint_limit_for",
    "motor_ids_by_channel",
    "parse_arbitration_id",
    "stop_limit_for",
    "uint_to_float",
]
