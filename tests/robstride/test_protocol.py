import itertools
import struct
import warnings

import numpy as np

import robonex_sdk_py.robstride.protocol as protocol
from robonex_sdk_py.robot.joints import ALL_MOTORS
from robonex_sdk_py.robstride.protocol import (
    COMM_ENABLE,
    COMM_FEEDBACK,
    COMM_OPERATION,
    COMM_PARAMETER_READ,
    COMM_PARAMETER_WRITE,
    COMM_SAVE,
    COMM_SET_ZERO,
    COMM_STOP,
    FAULT_BIT_NAMES,
    FAULT_STATUS_INDEX,
    HOST_ID,
    MECHANICAL_POSITION_INDEX,
    RUN_MODE_INDEX,
    RUN_MODE_OPERATION,
    ZERO_STATUS_INDEX,
    build_arbitration_id,
    clamp,
    decode_fault_bits,
    float_to_uint,
    parse_arbitration_id,
)

NAN, INF = float("nan"), float("inf")


def test_arbitration_id_round_trip():
    arbitration_id = build_arbitration_id(0x12, 0xFDEE, 7)
    assert parse_arbitration_id(arbitration_id) == (0x12, 0xFDEE, 7)


def test_protocol_constants_match_the_robstride_manual():
    assert HOST_ID == 0xFD
    assert (COMM_OPERATION, COMM_FEEDBACK, COMM_ENABLE, COMM_STOP) == (0x01, 0x02, 0x03, 0x04)
    assert (COMM_SET_ZERO, COMM_PARAMETER_READ, COMM_PARAMETER_WRITE, COMM_SAVE) == (0x06, 0x11, 0x12, 0x16)
    assert (RUN_MODE_INDEX, RUN_MODE_OPERATION) == (0x7005, 0)
    assert (MECHANICAL_POSITION_INDEX, ZERO_STATUS_INDEX, FAULT_STATUS_INDEX) == (0x7019, 0x7029, 0x3022)


def test_fault_status_register_bits_follow_the_manual():
    assert "overtemperature" in FAULT_BIT_NAMES[0].lower()
    assert "driver" in FAULT_BIT_NAMES[1].lower()
    assert "undervoltage" in FAULT_BIT_NAMES[2].lower()
    assert "overvoltage" in FAULT_BIT_NAMES[3].lower()
    assert "calibrat" in FAULT_BIT_NAMES[7].lower()
    assert "stall" in FAULT_BIT_NAMES[14].lower()


def test_decode_fault_bits_reads_single_bits():
    assert decode_fault_bits(0) == []
    assert decode_fault_bits(1 << 2) == [FAULT_BIT_NAMES[2]]
    assert set(decode_fault_bits((1 << 2) | (1 << 14))) == {FAULT_BIT_NAMES[2], FAULT_BIT_NAMES[14]}


def test_overtemp_labels_follow_the_manuals():
    assert protocol.decode_fault_bits(1, "rs02") == ["Overtemperature (>135C)"]
    assert protocol.decode_fault_bits(1, "rs05") == ["Overtemperature (>135C)"]
    assert protocol.decode_fault_bits(1, "rs03") == ["Overtemperature (>145C)"]
    assert {spec.motor_model for spec in ALL_MOTORS} <= set(protocol.OVERTEMP_FAULT_C)
    assert "135C" in protocol.decode_fault_bits(1)[0] and "145C" in protocol.decode_fault_bits(1)[0]
    assert protocol.decode_fault_bits(1 << 14, "rs02") == ["Stall overload"]


def _bits(value):
    if isinstance(value, np.ndarray):
        return ("ndarray", value.dtype.str, value.shape, value.tobytes())
    if isinstance(value, np.generic):
        return (type(value).__name__, value.tobytes())
    if isinstance(value, float):
        return ("float", struct.pack("<d", value))
    if isinstance(value, (tuple, list)):
        return (type(value).__name__, tuple(_bits(item) for item in value))
    return (type(value).__name__, repr(value))


def _outcome(function, *args):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return ("ok", _bits(function(*args)))
        except Exception as error:
            return ("error", type(error).__name__)


def _reference_clamp(value, lower, upper):
    bounded = min(upper, value)
    if value != value or value == INF or value == -INF:
        raise ValueError
    return max(lower, bounded)


def _reference_float_to_uint(value, lower, upper, bits):
    value = _reference_clamp(value, lower, upper)
    return int((value - lower) / (upper - lower) * ((1 << bits) - 1))


def test_clamp_and_float_to_uint_match_the_min_max_form():
    values = [
        0.0, -0.0, 0.3, -12.57, 12.57, 13.0, -99.0, 1e300, NAN, INF, -INF, 1, -3, True, np.float32(0.3),
        np.float64(-0.7), np.int64(2), np.array(0.4), np.array([0.4]), np.array([0.1, 0.2]), "a", None,
    ]
    lowers = [-12.57, 0.0, 5, np.float32(-1.0), 2.0, NAN]
    uppers = [12.57, 500.0, 0.0, -3.0, np.float64(1.5), NAN]
    for value, lower, upper in itertools.product(values, lowers, uppers):
        assert _outcome(clamp, value, lower, upper) == _outcome(_reference_clamp, value, lower, upper)
        for bits in (16, 8, 1):
            assert _outcome(float_to_uint, value, lower, upper, bits) == _outcome(
                _reference_float_to_uint, value, lower, upper, bits
            )
    rng = np.random.default_rng(8)
    for value in rng.uniform(-15.0, 15.0, 20000):
        assert float_to_uint(value, -12.57, 12.57, 16) == _reference_float_to_uint(value, -12.57, 12.57, 16)
        assert float_to_uint(float(value), -12.57, 12.57, 16) == _reference_float_to_uint(float(value), -12.57, 12.57, 16)
