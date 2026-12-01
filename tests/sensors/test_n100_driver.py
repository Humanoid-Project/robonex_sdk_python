import math
import os
import struct
import threading
import time

import pytest

n100 = pytest.importorskip("robonex_sdk_py.sensors.n100", reason="build the extension: pip install -e .")


def _frame(frame_type, serial_num, payload):
    header = bytes((0xFC, frame_type, len(payload), serial_num))
    crc16 = n100.crc16(payload)
    return header + bytes((n100.crc8(header), crc16 >> 8, crc16 & 0xFF)) + payload + b"\xFD"


def _ahrs(serial_num):
    return _frame(0x41, serial_num, struct.pack("<10fq", 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 123))


@pytest.fixture
def pty_driver():
    master, slave = os.openpty()
    path = os.ttyname(slave)
    driver = n100.ImuDriver(n100.DriverConfig(port=path, low_latency=False, apply_reference_frame_transform=False))
    driver.start()
    state = {"master": master}
    yield driver, state
    driver.stop()
    if state["master"] is not None:
        os.close(state["master"])
    os.close(slave)


def _await(predicate, seconds=2.0):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.005)
    return False


@pytest.mark.parametrize("timeout", [0, -1, -20])
def test_read_timeout_below_one_millisecond_is_rejected(timeout):
    with pytest.raises(ValueError):
        n100.ImuDriver(n100.DriverConfig(read_timeout_ms=timeout))
    config = n100.DriverConfig()
    config.read_timeout_ms = timeout
    with pytest.raises(ValueError):
        n100.ImuDriver(config)


def test_read_timeout_of_one_millisecond_is_accepted():
    assert n100.ImuDriver(n100.DriverConfig(read_timeout_ms=1)).config.read_timeout_ms == 1


def test_latest_is_none_once_the_reader_died(pty_driver):
    driver, state = pty_driver
    os.write(state["master"], _ahrs(1))
    assert _await(lambda: driver.latest() is not None)
    os.close(state["master"])
    state["master"] = None
    assert _await(lambda: not driver.is_running)
    assert driver.last_error()
    assert driver.latest() is None
    start = time.monotonic()
    assert driver.wait_for_sample(1.0) is None
    assert time.monotonic() - start < 0.2


def test_latest_is_none_after_stop(pty_driver):
    driver, state = pty_driver
    os.write(state["master"], _ahrs(1))
    assert _await(lambda: driver.latest() is not None)
    driver.stop()
    assert driver.latest() is None


def test_wait_for_sample_rejects_nan(pty_driver):
    driver, _ = pty_driver
    with pytest.raises(ValueError):
        driver.wait_for_sample(math.nan)
    with pytest.raises(ValueError):
        driver.calibrate_gyro_bias(math.nan)


@pytest.mark.parametrize("timeout", [math.inf, 1e300, 1e12])
def test_infinite_and_huge_timeouts_wait_for_a_sample(pty_driver, timeout):
    driver, state = pty_driver
    timer = threading.Timer(0.1, lambda: os.write(state["master"], _ahrs(1)))
    timer.start()
    start = time.monotonic()
    sample = driver.wait_for_sample(timeout)
    timer.join()
    assert sample is not None and sample.seq == 1
    assert time.monotonic() - start >= 0.09


def test_sub_millisecond_timeout_rounds_up(pty_driver):
    driver, _ = pty_driver
    start = time.monotonic()
    assert driver.wait_for_sample(0.0005) is None
    assert time.monotonic() - start >= 0.0009


def test_config_property_cannot_change_the_running_configuration(pty_driver):
    driver, state = pty_driver
    driver.stop()
    driver.config.read_timeout_ms = -1
    assert driver.config.read_timeout_ms == 20
    driver.start()
    stopper = threading.Thread(target=driver.stop)
    stopper.start()
    stopper.join(1.0)
    hung = stopper.is_alive()
    os.write(state["master"], _ahrs(1))
    stopper.join(2.0)
    assert not hung
