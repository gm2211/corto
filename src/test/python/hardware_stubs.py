"""Stand-ins for the Raspberry Pi libraries, so the boat and remote modules import on any machine.

Import this module before any production module. Each stub is a MagicMock, so tests that need a
behaviour (a servo, the radio) pass their own fakes to the constructors instead of relying on these.
"""
import sys
from unittest.mock import MagicMock

HARDWARE_MODULES = (
    "board",
    "busio",
    "digitalio",
    "adafruit_rfm9x",
    "adafruit_ssd1306",
    "adafruit_ads1x15",
    "adafruit_ads1x15.ads1015",
    "adafruit_ads1x15.analog_in",
    "RPi",
    "RPi.GPIO",
    "inventorhatmini",
    "ioexpander",
    "ioexpander.common",
    "ioexpander.servo",
    "ioexpander.motor",
    "pyformance",
    "pyformance.meters",
)

for name in HARDWARE_MODULES:
    sys.modules.setdefault(name, MagicMock(name=name))
