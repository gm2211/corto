"""radio-commands: the boat routes each received command to the right controller."""
import pytest

import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.units.gps_coord import GPSCoord
from api.objects.units.percent import Percent
from comms.command_receiver import CommandReceiver
from telemetry.nav_params_recorder import NavParamsRecorder


class FakeRadio:
    def __init__(self):
        self.callback = None
        self.sent = []

    def register_callback(self, callback):
        self.callback = callback

    def send(self, message):
        self.sent.append(message)


class FakeController:
    def __init__(self):
        self.calls = []

    def set_sail_trim(self, percent):
        self.calls.append(("sail", percent))

    def set_rudder_position(self, percent):
        self.calls.append(("rudder", percent))

    def set_motor_throttle(self, throttle):
        self.calls.append(("throttle", throttle))


@pytest.fixture
def boat():
    radio, controller = FakeRadio(), FakeController()
    receiver = CommandReceiver.create_and_register(radio, controller, NavParamsRecorder())
    return radio, controller, receiver


@pytest.mark.parametrize("wire,call", [("S30", ("sail", Percent(30))), ("R70", ("rudder", Percent(70))),
                                       ("TR20", ("throttle", Percent(20)))])
def test_manual_commands_reach_the_controller(boat, wire, call):
    radio, controller, _ = boat
    radio.callback(wire)
    assert controller.calls == [call]


def test_set_destination_updates_the_destination(boat):
    radio, controller, receiver = boat
    radio.callback("D40.5,-73.25")
    assert receiver.get_cur_destination() == GPSCoord(40.5, -73.25)
    assert controller.calls == []


def test_telemetry_request_is_answered_with_the_recorded_nav_params(boat):
    radio, _, _ = boat
    radio.callback("T")
    assert radio.sent == ["0|0|0,0|0|0|0|0"]


@pytest.mark.parametrize("wire", ["R150", "S-3", "TR101", "D91,0", "Dnan,0", "X1", "", "S50.0"])
def test_malformed_commands_are_ignored_without_raising(boat, wire):
    radio, controller, receiver = boat
    radio.callback(wire)
    assert controller.calls == []
    assert radio.sent == []
    assert receiver.get_cur_destination() == GPSCoord(0, 0)
