# Steering Specification

## Purpose

The autopilot turns the boat toward its destination and trims the sail to the wind.

## Requirements

### Requirement: The rudder turns the shorter way to the destination

The navigator SHALL compute the initial great-circle bearing from the current position to the
destination, in [0, 360). It SHALL put the rudder hard left when the destination lies to port along
the shorter arc (heading minus bearing in (0, 180]), hard right when it lies to starboard (in
(-180, 0)) and centred when the boat is on course. A boat steered this way reaches any bearing by
turning at most half a circle and then holds it.

| Heading | Bearing | Rudder |
| ------: | ------: | ------ |
|      10 |     350 | left   |
|     350 |      10 | right  |
|      90 |      80 | left   |
|      80 |      90 | right  |
|       0 |       0 | centre |

- Implementation: src/main/python/boat/navigation/navigator.py
- Implementation: src/main/python/boat/navigation/__init__.py
- Implementation: src/main/python/api/objects/units/rudder_position.py
- Implementation: src/main/python/api/objects/nav_params/boat_attitude.py
- Dependency: src/main/python/boat/telemetry/sensors/gps_locator.py
- Test-source: src/test/python/test_steering.py
- Formal: quint formal/Steering.qnt turnsTheShortWay main=Steering backend=tlc
- Formal: quint formal/Steering.qnt turnsTheShortWay main=SteeringBefore expect=fails backend=tlc
- Formal: quint formal/Steering.qnt settlesOnBearing temporal main=Steering backend=tlc
- Formal: quint formal/Steering.qnt settlesOnBearing temporal main=SteeringBefore expect=fails backend=tlc
- Verify: test test_bearing_to_destination_matches_the_compass_direction
- Verify: test test_rudder_turns_the_shorter_way_for_every_heading_and_bearing
- Verify: test test_rudder_examples
- Verify: test test_rudder_left_and_right_mirror_around_center

#### Scenario: Destination just to starboard

- **WHEN** the boat heads 350 and the destination bears 10
- **THEN** the rudder goes right, a 20-degree turn

#### Scenario: Counterexample, the unsigned difference

- **WHEN** the navigator used the unsigned difference |heading - bearing|
- **THEN** it went left for every off-course heading, a 340-degree turn in the case above, and hard right when on course

### Requirement: The sail is trimmed to the angle of the wind

The navigator SHALL take the angle between the heading and the true wind, folded into [0, 180] so
port and starboard tack trim alike, clamp it to [45, 135] and map it linearly onto a sail trim from
100 % (sheeted in, close-hauled at 45 degrees or less) to 0 % (eased out at 135 degrees or more).
The trim SHALL always be a valid percent.

| Wind angle | Trim |
| ---------: | ---: |
|     0 to 45 | 100 |
|          90 |  50 |
|  135 to 180 |   0 |
|         -90 |  50 |

- Implementation: src/main/python/boat/navigation/navigator.py
- Implementation: src/main/python/utils/range_utils.py
- Implementation: src/main/python/utils/__init__.py
- Dependency: src/main/python/boat/telemetry/sensors/wind_vane.py
- Test-source: src/test/python/test_steering.py
- Formal: none (a clamped linear map, covered by tests over a grid of headings and winds)
- Verify: test test_sail_trim_follows_the_angle_to_the_wind
- Verify: test test_sail_trim_is_always_a_valid_percent
- Verify: test test_remap_is_linear_and_can_invert_a_range

#### Scenario: Beam reach

- **WHEN** the wind is 90 degrees off the bow on either side
- **THEN** the sail trim is 50 %
