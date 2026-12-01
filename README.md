# robonex_sdk_python
Python interface for the RoboNex robot SDK

# Installation
## Dependencies
- Python >= 3.10
- numpy >= 1.21
- python-can >= 4.0 (extra `can`)
- A C++17 compiler and git: the N100 IMU module is compiled from the C++ SDK
  [robonex_sdk](https://github.com/Humanoid-Project/robonex_sdk) `v3.3.0` during the install

### Installing without cloning
```bash
sudo apt install python3-pip build-essential git
pip3 install "robonex-sdk-python[can] @ git+https://github.com/Humanoid-Project/robonex_sdk_python.git@v3.3.0"
```
In an Isaac Sim / Isaac Lab environment install without the `can` extra:
```bash
pip3 install "robonex-sdk-python @ git+https://github.com/Humanoid-Project/robonex_sdk_python.git@v3.3.0"
```

### Installing from source
Execute the following commands in the terminal:
```bash
cd ~
sudo apt install python3-pip build-essential git
git clone https://github.com/Humanoid-Project/robonex_sdk_python.git
cd robonex_sdk_python
pip3 install -e ".[can]"
```
In an Isaac Sim / Isaac Lab environment install without the `can` extra (`pip3 install -e .`): python-can upgrades
`packaging`, which breaks the isaacsim-core and isaaclab pins.

To build the IMU module from a local C++ SDK checkout instead of GitHub:
```bash
ROBONEX_SDK_SOURCE_DIR=~/robonex_sdk pip3 install -e ".[can]"
```

# Usage
The Python SDK keeps the same modules and values as the C++ SDK
[robonex_sdk](https://github.com/Humanoid-Project/robonex_sdk).
## Robot
```python
from robonex_sdk_py import MOTOR_BY_ID, get_robot

robot = get_robot("ver3")
print(robot.motor_ids)
print(MOTOR_BY_ID[4])
```
## Joint limits
```python
from robonex_sdk_py.safety.limits import joint_limit_for, stop_limit_for

print(joint_limit_for(4))
print(stop_limit_for(4))
```
## IMU
```python
from robonex_sdk_py.sensors import n100

config = n100.DriverConfig()
with n100.ImuDriver(config) as driver:
    sample = driver.wait_for_sample(1.0)
    print(sample.projected_gravity)
```

## IMU configuration
Read or change the N100 output rates over its serial port (run it in an interactive terminal):
```bash
python3 -m robonex_sdk_py.sensors.n100_config --verify 3
python3 -m robonex_sdk_py.sensors.n100_config --rate 40 400 --rate 41 200 --save
```

## Test
```bash
cd ~/robonex_sdk_python
pip3 install -e ".[can,test]"
python3 -m pytest -q
```

# License
Licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE). Copyright 2026 RoboNex. See [NOTICE](NOTICE).
