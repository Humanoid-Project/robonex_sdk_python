from dataclasses import dataclass

from robonex_sdk_py.robot.buses import bus_map, channel_for_group


@dataclass(frozen=True)
class JointSpec:
    motor_id: int
    hardware_name: str
    motor_model: str
    group: str
    lower: float
    upper: float

    @property
    def channel(self):
        return channel_for_group(self.group)


ACTUATED_JOINTS = (
    JointSpec(1, "left_hip_yaw", "rs02", "left_leg", -0.799361, 0.759218),
    JointSpec(2, "left_hip_pitch", "rs03", "left_leg", -1.53938, 1.968731),
    JointSpec(3, "left_hip_roll", "rs03", "left_leg", -2.513274, 0.225147),
    JointSpec(4, "left_knee_pitch", "rs03", "left_leg", -1.092576, 0.0),
    JointSpec(5, "left_ankle_upper", "rs02", "left_leg", -0.656244, 0.506145),
    JointSpec(6, "left_ankle_lower", "rs02", "left_leg", -0.593412, 0.472984),
    JointSpec(7, "right_hip_yaw", "rs02", "right_leg", -0.759218, 0.799361),
    JointSpec(8, "right_hip_pitch", "rs03", "right_leg", -1.968731, 1.53938),
    JointSpec(9, "right_hip_roll", "rs03", "right_leg", -0.225147, 2.513274),
    JointSpec(10, "right_knee_pitch", "rs03", "right_leg", 0.0, 1.092576),
    JointSpec(11, "right_ankle_upper", "rs02", "right_leg", -0.506145, 0.656244),
    JointSpec(12, "right_ankle_lower", "rs02", "right_leg", -0.472984, 0.593412),
)
AUXILIARY_JOINTS = (
    JointSpec(16, "left_shoulder_pitch", "rs02", "left_arm", -1.483530, 3.054326),
    JointSpec(17, "left_shoulder_roll", "rs10p", "left_arm", -1.535890, 0.052360),
    JointSpec(18, "left_shoulder_yaw", "rs00", "left_arm", -1.535890, 1.466077),
    JointSpec(19, "left_elbow", "rs00", "left_arm", -1.850049, 0.663225),
    JointSpec(20, "left_wrist_roll", "rs05", "left_arm", -3.141593, 3.141593),
    JointSpec(21, "right_shoulder_pitch", "rs02", "right_arm", -3.054326, 1.483530),
    JointSpec(22, "right_shoulder_roll", "rs10p", "right_arm", -0.052360, 1.535890),
    JointSpec(23, "right_shoulder_yaw", "rs00", "right_arm", -1.466077, 1.535890),
    JointSpec(24, "right_elbow", "rs00", "right_arm", -0.663225, 1.850049),
    JointSpec(25, "right_wrist_roll", "rs05", "right_arm", -3.141593, 3.141593),
    JointSpec(26, "neck_yaw", "rs05", "head", -0.523599, 0.523599),
    JointSpec(27, "neck_pitch", "rs05", "head", -0.324631, 0.591667),
)
ALL_MOTORS = ACTUATED_JOINTS + AUXILIARY_JOINTS
GROUP_ID_RANGES = {
    "left_leg": range(1, 7),
    "right_leg": range(7, 13),
    "waist": range(13, 16),
    "left_arm": range(16, 21),
    "right_arm": range(21, 26),
    "head": range(26, 29),
}

JOINT_BY_ID = {joint.motor_id: joint for joint in ACTUATED_JOINTS}
MOTOR_BY_ID = {joint.motor_id: joint for joint in ALL_MOTORS}
MOTOR_LIMITS_BY_ID = {joint.motor_id: (joint.lower, joint.upper) for joint in ALL_MOTORS}
JOINT_BY_HARDWARE_NAME = {joint.hardware_name: joint for joint in ACTUATED_JOINTS}
HARDWARE_NAME_ALIASES = {"left_wrist_yaw": "left_wrist_roll", "right_wrist_yaw": "right_wrist_roll"}
MOTOR_BY_HARDWARE_NAME = {joint.hardware_name: joint for joint in ALL_MOTORS}
MOTOR_BY_HARDWARE_NAME.update({alias: MOTOR_BY_HARDWARE_NAME[name] for alias, name in HARDWARE_NAME_ALIASES.items()})


def motor_ids_by_channel(motors=ACTUATED_JOINTS, mapping=None):
    mapping = bus_map() if mapping is None else mapping
    channels = {}
    for joint in motors:
        channels.setdefault(channel_for_group(joint.group, mapping), []).append(joint.motor_id)
    return {channel: tuple(ids) for channel, ids in channels.items()}


def channel_for_motor_id(motor_id):
    joint = MOTOR_BY_ID.get(motor_id)
    if joint is None:
        raise ValueError(f"No CAN channel for motor ID {motor_id}")
    return joint.channel
