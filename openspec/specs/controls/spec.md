# Controls Specification

## Purpose

The controls turn a boat attitude into servo and motor positions without exceeding the boat's
physical limits.

## Requirements

### Requirement: Each new attitude moves the servos once

The boat SHALL apply an attitude by setting the rudder servo and then the sail servo, and SHALL
record both. An attitude equal to the last one applied SHALL NOT move the servos again, whether it
comes from the control loop or the attitude controller.

- Implementation: src/main/python/boat/controls/boat_attitude_controller.py
- Implementation: src/main/python/boat/controls/__init__.py
- Implementation: src/main/python/boat/corto.py
- Implementation: src/main/python/boat/__init__.py
- Implementation: src/main/python/api/objects/nav_params/boat_attitude.py
- Test-source: src/test/python/test_attitude_control.py
- Formal: none (a single last-value comparison, covered by tests of both callers)
- Verify: test test_attitude_drives_rudder_then_sail
- Verify: test test_an_unchanged_attitude_does_not_move_the_servos
- Verify: test test_corto_applies_a_new_attitude_once
- Verify: test test_attitude_equality_compares_rudder_and_sail

#### Scenario: Repeated attitude

- **WHEN** the navigator returns the same attitude on two loops
- **THEN** the servos move on the first loop only

### Requirement: Servos and motor stay within the calibrated limits

The sail servo SHALL map 0 to 100 % onto -60 to 45 and the rudder servo onto -45 to 45, the
calibrated travel of this hull, and 50 % SHALL return a servo to its zero position (-4 for the sail,
1 for the rudder). A throttle of 0 SHALL disable the motor; any other throttle SHALL map linearly onto
a duty cycle from 0.06 to 0.12. The rudder's left and right SHALL mirror around the centre.

- Implementation: src/main/python/boat/controls/servos_controller.py
- Implementation: src/main/python/api/objects/units/rudder_position.py
- Implementation: src/main/python/utils/range_utils.py
- Test-source: src/test/python/test_attitude_control.py
- Formal: none (fixed linear maps onto hardware ranges, covered by tests at each limit)
- Verify: test test_servo_percent_maps_onto_the_calibrated_range
- Verify: test test_fifty_percent_returns_the_servo_to_its_zero_position
- Verify: test test_zero_throttle_disables_the_motor
- Verify: test test_throttle_maps_onto_the_motor_duty_cycle

#### Scenario: Full throttle

- **WHEN** the throttle is 100 %
- **THEN** the motor duty cycle is 0.12 and never above it
