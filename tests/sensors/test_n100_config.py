import sys

import pytest

from robonex_sdk_py.sensors import n100_config
from robonex_sdk_py.sensors.imu import DEFAULT_IMU_BAUDRATE, DEFAULT_IMU_PORT


def _parse(monkeypatch, *argv):
    monkeypatch.setattr(sys, "argv", ["n100_config", *argv])
    return n100_config.parse_args()


def test_defaults_match_the_imu_settings(monkeypatch):
    args = _parse(monkeypatch)
    assert (args.port, args.baud) == (DEFAULT_IMU_PORT, DEFAULT_IMU_BAUDRATE)
    assert args.rate == [] and not args.save and args.verify == 0.0


def test_rates_are_parsed_as_hex_message_and_hz(monkeypatch):
    args = _parse(monkeypatch, "--rate", "40", "400", "--rate", "41", "200", "--save")
    assert args.rate == [(0x40, 400), (0x41, 200)] and args.save


@pytest.mark.parametrize("argv", [
    ("--rate", "40", "401"),
    ("--rate", "41", "201"),
    ("--rate", "42", "100"),
    ("--rate", "zz", "100"),
    ("--rate", "40", "0"),
    ("--verify", "-1"),
    ("--baud", "9600"),
])
def test_bad_arguments_are_refused(monkeypatch, argv):
    with pytest.raises(SystemExit):
        _parse(monkeypatch, *argv)
