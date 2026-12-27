# Remote Specification

## Purpose

The transmitter reads three knobs, or keys on a laptop, and sends the boat commands it can parse.

## Requirements

### Requirement: The remote sends only commands the boat parses

Every rudder, sail and throttle command the remote sends, from the knobs or the keyboard, SHALL be a
well-formed radio command: an integer percent from 0 to 100 after its prefix. Knob voltages from 0 to
3.3 V SHALL map onto 0 to 100 %, clamped.

- Implementation: src/main/python/transmitter/boat_remote.py
- Implementation: src/main/python/transmitter/__init__.py
- Implementation: src/main/python/transmitter/run.sh
- Implementation: src/main/python/transmitter/setup.sh
- Dependency: src/main/python/lora/radio.py
- Dependency: src/main/python/lora/__init__.py
- Test-source: src/test/python/test_remote.py
- Formal: none (each send is one formatted message, covered by tests against the boat's parsers)
- Verify: test test_knob_readings_are_sent_as_integer_percents
- Verify: test test_keyboard_commands_send_parseable_commands

#### Scenario: Counterexample, a float percent

- **WHEN** the rudder knob read 1.65 V before the fix
- **THEN** the remote sent `R50.0`, which the boat's integer parser ignored

#### Scenario: Counterexample, a bare throttle

- **WHEN** a laptop user pressed `w` before the fix
- **THEN** the remote passed an int where a Percent was expected and crashed with AttributeError
