import math

import pytest

from robonex_sdk_py.sensors.imu import DEFAULT_IMU_BAUDRATE, DEFAULT_IMU_PORT

n100 = pytest.importorskip("robonex_sdk_py.sensors.n100", reason="build the extension: pip install -e .")


def test_module_exposes_the_driver_api():
    names = {name for name in dir(n100) if not name.startswith("_")}
    assert names == {"DriverConfig", "DriverStats", "Euler", "ImuDriver", "ImuSample", "Quat", "Vec3", "crc16", "crc8",
                     "projected_gravity", "to_euler"}


def test_driver_defaults_match_the_imu_settings():
    config = n100.DriverConfig()
    assert (config.port, config.baudrate) == (DEFAULT_IMU_PORT, DEFAULT_IMU_BAUDRATE)


@pytest.mark.parametrize("data,crc8,crc16", [
    (b"", 0, 0),
    (bytes([0xFC, 0x40, 0x38, 0x01]), 87, 20943),
    (bytes(range(56)), 116, 6705),
])
def test_crc_values(data, crc8, crc16):
    assert (n100.crc8(data), n100.crc16(data)) == (crc8, crc16)


def test_projected_gravity_follows_the_orientation():
    upright = n100.projected_gravity(n100.Quat(1.0, 0.0, 0.0, 0.0))
    assert (upright.x, upright.y, upright.z) == pytest.approx((0.0, 0.0, -1.0))
    flipped = n100.projected_gravity(n100.Quat(0.0, 1.0, 0.0, 0.0))
    assert (flipped.x, flipped.y, flipped.z) == pytest.approx((0.0, 0.0, 1.0))


def test_euler_of_a_pure_roll():
    angle = 0.3
    euler = n100.to_euler(n100.Quat(math.cos(angle / 2), math.sin(angle / 2), 0.0, 0.0))
    assert (euler.roll, euler.pitch, euler.yaw) == pytest.approx((angle, 0.0, 0.0))


def test_vec3_behaves_like_a_sequence():
    vector = n100.Vec3(1.0, 2.0, 2.0)
    assert len(vector) == 3 and list(vector) == [1.0, 2.0, 2.0] and vector.norm() == 3.0


def test_driver_reports_a_missing_port():
    config = n100.DriverConfig()
    config.port = "/dev/robonex-sdk-test-no-such-port"
    driver = n100.ImuDriver(config)
    with pytest.raises(RuntimeError):
        driver.start()
    assert not driver.is_running


def test_sample_exposes_the_raw_frame_timing_read_only():
    sample = n100.ImuSample()
    assert (sample.raw_device_timestamp_us, sample.raw_host_timestamp_ns, sample.raw_frames) == (0, 0, 0)
    for name in ("raw_device_timestamp_us", "raw_host_timestamp_ns", "raw_frames"):
        with pytest.raises(AttributeError):
            setattr(sample, name, 1)
