# Architecture Specification

## Purpose

Keep the steering decision and the wire format runnable on any machine, and keep the remote apart
from the boat.

## Requirements

### Requirement: Component boundaries hold

Every production Python file SHALL belong to exactly one component in `.ael/system.k`, and the
launch and setup scripts belong to the program they start. Navigation and telemetry SHALL NOT import
the controls, the command receiver or the radio. The wire format SHALL NOT import any boat, radio or
remote code. The remote SHALL NOT import boat code.

- Implementation: src/main/python/boat/run.sh
- Implementation: src/main/python/boat/setup.sh
- Implementation: src/__init__.py
- Implementation: src/main/__init__.py
- Implementation: src/main/python/__init__.py
- Implementation: src/main/python/utils/raspi-spi-reassign.py
- Implementation: .ael/system.k
- Test-source: src/test/python/test_component_boundaries.py
- Formal: ael .ael
- Verify: test test_component_boundaries_hold
- Verify: test test_component_boundaries_reject_a_forbidden_import

#### Scenario: Navigator drives a servo

- **WHEN** `navigator.py` imports `controls.servos_controller`
- **THEN** the architecture check fails with `arch/forbidden-dep`

### Requirement: Only hardware drivers touch the Raspberry Pi

Only `lora/radio.py`, `transmitter/boat_remote.py` and `boat/controls/servos_controller.py` SHALL
import the Raspberry Pi hardware libraries (`board`, `busio`, `digitalio`, `adafruit_*`, `RPi`,
`inventorhatmini`, `ioexpander`). Ruff's `TID251` banned-api rule in `pyproject.toml` enforces it.

- Implementation: pyproject.toml
- Implementation: src/main/python/lora/radio.py
- Implementation: src/main/python/lora/__init__.py
- Test-source: src/test/python/test_project_rules.py
- Formal: none (a static import rule, enforced by Ruff and checked by tests on both sides of it)
- Verify: test test_hardware_imports_outside_drivers_fail_the_lint
- Verify: test test_hardware_imports_in_drivers_pass_the_lint

#### Scenario: Hardware import in the navigator

- **WHEN** `navigator.py` imports `board`
- **THEN** `ruff check` fails with "Only hardware drivers touch the Raspberry Pi"
