# robonex_sdk_python
Python interface for the RoboNex robot SDK

# Installation
## Dependencies
- Python >= 3.10
- numpy >= 1.21
- python-can >= 4.0 (extra `can`)

### Installing from source
Execute the following commands in the terminal:
```bash
cd ~
sudo apt install python3-pip
git clone https://github.com/Humanoid-Project/robonex_sdk_python.git
cd robonex_sdk_python
pip3 install -e ".[can]"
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

## Test
```bash
cd ~/robonex_sdk_python
pip3 install -e ".[can,test]"
python3 -m pytest -q
```

# License
Licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE). Copyright 2026 RoboNex. See [NOTICE](NOTICE).
