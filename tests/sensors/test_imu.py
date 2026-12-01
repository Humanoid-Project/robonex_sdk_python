from robonex_sdk_py.sensors.imu import DEFAULT_IMU_BAUDRATE, DEFAULT_IMU_PORT, MOUNT_ROLL_DEG


def test_imu_constants_are_the_measured_values():
    assert MOUNT_ROLL_DEG == 180.0
    assert DEFAULT_IMU_BAUDRATE == 921600
    assert DEFAULT_IMU_PORT.startswith("/dev/")
