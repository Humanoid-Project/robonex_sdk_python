import pytest

import robonex_sdk_py.robot.buses as buses


def test_bus_map_defaults_and_config_file(tmp_path, monkeypatch):
    from robonex_sdk_py.robot import buses
    from robonex_sdk_py.robot.joints import ALL_MOTORS, motor_ids_by_channel

    monkeypatch.setenv(buses.BUS_MAP_ENV, str(tmp_path / "missing.json"))
    buses.bus_map.cache_clear()
    assert buses.bus_map() == buses.DEFAULT_BUS_MAP
    assert motor_ids_by_channel(ALL_MOTORS) == {
        "can0": tuple(range(1, 7)),
        "can1": tuple(range(7, 13)),
        "can2": tuple(range(16, 21)),
        "can3": tuple(range(21, 26)),
        "can4": (26, 27),
    }

    path = tmp_path / "bus_map.json"
    path.write_text('{"head": "can0"}', encoding="utf-8")
    monkeypatch.setenv(buses.BUS_MAP_ENV, str(path))
    buses.bus_map.cache_clear()
    assert buses.channel_for_group("head") == "can0"
    assert buses.channel_for_group("left_leg") == "can0"
    assert motor_ids_by_channel(ALL_MOTORS)["can0"] == tuple(range(1, 7)) + (26, 27)

    path.write_text('{"tail": "can9"}', encoding="utf-8")
    buses.bus_map.cache_clear()
    with pytest.raises(ValueError):
        buses.bus_map()
    buses.bus_map.cache_clear()
    monkeypatch.delenv(buses.BUS_MAP_ENV)
    buses.bus_map.cache_clear()


@pytest.mark.parametrize("content", ["{", "[]", "5", "null", "\xff\xfe", '{"head": " "}', '{"head": ""}', '{"can0": "can0"}'])
def test_bus_map_errors_name_the_path(tmp_path, monkeypatch, content):
    path = tmp_path / "bus_map.json"
    path.write_bytes(content.encode("latin-1"))
    monkeypatch.setenv(buses.BUS_MAP_ENV, str(path))
    buses.bus_map.cache_clear()
    try:
        with pytest.raises(buses.BusMapError, match=str(path)):
            buses.bus_map()
    finally:
        buses.bus_map.cache_clear()


def test_bus_map_error_is_a_value_error():
    assert issubclass(buses.BusMapError, ValueError)


def test_bus_map_returns_a_copy(tmp_path, monkeypatch):
    from robonex_sdk_py.robot.joints import JOINT_BY_ID

    monkeypatch.setenv(buses.BUS_MAP_ENV, str(tmp_path / "missing.json"))
    buses.bus_map.cache_clear()
    try:
        mapping = buses.bus_map()
        mapping["left_leg"] = "can9"
        assert buses.bus_map()["left_leg"] == "can0"
        assert buses.channel_for_group("left_leg") == "can0"
        assert JOINT_BY_ID[1].channel == "can0"
        assert buses.bus_map() is not buses.bus_map()
    finally:
        buses.bus_map.cache_clear()


def test_can_bitrate_is_one_megabit():
    assert buses.CAN_BITRATE == 1000000
    assert isinstance(buses.CAN_BITRATE, int)
