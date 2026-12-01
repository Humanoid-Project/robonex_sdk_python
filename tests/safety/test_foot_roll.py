import itertools
import math
import struct
import warnings

import numpy as np
import pytest

from robonex_sdk_py.robot.robots import get_robot
from robonex_sdk_py.safety.foot_roll import (
    _clip_foot_roll_numpy,
    _clip_foot_roll_scalar,
    _clip_foot_roll_unchecked,
    clip_foot_roll,
    foot_roll,
)
from robonex_sdk_py.safety.limits import joint_limit_for

NAN, INF = float("nan"), float("inf")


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


def _roll_matches(*args):
    return _outcome(_clip_foot_roll_unchecked, *args) == _outcome(_clip_foot_roll_numpy, *(args if len(args) == 7 else (*args, 8)))


ROLL = get_robot().foot_roll


def _ankle_bounds(margin=0.01):
    bounds = []
    for upper_id, lower_id, sign in ROLL.pairs:
        pair = []
        for motor_id in (upper_id, lower_id):
            low, high = (sign * value for value in joint_limit_for(motor_id, margin))
            pair.append((min(low, high), max(low, high)))
        bounds.append(tuple(pair))
    return bounds


def test_foot_roll_fast_path_is_bit_identical_on_the_ankle_ranges():
    rng = np.random.default_rng(3)
    bounds = _ankle_bounds()
    taken = 0
    for index in range(20000):
        upper_range, lower_range = bounds[index & 1]
        width = 3.0 if index % 3 == 0 else 1.0
        upper = float(rng.uniform(upper_range[0] * width - 0.05, upper_range[1] * width + 0.05))
        lower = float(rng.uniform(lower_range[0] * width - 0.05, lower_range[1] * width + 0.05))
        if index % 2:
            upper, lower = np.float64(upper), np.float64(lower)
        if index % 5 == 0:
            upper_range, lower_range = list(upper_range), list(lower_range)
        args = (upper, lower, upper_range, lower_range, ROLL.coeffs, ROLL.limit)
        assert _roll_matches(*args), args
        taken += _clip_foot_roll_scalar(*args, 8) is not None
    assert taken == 20000


def test_foot_roll_fast_path_handles_special_values_like_numpy():
    upper_range, lower_range = (-0.269253, 0.862665), (-0.862665, 0.513599)
    special = [
        0.0, -0.0, 5e-324, -5e-324, 1e-300, 1e150, -1e150, 1e300, 1.7976931348623157e308, NAN, INF, -INF,
        upper_range[0], upper_range[1], math.nextafter(upper_range[1], 9.0), math.nextafter(upper_range[1], -9.0),
        lower_range[0], lower_range[1], 0.24, -0.23,
    ]
    steep = (0.0, 0.0, 0.0, 1e200, 0.0, 1e-200)
    for upper, lower in itertools.product(special, repeat=2):
        for cast in (float, np.float64):
            assert _roll_matches(cast(upper), cast(lower), upper_range, lower_range, ROLL.coeffs, ROLL.limit)
            assert _roll_matches(cast(upper), cast(lower), (0.0, 1.0), (-1.0, -0.0), ROLL.coeffs, ROLL.limit)
            assert _roll_matches(cast(upper), cast(lower), (-1.0, 1.0), (-1.0, 1.0), steep, 0.1)
            assert _roll_matches(cast(upper), cast(lower), (-1.0, 1.0), (-1.0, 1.0), (0.0, -0.5, -0.5, 0.1, 0.0, 0.1), 0.2)
    for value in special:
        assert _roll_matches(0.3, 0.1, (value, 1.0), lower_range, ROLL.coeffs, ROLL.limit)
        assert _roll_matches(0.3, 0.1, upper_range, (-1.0, value), ROLL.coeffs, ROLL.limit)
        assert _roll_matches(0.3, 0.1, upper_range, lower_range, ROLL.coeffs, value)
        assert _roll_matches(0.3, 0.1, upper_range, lower_range, (ROLL.coeffs[0], value, *ROLL.coeffs[2:]), ROLL.limit)


def test_foot_roll_on_the_limit_is_bit_identical():
    rng = np.random.default_rng(5)
    upper_range, lower_range = (-0.269253, 0.862665), (-0.862665, 0.513599)
    for _ in range(5000):
        upper, lower = float(rng.uniform(*upper_range)), float(rng.uniform(*lower_range))
        limit = abs(foot_roll(upper, lower, ROLL.coeffs))
        assert _roll_matches(upper, lower, upper_range, lower_range, ROLL.coeffs, limit)
        assert _roll_matches(upper, lower, upper_range, lower_range, ROLL.coeffs, math.nextafter(limit, 0.0))


def test_foot_roll_leaves_other_input_kinds_to_numpy():
    upper_range, lower_range = (-0.269253, 0.862665), (-0.862665, 0.513599)
    kinds = [1, True, np.float32(0.3), np.int64(1), np.array(0.3), np.array([0.3]), np.array([0.3, -0.2]), [0.3], "0.3", None]
    for kind in kinds:
        for args in (
            (kind, 0.1, upper_range, lower_range, ROLL.coeffs, ROLL.limit),
            (0.9, kind, upper_range, lower_range, ROLL.coeffs, ROLL.limit),
            (0.9, 0.9, upper_range, lower_range, ROLL.coeffs, kind),
        ):
            assert _clip_foot_roll_scalar(*args, 8) is None, args
            assert _roll_matches(*args), args
    for ranges in (np.array(upper_range), [0.1], (*upper_range, 1.0), (np.float32(-0.2), 0.8), (1, 2), "ab", None):
        assert _clip_foot_roll_scalar(0.9, -0.9, ranges, lower_range, ROLL.coeffs, ROLL.limit, 8) is None
        assert _roll_matches(0.9, -0.9, ranges, lower_range, ROLL.coeffs, ROLL.limit)
        assert _roll_matches(0.9, -0.9, upper_range, ranges, ROLL.coeffs, ROLL.limit)
    for coeffs in (np.array(ROLL.coeffs), ROLL.coeffs[:5], (*ROLL.coeffs, 1.0), (0, 1, 1, 0, 0, 0), None):
        assert _clip_foot_roll_scalar(0.9, 0.9, upper_range, lower_range, coeffs, ROLL.limit, 8) is None
        assert _roll_matches(0.9, 0.9, upper_range, lower_range, coeffs, ROLL.limit)
    for iterations in (0, -1, 2.0, np.int64(3), True, None, "8"):
        assert _clip_foot_roll_scalar(0.9, 0.9, upper_range, lower_range, ROLL.coeffs, ROLL.limit, iterations) is None
        assert _roll_matches(0.9, 0.9, upper_range, lower_range, ROLL.coeffs, ROLL.limit, iterations)


def test_foot_roll_keeps_the_numpy_error_state():
    args = (1e-200, 0.1, (-1.0, 1.0), (-1.0, 1.0), ROLL.coeffs, ROLL.limit)
    with np.errstate(under="raise"):
        assert _clip_foot_roll_scalar(*args, 8) is None
        with pytest.raises(FloatingPointError):
            clip_foot_roll(*args)
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        for upper, lower in ((1e300, 1e300), (0.3, 0.1)):
            wide = (upper, lower, (-1e308, 1e308), (-1e308, 1e308), (0.0, 0.5, 0.5, 1e200, 0.1, 1e200), 0.2)
            assert _roll_matches(*wide)
    assert _clip_foot_roll_scalar(*args, 8) is not None


def test_foot_roll_fast_path_is_bit_identical_for_any_coefficients():
    rng = np.random.default_rng(4)
    zeros = (0.0, -0.0)
    for index in range(20000):
        coeffs = tuple(float(value) for value in rng.uniform(-1.0, 1.0, 6))
        limit = float(rng.choice([0.05, 0.2, 1.0, -0.1]))
        upper_range = tuple(sorted(float(value) for value in rng.uniform(-2.0, 2.0, 2)))
        lower_range = tuple(float(value) for value in rng.uniform(-2.0, 2.0, 2))
        upper, lower = (float(value) for value in rng.uniform(-3.0, 3.0, 2))
        if index % 4 == 0:
            upper = zeros[index // 4 % 2]
        if index % 6 == 0:
            lower = zeros[index // 6 % 2]
        args = (upper, lower, upper_range, lower_range, coeffs, limit, int(rng.integers(0, 12)))
        assert _roll_matches(*args), args


def test_clip_rejects_non_finite_input_and_bad_limit_or_iterations():
    upper_range, lower_range = (-0.269253, 0.862665), (-0.862665, 0.513599)
    good = (0.45, 0.45, upper_range, lower_range, ROLL.coeffs, ROLL.limit)
    for index, bad in ((0, NAN), (1, INF), (0, -INF), (0, np.float64(NAN)), (0, np.array([0.1, NAN])),
                       (2, (NAN, 0.8)), (3, [-0.8, INF]), (4, (*ROLL.coeffs[:5], NAN)), (5, NAN), (5, INF)):
        args = list(good)
        args[index] = bad
        with pytest.raises(ValueError):
            clip_foot_roll(*args)
    for limit in (0.0, -0.0, -0.1, np.float64(-1.0)):
        with pytest.raises(ValueError):
            clip_foot_roll(*good[:5], limit)
    for iterations in (0, -1):
        with pytest.raises(ValueError):
            clip_foot_roll(*good, iterations)
    upper, lower = clip_foot_roll(*good, 1)
    assert math.isfinite(upper) and math.isfinite(lower)
    upper, lower = clip_foot_roll(np.array([0.45, 0.1]), np.array([0.45, 0.1]), upper_range, lower_range,
                                  ROLL.coeffs, ROLL.limit)
    assert upper.shape == (2,) and np.all(np.isfinite(upper)) and np.all(np.isfinite(lower))


def test_clip_far_outside_the_ranges_lands_inside_the_limit():
    upper, lower = clip_foot_roll(5.0, 5.0, (-0.646244, 0.496145), (-0.583412, 0.462984), ROLL.coeffs, ROLL.limit)
    assert abs(foot_roll(upper, lower, ROLL.coeffs)) <= ROLL.limit
