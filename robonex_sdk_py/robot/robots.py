from robonex_sdk_py.robot.robot import validate_robot
from robonex_sdk_py.ver3.robot import VER3

ROBOTS = {robot.name: robot for robot in (VER3,)}


def get_robot(name="ver3"):
    found = ROBOTS.get(name)
    if found is None:
        raise ValueError(f"unknown robot {name!r}; known: {', '.join(sorted(ROBOTS))}")
    return found


for _robot in ROBOTS.values():
    validate_robot(_robot)
