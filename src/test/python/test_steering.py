"""steering: the navigator turns toward the destination and trims the sail to the wind."""
import itertools
import math

import pytest

import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.nav_params.boat_attitude import BoatAttitude
from api.objects.units.angle import Angle
from api.objects.units.gps_coord import GPSCoord
from api.objects.units.percent import Percent
from api.objects.units.rudder_position import RudderPosition
from navigation.navigator import Navigator
from telemetry.nav_params_recorder import NavParamsRecorder
from utils.range_utils import remap

LEFT = RudderPosition.left(Percent(100))
RIGHT = RudderPosition.right(Percent(100))
CENTER = RudderPosition.center()


class FixedWind:
    def __init__(self, degrees):
        self.degrees = degrees

    def get_true_wind(self):
        return Angle(self.degrees)


class FixedLocator:
    def __init__(self, position):
        self.position = position

    def cur_location(self):
        return self.position


def navigator(heading=0.0, wind=90.0, position=GPSCoord(0.0, 0.0)):
    recorder = NavParamsRecorder()
    recorder.cur_nav_params = recorder.cur_nav_params._replace(heading=Angle(heading))
    return Navigator(FixedWind(wind), FixedLocator(position), recorder)


# Destinations about 1.1 km from (0, 0) at each integer bearing, in the near-flat region where the
# great-circle initial bearing equals the plane bearing to well under a degree.
def destination_at(bearing_degrees):
    r = math.radians(bearing_degrees)
    return GPSCoord(0.01 * math.cos(r), 0.01 * math.sin(r))


def shorter_turn(heading, bearing):
    """Reference: +1 for a turn to port (left), -1 to starboard (right), 0 when on course."""
    diff = (heading - bearing) % 360
    if diff == 0:
        return 0
    return 1 if diff <= 180 else -1


@pytest.mark.parametrize("bearing", [0, 45, 90, 135, 180, 225, 270, 315])
def test_bearing_to_destination_matches_the_compass_direction(bearing):
    nav = navigator()
    computed = nav._Navigator__bearing_to(GPSCoord(0.0, 0.0), destination_at(bearing)).degrees
    assert 0 <= computed < 360
    assert min(abs(computed - bearing), 360 - abs(computed - bearing)) < 1e-6


def test_rudder_turns_the_shorter_way_for_every_heading_and_bearing():
    """Every 5-degree heading against every 10-degree bearing. Skips the two ties: dead ahead, where the
    computed bearing carries floating-point noise (test_rudder_examples covers it), and dead astern."""
    failures = []
    for heading, bearing in itertools.product(range(0, 360, 5), range(0, 360, 10)):
        expected = shorter_turn(heading, bearing)
        if (heading - bearing) % 360 in (0, 180):
            continue
        rudder = navigator(heading=heading).compute_boat_attitude(destination_at(bearing)).rudder_position
        want = {1: LEFT, -1: RIGHT, 0: CENTER}[expected]
        if rudder != want:
            failures.append((heading, bearing, rudder))
    assert failures == []


@pytest.mark.parametrize("heading,bearing,rudder", [(10, 350, LEFT), (350, 10, RIGHT), (90, 80, LEFT),
                                                    (80, 90, RIGHT), (0, 0, CENTER)])
def test_rudder_examples(heading, bearing, rudder):
    attitude = navigator(heading=heading).compute_boat_attitude(destination_at(bearing))
    assert attitude.rudder_position == rudder


@pytest.mark.parametrize("wind_angle,trim", [(0, 100), (30, 100), (45, 100), (90, 50), (135, 0), (180, 0),
                                             (-90, 50), (-30, 100), (270, 50)])
def test_sail_trim_follows_the_angle_to_the_wind(wind_angle, trim):
    attitude = navigator(heading=0.0, wind=wind_angle % 360).compute_boat_attitude(destination_at(0))
    assert attitude.sail_trim.value == pytest.approx(trim)


def test_sail_trim_is_always_a_valid_percent():
    for heading, wind in itertools.product(range(0, 360, 15), range(0, 360, 7)):
        trim = navigator(heading=heading, wind=wind).compute_boat_attitude(destination_at(0)).sail_trim
        assert 0 <= trim.value <= 100


@pytest.mark.parametrize("deflection", [0, 25, 50, 100])
def test_rudder_left_and_right_mirror_around_center(deflection):
    left = RudderPosition.left(Percent(deflection)).percent.value
    right = RudderPosition.right(Percent(deflection)).percent.value
    assert left + right == pytest.approx(100)
    assert left <= 50 <= right


def test_remap_is_linear_and_can_invert_a_range():
    assert remap(45, 45, 135, 100, 0) == 100
    assert remap(135, 45, 135, 100, 0) == 0
    assert remap(90, 45, 135, 100, 0) == 50


def test_attitude_equality_compares_rudder_and_sail():
    assert BoatAttitude(CENTER, Percent(10)) == BoatAttitude(CENTER, Percent(10))
    assert BoatAttitude(CENTER, Percent(10)) != BoatAttitude(LEFT, Percent(10))
