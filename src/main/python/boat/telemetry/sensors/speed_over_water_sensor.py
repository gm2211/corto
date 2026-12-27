from api.objects.units.knots import Knots


class SpeedOverWaterSensor:
    def __init__(self):
        # Not self.cur_speed: an attribute of that name hid the method, so cur_speed() raised TypeError.
        self._cur_speed = Knots(0)

    def cur_speed(self) -> Knots:
        return self._cur_speed

