// The autopilot's rudder decision, navigator.py Navigator.compute_boat_attitude.
// State: the compass heading, the bearing to the destination and the degrees turned so far, on a
// 30-degree grid. Each step applies the rudder the navigator chooses and turns the boat one grid step:
// left (port) is counter-clockwise, so it lowers the heading. A centred rudder holds the heading.
// `Steering` is the shipped decision: the sign of (heading - bearing) along the shorter arc.
// `SteeringBefore` is the decision as first written: an unsigned difference, so the rudder went left
// whenever the boat was off course and hard right when it was on course.
module Steering {
  pure val STEP = 30
  pure val HEADINGS = 0.to(11).map(i => i * STEP)
  var heading: int
  var bearing: int
  var turned: int

  // heading - bearing along the shorter arc, in (-180, 180]
  pure def signedDiff(h: int, b: int): int = {
    val d = (h - b + 360) % 360
    if (d > 180) d - 360 else d
  }
  // +1 rudder left, -1 rudder right, 0 centred
  pure def rudder(h: int, b: int): int = {
    val d = signedDiff(h, b)
    if (d > 0) 1 else if (d < 0) -1 else 0
  }

  action init = {
    nondet h = HEADINGS.oneOf()
    nondet b = HEADINGS.oneOf()
    all { heading' = h, bearing' = b, turned' = 0 }
  }
  action step = {
    val r = rudder(heading, bearing)
    all {
      heading' = (heading - r * STEP + 360) % 360,
      bearing' = bearing,
      // Capped at a full circle so the state space stays finite for the model checker.
      turned' = if (r == 0 or turned >= 360) turned else turned + STEP,
    }
  }

  // Safety: the boat reaches any bearing by turning at most half a circle.
  val turnsTheShortWay = turned <= 180
  // Liveness: with steps being taken, the boat settles on the bearing and stays on it.
  temporal settlesOnBearing = weakFair(step, (heading, bearing, turned)) implies eventually(always(heading == bearing))
}

module SteeringBefore {
  pure val STEP = 30
  pure val HEADINGS = 0.to(11).map(i => i * STEP)
  var heading: int
  var bearing: int
  var turned: int

  // The unsigned difference the first navigator used: |heading - bearing|
  pure def rudder(h: int, b: int): int = if (h != b) 1 else -1

  action init = {
    nondet h = HEADINGS.oneOf()
    nondet b = HEADINGS.oneOf()
    all { heading' = h, bearing' = b, turned' = 0 }
  }
  action step = {
    val r = rudder(heading, bearing)
    all {
      heading' = (heading - r * STEP + 360) % 360,
      bearing' = bearing,
      // Capped at a full circle so the state space stays finite for the model checker.
      turned' = if (r == 0 or turned >= 360) turned else turned + STEP,
    }
  }

  val turnsTheShortWay = turned <= 180
  temporal settlesOnBearing = weakFair(step, (heading, bearing, turned)) implies eventually(always(heading == bearing))
}
