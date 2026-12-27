# Telemetry Specification

## Purpose

Sensor readings feed the navigator and the telemetry reply. Most sensors are not wired yet, so this
capability fixes what each reports until they are, and how a wind angle is named as a point of sail.

## Requirements

### Requirement: Sensors report a defined reading before they are wired

Until its hardware is wired, the GPS locator SHALL report position (0, 0) and heading 0, the speed
over water sensor SHALL report 0 knots, and the wind direction estimate SHALL be the wind vane's
true-wind reading. None of them SHALL raise when read.

- Implementation: src/main/python/boat/telemetry/sensors/gps_locator.py
- Implementation: src/main/python/boat/telemetry/sensors/speed_over_water_sensor.py
- Implementation: src/main/python/boat/telemetry/sensors/wind_vane.py
- Implementation: src/main/python/boat/telemetry/sensors/__init__.py
- Implementation: src/main/python/boat/telemetry/wind_direction_estimator.py
- Caller: src/main/python/boat/navigation/navigator.py
- Test-source: src/test/python/test_sensors.py
- Formal: none (fixed placeholder readings, covered by tests that read each sensor)
- Verify: test test_placeholder_sensors_report_a_defined_reading
- Verify: test test_wind_direction_estimate_is_the_wind_vane_reading

#### Scenario: Counterexample, the speed sensor hid its own method

- **WHEN** `SpeedOverWaterSensor().cur_speed()` was called before the fix
- **THEN** it raised `TypeError`, because the constructor bound a `Knots` value to the method's name

### Requirement: A wind angle names one point of sail

`SailTrim.from_angle` SHALL classify the angle off the wind, the same on either tack, as close-hauled
below 45 degrees, close reach below 79, beam reach below 101, broad reach below 160 and running from
160 to 180. Fractional angles SHALL fall in the band that contains them.

| Angle off the wind | Point of sail |
| -----------------: | ------------- |
|          0 to < 45 | close-hauled  |
|         45 to < 79 | close reach   |
|        79 to < 101 | beam reach    |
|       101 to < 160 | broad reach   |
|         160 to 180 | running       |

- Implementation: src/main/python/api/objects/nav_params/sail_trim.py
- Test-source: src/test/python/test_sensors.py
- Formal: none (a five-band classifier, covered by tests at every band edge and every tenth of a degree for symmetry)
- Verify: test test_point_of_sail_from_wind_angle
- Verify: test test_point_of_sail_is_the_same_on_either_tack

#### Scenario: Counterexample, a fractional angle

- **WHEN** the angle was 44.5 degrees before the fix
- **THEN** it was classified as running, because 44.5 is not a member of `range(0, 45)`
