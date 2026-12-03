from dataclasses import dataclass


@dataclass(frozen=True)
class MotorSpec:
    name: str
    p_min: float
    p_max: float
    v_min: float
    v_max: float
    t_min: float
    t_max: float
    kp_max: float
    kd_max: float


MOTOR_SPECS = {
    "rs02": MotorSpec("RS02", -12.57, 12.57, -44.0, 44.0, -17.0, 17.0, 500.0, 5.0),
    "rs03": MotorSpec("RS03", -12.57, 12.57, -20.0, 20.0, -60.0, 60.0, 5000.0, 100.0),
    "rs05": MotorSpec("RS05", -12.57, 12.57, -50.0, 50.0, -5.5, 5.5, 500.0, 5.0),
    "rs00": MotorSpec("RS00", -12.57, 12.57, -33.0, 33.0, -14.0, 14.0, 500.0, 5.0),
    "rs10p": MotorSpec("RS10P", -12.57, 12.57, -13.0, 13.0, -42.0, 42.0, 5000.0, 100.0),
}
ARMATURE = {"rs02": 0.0042, "rs03": 0.02, "rs05": 0.0007, "rs00": 0.001, "rs10p": 0.00625}
RATED_TORQUE = {"rs02": 6.0, "rs03": 13.0, "rs05": 1.2, "rs00": 3.6, "rs10p": 9.5}
SPINNING_RATED_TORQUE = {"rs02": 6.0, "rs03": 20.0}
PEAK_TORQUE = {"rs02": 17.0, "rs03": 60.0, "rs05": 5.5, "rs00": 14.0, "rs10p": 42.0}
NO_LOAD_SPEED = {"rs02": 42.9, "rs03": 20.9, "rs05": 50.3, "rs00": 33.0, "rs10p": 13.1}
VELOCITY_LIMIT_DERATE = 0.9
VELOCITY_LIMIT = {"rs02": 38.61, "rs03": 18.81, "rs05": 45.27, "rs00": 29.7, "rs10p": 11.79}
DEFAULT_VELOCITY_LIMIT_CURRENT = {"rs02": 4.0, "rs03": 8.0}
DEFAULT_VELOCITY_ACCELERATION = {"rs02": 20.0, "rs03": 10.0}
