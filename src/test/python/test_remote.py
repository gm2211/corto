"""remote: the transmitter sends commands the boat can parse."""
from unittest.mock import MagicMock

import pytest

import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.commands.set_sail import SetSail
from api.objects.commands.set_throttle import SetThrottle
from api.objects.commands.turn_rudder import TurnRudder
from transmitter.boat_remote import BoatRemote


class Knob:
    def __init__(self, voltage):
        self.voltage = voltage


def remote():
    r = BoatRemote.__new__(BoatRemote)
    r.radio = MagicMock()
    r.from_laptop = True
    return r


def sent(r):
    return [c.args[0] for c in r.radio.send.call_args_list]


@pytest.mark.parametrize("voltage", [0.0, 0.5, 1.65, 2.2, 3.3, 3.6])
def test_knob_readings_are_sent_as_integer_percents(voltage):
    r = remote()
    r.rudder_knob, r.sail_knob, r.speed_knob = Knob(voltage), Knob(0.0), Knob(0.0)
    r._BoatRemote__read_knobs(-1, 0, 0)
    [wire] = sent(r)
    assert TurnRudder.can_parse_lora_data(wire), wire


@pytest.mark.parametrize("key,parser", [("l", TurnRudder), ("r", TurnRudder), ("u", SetSail), ("d", SetSail),
                                        ("w", SetThrottle), ("s", SetThrottle)])
def test_keyboard_commands_send_parseable_commands(monkeypatch, key, parser):
    r = remote()
    monkeypatch.setattr("builtins.input", lambda _prompt: key)
    r._BoatRemote__prompt_command(50, 50, 50)
    [wire] = sent(r)
    assert parser.can_parse_lora_data(wire), wire
