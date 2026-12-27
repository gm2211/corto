# Radio Commands Specification

## Purpose

The remote and the boat talk over LoRa in short text commands. This capability fixes the wire format
and what the boat does with each command, including malformed ones.

## Requirements

### Requirement: Commands round-trip over LoRa

Each command SHALL serialize to its prefix followed by its payload and SHALL parse back to the same
value: `S<0-100>` sets the sail trim, `R<0-100>` turns the rudder, `TR<0-100>` sets the throttle,
`T` requests telemetry and `D<lat>,<lon>` sets the destination. Exactly one command SHALL claim any
well-formed message.

| Message      | Command        | Value          |
| ------------ | -------------- | -------------- |
| `S40`        | SetSail        | 40 %           |
| `R40`        | TurnRudder     | 40 %           |
| `TR40`       | SetThrottle    | 40 %           |
| `T`          | SendTelemetry  | none           |
| `D1.5,2.5`   | SetDestination | 1.5 N, 2.5 E   |

- Implementation: src/main/python/api/objects/commands/set_sail.py
- Implementation: src/main/python/api/objects/commands/turn_rudder.py
- Implementation: src/main/python/api/objects/commands/set_throttle.py
- Implementation: src/main/python/api/objects/commands/send_telemetry.py
- Implementation: src/main/python/api/objects/commands/set_destination.py
- Implementation: src/main/python/api/objects/units/gps_coord.py
- Implementation: src/main/python/api/objects/units/percent.py
- Implementation: src/main/python/api/objects/commands/__init__.py
- Implementation: src/main/python/api/objects/units/__init__.py
- Implementation: src/main/python/api/objects/__init__.py
- Implementation: src/main/python/api/__init__.py
- Test-source: src/test/python/test_lora_commands.py
- Formal: none (finite text format, covered by round-trip tests over every command and boundary value)
- Verify: test test_percent_commands_round_trip
- Verify: test test_send_telemetry_is_a_bare_t
- Verify: test test_set_destination_round_trips
- Verify: test test_every_command_prefix_is_claimed_by_exactly_one_command

#### Scenario: A destination survives the trip

- **WHEN** the remote sends `SetDestination(40.7, -74.0)`
- **THEN** the boat parses `D40.7,-74.0` back to latitude 40.7 and longitude -74.0

#### Scenario: Counterexample, a destination that never parsed

- **WHEN** the boat received `D40.7,-74.0` before the fix
- **THEN** it rejected it, because the parser compared the text `"40.7"` with `range(-90, 91)`

### Requirement: Malformed commands are rejected

A command whose payload is not an integer from 0 to 100, or a destination that is not two finite
numbers with latitude in [-90, 90] and longitude in [-180, 180], SHALL NOT parse: `can_parse_lora_data`
SHALL return false and `deserialize_from_lora` SHALL raise `ValueError`. `Percent` SHALL refuse values
outside 0 to 100.

- Implementation: src/main/python/api/objects/commands/set_sail.py
- Implementation: src/main/python/api/objects/commands/turn_rudder.py
- Implementation: src/main/python/api/objects/commands/set_throttle.py
- Implementation: src/main/python/api/objects/commands/set_destination.py
- Implementation: src/main/python/api/objects/units/gps_coord.py
- Implementation: src/main/python/api/objects/units/percent.py
- Test-source: src/test/python/test_lora_commands.py
- Formal: none (input validation of a finite format, covered by tests over each boundary)
- Verify: test test_malformed_percent_commands_are_rejected
- Verify: test test_malformed_destinations_are_rejected
- Verify: test test_percent_rejects_values_outside_0_to_100

#### Scenario: Out-of-range rudder

- **WHEN** the boat receives `R150`
- **THEN** no command parses it

### Requirement: The boat routes each command to its controller

On receiving a command the boat SHALL apply it once: a sail, rudder or throttle command to the
attitude controller, a destination to the navigator's target and a telemetry request with one reply
carrying the recorded navigation parameters. A malformed or unknown message SHALL change nothing,
send nothing and SHALL NOT raise inside the radio callback.

- Implementation: src/main/python/boat/comms/command_receiver.py
- Implementation: src/main/python/boat/comms/__init__.py
- Implementation: src/main/python/boat/telemetry/nav_params_recorder.py
- Implementation: src/main/python/boat/telemetry/__init__.py
- Caller: src/main/python/boat/corto.py
- Dependency: src/main/python/lora/radio.py
- Test-source: src/test/python/test_command_dispatch.py
- Formal: none (one dispatch per message with no state between messages, covered by tests)
- Verify: test test_manual_commands_reach_the_controller
- Verify: test test_set_destination_updates_the_destination
- Verify: test test_telemetry_request_is_answered_with_the_recorded_nav_params
- Verify: test test_malformed_commands_are_ignored_without_raising

#### Scenario: Out-of-range rudder does not crash the boat

- **WHEN** the boat receives `R150`
- **THEN** the rudder does not move and the radio callback returns normally
- **AND** before the fix `Percent(150)` raised `AssertionError` inside the callback

### Requirement: Telemetry is one pipe-separated line

The telemetry reply SHALL be seven fields separated by `|`, in this order: heading in degrees,
rudder percent, position as `lat,lon`, throttle percent, speed over water in knots, true wind angle in
degrees and sail trim percent.

- Implementation: src/main/python/api/objects/nav_params/nav_params.py
- Implementation: src/main/python/api/objects/nav_params/__init__.py
- Implementation: src/main/python/api/objects/units/angle.py
- Implementation: src/main/python/api/objects/units/speed.py
- Implementation: src/main/python/api/objects/units/knots.py
- Test-source: src/test/python/test_telemetry_format.py
- Formal: none (fixed text layout, covered by a test of every field)
- Verify: test test_nav_params_serialize_in_field_order

#### Scenario: Recorded parameters

- **WHEN** the heading is 12.5, rudder 40, position (1.5, -2.25), throttle 30, speed 3.0, wind 270 and trim 60
- **THEN** the reply is `12.5|40|1.5,-2.25|30|3.0|270|60`
