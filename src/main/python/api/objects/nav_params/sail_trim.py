from enum import Enum
from typing import Type

from api.objects.units.angle import Angle


class SailTrim(Enum):
    CLOSE_HAULED = 0
    CLOSE_REACH = 1
    BEAM_REACH = 2
    BROAD_REACH = 3
    RUNNING = 4

    @classmethod
    def from_angle(cls: Type["SailTrim"], angle: Angle) -> "SailTrim":
        # Compare numbers, not range membership: 44.5 is not `in range(0, 45)`, so fractional angles ran.
        degrees = angle.degrees % 360
        off_the_wind = min(degrees, 360 - degrees)  # 0 to 180, the same on either tack
        if off_the_wind < 45:
            return cls.CLOSE_HAULED
        if off_the_wind < 79:
            return cls.CLOSE_REACH
        if off_the_wind < 101:
            return cls.BEAM_REACH
        if off_the_wind < 160:
            return cls.BROAD_REACH
        return cls.RUNNING

