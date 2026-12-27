"""radio-commands: telemetry is a pipe-separated line the remote can split."""
import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.nav_params.nav_params import NavParams
from api.objects.units.angle import Angle
from api.objects.units.gps_coord import GPSCoord
from api.objects.units.percent import Percent
from api.objects.units.speed import Speed


def test_nav_params_serialize_in_field_order():
    params = NavParams(heading=Angle(12.5), rudder_position=Percent(40), position=GPSCoord(1.5, -2.25),
                       motor_throttle=Percent(30), speed_over_water=Speed(3.0), true_wind_angle=Angle(270),
                       sail_trim=Percent(60))
    assert params.serialize_for_lora() == "12.5|40|1.5,-2.25|30|3.0|270|60"
    assert len(params.serialize_for_lora().split("|")) == 7
