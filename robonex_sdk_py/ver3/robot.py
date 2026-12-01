import math

from robonex_sdk_py.robot.robot import FootRollClip, Robot

MOTOR_IDS = tuple(range(1, 13)) + tuple(range(16, 28))
STOP_LIMITS_DEG = {
    1: (-46.8, 44.5),
    2: (-89.2, 113.8),
    3: (-145.0, 13.9),
    4: (-63.6, 4.2),
    5: (-38.6, 31.2),
    6: (-36.2, 28.1),
    7: (-44.5, 46.8),
    8: (-113.8, 89.2),
    9: (-13.9, 145.0),
    10: (-4.2, 63.6),
    11: (-31.2, 38.6),
    12: (-28.1, 36.2),
}
FOOT_ROLL_LIMIT_DEG = 12.0
FOOT_ROLL_COEFFS = (-0.001195, 0.498159, 0.491024, -0.105182, -0.031960, 0.006356)
FOOT_ROLL_PAIR_IDS = ((5, 6, 1.0), (11, 12, -1.0))

VER3 = Robot(
    "ver3",
    MOTOR_IDS,
    {motor_id: (math.radians(lower), math.radians(upper)) for motor_id, (lower, upper) in STOP_LIMITS_DEG.items()},
    FootRollClip(math.radians(FOOT_ROLL_LIMIT_DEG), FOOT_ROLL_COEFFS, FOOT_ROLL_PAIR_IDS),
)
