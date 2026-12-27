"""controls: attitudes reach the servos once, within the boat's physical limits."""
from unittest.mock import MagicMock

import pytest

import hardware_stubs  # noqa: F401  (must precede production imports)
from api.objects.nav_params.boat_attitude import BoatAttitude
from api.objects.units.percent import Percent
from api.objects.units.rudder_position import RudderPosition
from controls.boat_attitude_controller import BoatAttitudeController
from controls.servos_controller import ServosController
from corto import Corto
from telemetry.nav_params_recorder import NavParamsRecorder


class FakeServos:
    def __init__(self):
        self.calls = []

    def set_servo_1(self, percent):
        self.calls.append(("sail", percent))

    def set_servo_2(self, percent):
        self.calls.append(("rudder", percent))

    def set_motor_throttle(self, throttle):
        self.calls.append(("throttle", throttle))


def test_attitude_drives_rudder_then_sail():
    servos = FakeServos()
    controller = BoatAttitudeController(servos, NavParamsRecorder())
    controller.set_attitude(BoatAttitude(RudderPosition.left(Percent(100)), Percent(80)))
    assert servos.calls == [("rudder", Percent(0)), ("sail", Percent(80))]


def test_an_unchanged_attitude_does_not_move_the_servos():
    servos = FakeServos()
    controller = BoatAttitudeController(servos, NavParamsRecorder())
    attitude = BoatAttitude(RudderPosition.right(Percent(50)), Percent(20))
    controller.set_attitude(attitude)
    controller.set_attitude(BoatAttitude(RudderPosition.right(Percent(50)), Percent(20)))
    assert len(servos.calls) == 2


def test_corto_applies_a_new_attitude_once():
    servos = FakeServos()
    controller = BoatAttitudeController(servos, NavParamsRecorder())
    navigator, receiver = MagicMock(), MagicMock()
    navigator.compute_boat_attitude.return_value = BoatAttitude(RudderPosition.center(), Percent(40))
    corto = Corto(controller, navigator, receiver)
    corto.run_loop()
    corto.run_loop()
    assert servos.calls == [("rudder", Percent(50)), ("sail", Percent(40))]


def servos_with_fake_hardware():
    servos = ServosController.__new__(ServosController)
    servos.servo_1, servos.servo_2, servos.motor = MagicMock(name="sail"), MagicMock(name="rudder"), MagicMock()
    return servos


@pytest.mark.parametrize("percent", [0, 10, 49, 51, 100])
def test_servo_percent_maps_onto_the_calibrated_range(percent):
    servos = servos_with_fake_hardware()
    servos.set_servo_1(Percent(percent))
    servos.set_servo_2(Percent(percent))
    sail = servos.servo_1.to_percent.call_args
    rudder = servos.servo_2.to_percent.call_args
    assert sail.args == (percent,) and rudder.args == (percent,)
    assert (sail.kwargs["value_min"], sail.kwargs["value_max"]) == (-60, 45)
    assert (rudder.kwargs["value_min"], rudder.kwargs["value_max"]) == (-45, 45)


def test_fifty_percent_returns_the_servo_to_its_zero_position():
    servos = servos_with_fake_hardware()
    servos.set_servo_2(Percent(50))
    servos.servo_2.value.assert_called_with(1)
    servos.servo_2.to_percent.assert_not_called()


def test_zero_throttle_disables_the_motor():
    servos = servos_with_fake_hardware()
    servos.set_motor_throttle(Percent(0))
    servos.motor.disable.assert_called_once()
    servos.motor.speed.assert_not_called()


@pytest.mark.parametrize("throttle,duty", [(100, 0.12), (50, 0.09), (1, 0.0606)])
def test_throttle_maps_onto_the_motor_duty_cycle(throttle, duty):
    servos = servos_with_fake_hardware()
    servos.motor.is_enabled.return_value = True
    servos.set_motor_throttle(Percent(throttle))
    assert servos.motor.speed.call_args.args[0] == pytest.approx(duty)
    assert 0.06 <= servos.motor.speed.call_args.args[0] <= 0.12
