"""telemetry: sensor readings and the point of sail, before the sensors are wired."""
import pytest

import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.nav_params.sail_trim import SailTrim
from api.objects.units.angle import Angle
from api.objects.units.gps_coord import GPSCoord
from api.objects.units.knots import Knots
from boat.telemetry.wind_direction_estimator import WindDirectionEstimator
from telemetry.sensors.gps_locator import GPSLocator
from telemetry.sensors.speed_over_water_sensor import SpeedOverWaterSensor


def test_placeholder_sensors_report_a_defined_reading():
    gps = GPSLocator()
    assert gps.cur_location() == GPSCoord(0, 0)
    assert gps.cur_heading() == Angle(0.0)
    assert SpeedOverWaterSensor().cur_speed() == Knots(0)


def test_wind_direction_estimate_is_the_wind_vane_reading():
    class Vane:
        def get_true_wind(self):
            return Angle(225.0)

    assert WindDirectionEstimator(Vane(), GPSLocator(), SpeedOverWaterSensor()).get_wind_direction() == Angle(225.0)


@pytest.mark.parametrize("degrees,point", [
    (0, SailTrim.CLOSE_HAULED), (44, SailTrim.CLOSE_HAULED), (44.5, SailTrim.CLOSE_HAULED),
    (45, SailTrim.CLOSE_REACH), (78.9, SailTrim.CLOSE_REACH), (79, SailTrim.BEAM_REACH), (90, SailTrim.BEAM_REACH),
    (100.5, SailTrim.BEAM_REACH), (101, SailTrim.BROAD_REACH), (159.9, SailTrim.BROAD_REACH),
    (160, SailTrim.RUNNING), (180, SailTrim.RUNNING), (200, SailTrim.RUNNING), (270, SailTrim.BEAM_REACH),
    (300, SailTrim.CLOSE_REACH), (350.5, SailTrim.CLOSE_HAULED),
])
def test_point_of_sail_from_wind_angle(degrees, point):
    assert SailTrim.from_angle(Angle(degrees)) == point


def test_point_of_sail_is_the_same_on_either_tack():
    for tenth in range(0, 1800):
        degrees = tenth / 10
        assert SailTrim.from_angle(Angle(degrees)) == SailTrim.from_angle(Angle(360 - degrees))
