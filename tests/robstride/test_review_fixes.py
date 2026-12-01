import warnings
from types import SimpleNamespace

import pytest

import robonex_sdk_py.robstride.motor as can_module
import robonex_sdk_py.robstride.protocol as protocol
from robonex_sdk_py.robstride.motor import FeedbackHub, Motor
from robonex_sdk_py.robstride.protocol import COMM_FEEDBACK, HOST_ID, build_arbitration_id, parse_arbitration_id


class _Bus:
    def __init__(self, replies=()):
        self.sent = []
        self.replies = list(replies)

    def send(self, message):
        self.sent.append(message)

    def recv(self, timeout=None):
        return self.replies.pop(0) if self.replies else None


@pytest.fixture
def bus(monkeypatch):
    monkeypatch.setattr(can_module, "python_can", SimpleNamespace(Message=lambda **fields: SimpleNamespace(**fields)))
    return _Bus()


def _feedback(motor_id, data, data16_high=0x01):
    return SimpleNamespace(arbitration_id=build_arbitration_id(COMM_FEEDBACK, (data16_high << 8) | motor_id, HOST_ID),
                           data=bytes(data), is_extended_id=True)


def test_active_report_frame_follows_the_manual(bus):
    motor = Motor(bus, 7, "rs02")
    motor.set_active_report(True)
    motor.set_active_report(False)
    on, off = bus.sent
    assert parse_arbitration_id(on.arbitration_id) == (0x18, HOST_ID, 7)
    assert bytes(on.data) == bytes.fromhex("0102030405060100")
    assert bytes(off.data) == bytes.fromhex("0102030405060000")


@pytest.mark.parametrize("motor_id", [0, 0xFF, 261, -1, 256])
def test_motor_id_must_fit_the_protocol(motor_id):
    with pytest.raises(ValueError):
        Motor(None, motor_id, "rs02")


def test_motor_id_bounds_are_accepted_and_spec_errors_come_first():
    assert Motor(None, 1, "rs02").motor_id == 1
    assert Motor(None, 0xFE, "rs02").motor_id == 0xFE
    with pytest.raises(KeyError):
        Motor(None, 0, "rs99")


def test_short_feedback_frame_is_not_routed():
    motor = Motor(None, 5, "rs02")
    hub = FeedbackHub(_Bus(), [motor])
    assert hub.route(_feedback(5, [0x80, 0, 0x80, 0, 0x80, 0, 0x01, 0x2C]), now=1.0) is motor
    assert hub.route(_feedback(5, [0xFF, 0xFF]), now=2.0) is None
    assert motor.last_feedback_time == 1.0


def test_wait_for_skips_a_short_frame():
    motor = Motor(None, 5, "rs02")
    bus = _Bus([_feedback(5, [0xFF, 0xFF]), _feedback(5, [0xFF, 0xFF, 0, 0, 0, 0, 0, 0])])
    position = FeedbackHub(bus, [motor]).wait_for(5, 0.2)
    assert position == pytest.approx(12.57)


def test_poll_feedback_skips_a_short_frame():
    bus = _Bus([_feedback(5, [0, 0, 0]), _feedback(5, [0xFF, 0xFF, 0, 0, 0, 0, 0, 0])])
    result = Motor(bus, 5, "rs02").poll_feedback(0.2)
    assert result is not None and result[1] == pytest.approx(12.57)
    bus.replies.append(_feedback(5, [0, 0, 0]))
    assert Motor(bus, 5, "rs02").poll_feedback(0.0) is None


def test_feedback_fault_decoder_reads_the_feedback_layout():
    assert protocol.decode_feedback_fault_bits(0x01) == ["Undervoltage"]
    assert protocol.decode_feedback_fault_bits(0x04) == ["Overtemperature"]
    assert protocol.decode_feedback_fault_bits(0x20) == ["Encoder not calibrated"]
    assert len(protocol.decode_feedback_fault_bits(0x3F)) == 6
    motor = Motor(None, 5, "rs02")
    motor.ingest_feedback(bytes(8), data16=0x0105, now=1.0)
    assert protocol.decode_feedback_fault_bits(motor.last_fault) == ["Undervoltage"]


def test_fault_status_decoder_and_deprecated_alias():
    assert protocol.decode_fault_status_bits(0x01, "rs02") == ["Overtemperature (>135C)"]
    assert protocol.decode_fault_status_bits(0x04) == ["Undervoltage (<12V)"]
    assert protocol.FAULT_BIT_NAMES is protocol.FAULT_STATUS_BIT_NAMES
    with pytest.warns(DeprecationWarning):
        assert protocol.decode_fault_bits(0x01, "rs02") == ["Overtemperature (>135C)"]
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        protocol.decode_fault_status_bits(0x3FF)
        protocol.decode_feedback_fault_bits(0x3F)
