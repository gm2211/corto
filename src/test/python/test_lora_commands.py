"""radio-commands: the LoRa wire format between the remote and the boat."""
import pytest

import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.commands.send_telemetry import SendTelemetry
from api.objects.commands.set_destination import SetDestination
from api.objects.commands.set_sail import SetSail
from api.objects.commands.set_throttle import SetThrottle
from api.objects.commands.turn_rudder import TurnRudder
from api.objects.units.gps_coord import GPSCoord
from api.objects.units.percent import Percent

PERCENT_COMMANDS = [(SetSail, "percent", "S"), (TurnRudder, "percent", "R"), (SetThrottle, "throttle", "TR")]


@pytest.mark.parametrize("command,field,prefix", PERCENT_COMMANDS)
@pytest.mark.parametrize("value", [0, 1, 50, 99, 100])
def test_percent_commands_round_trip(command, field, prefix, value):
    wire = command(Percent(value)).serialize_for_lora()
    assert wire == f"{prefix}{value}"
    assert command.can_parse_lora_data(wire)
    assert getattr(command.deserialize_from_lora(wire), field) == Percent(value)


def test_send_telemetry_is_a_bare_t():
    assert SendTelemetry.serialize_for_lora() == "T"
    assert SendTelemetry.can_parse_lora_data("T")
    assert not SendTelemetry.can_parse_lora_data("TR50")


@pytest.mark.parametrize("lat,lon", [(0.0, 0.0), (40.7, -74.0), (-90.0, 180.0), (90.0, -180.0), (45.123456, 9.5)])
def test_set_destination_round_trips(lat, lon):
    wire = SetDestination(GPSCoord(lat, lon)).serialize_for_lora()
    assert SetDestination.can_parse_lora_data(wire)
    assert SetDestination.deserialize_from_lora(wire).destination == GPSCoord(lat, lon)


@pytest.mark.parametrize("command,_field,prefix", PERCENT_COMMANDS)
@pytest.mark.parametrize("payload", ["101", "150", "-1", "", "abc", "50.0", "5o"])
def test_malformed_percent_commands_are_rejected(command, _field, prefix, payload):
    wire = f"{prefix}{payload}"
    assert not command.can_parse_lora_data(wire)
    with pytest.raises(ValueError):
        command.deserialize_from_lora(wire)


@pytest.mark.parametrize("payload", ["91,0", "0,181", "-90.5,0", "nan,0", "inf,1", "1", "1,2,3", "a,b", ""])
def test_malformed_destinations_are_rejected(payload):
    assert not SetDestination.can_parse_lora_data(f"D{payload}")
    with pytest.raises(ValueError):
        GPSCoord.deserialize_from_lora(payload)


@pytest.mark.parametrize("wire,expected", [("S40", SetSail), ("R40", TurnRudder), ("TR40", SetThrottle),
                                           ("T", SendTelemetry), ("D1.5,2.5", SetDestination)])
def test_every_command_prefix_is_claimed_by_exactly_one_command(wire, expected):
    parsers = [SetSail, TurnRudder, SetThrottle, SendTelemetry, SetDestination]
    assert [p for p in parsers if p.can_parse_lora_data(wire)] == [expected]


@pytest.mark.parametrize("value", [-1, 101, 1000])
def test_percent_rejects_values_outside_0_to_100(value):
    with pytest.raises(AssertionError):
        Percent(value)
