import ael
import ael.impl
import ael.ref

# Components of the boat program, the remote and the code they share. Each forbids edge below is a
# rule the gate checks against real imports. .ael/control.json adds a forbidden import to prove it.

ael.Decision("decide_apart_from_actuate") {
    title = "Navigation decides, controls actuate"
    statement = "Navigation computes a boat attitude from sensor readings; it never drives servos, the motor or the radio."
    rationale = "The steering decision must run and be tested on any machine, without the Raspberry Pi hardware."
    rejected_alternatives = {
        navigator_drives_servos = "Moving servos from the navigator would tie every steering test to the Inventor HAT."
    }
    governs = [ref.component("navigation"), ref.component("telemetry")]
}

ael.Decision("shared_wire_format") {
    title = "One wire format for the boat and the remote"
    statement = "The command and telemetry objects depend only on each other and pure utilities."
    rationale = "The remote and the boat import the same api package; boat or remote code there would ship to both."
    rejected_alternatives = {
        per_device_parsers = "Separate parsers on each side drifted apart: the remote sent R50.0 and the boat expected R50."
    }
    governs = [ref.component("wire")]
}

ael.Decision("remote_apart_from_boat") {
    title = "The remote never imports boat code"
    statement = "The transmitter talks to the boat only through radio commands."
    rationale = "Boat modules pull in the Inventor HAT drivers, which the transmitter Pi does not have."
    rejected_alternatives = {
        shared_controller = "Calling the boat's controllers directly would bypass the wire format."
    }
    governs = [ref.component("remote")]
}

ael.Component("wire") {
    title = "Wire format"
    statement = "Commands, telemetry and units exchanged over LoRa."
    uses = [ref.component("utils")]
    forbids = [
        ael.Forbid(ref.component("radio")) { per = [ref.decision("shared_wire_format")] },
        ael.Forbid(ref.component("navigation")) { per = [ref.decision("shared_wire_format")] },
        ael.Forbid(ref.component("controls")) { per = [ref.decision("shared_wire_format")] },
        ael.Forbid(ref.component("comms")) { per = [ref.decision("shared_wire_format")] },
        ael.Forbid(ref.component("telemetry")) { per = [ref.decision("shared_wire_format")] },
        ael.Forbid(ref.component("boat_app")) { per = [ref.decision("shared_wire_format")] },
        ael.Forbid(ref.component("remote")) { per = [ref.decision("shared_wire_format")] },
    ]
}

ael.Component("utils") {
    title = "Utilities"
    statement = "Pure helpers such as range remapping, and Pi setup scripts."
}

ael.Component("radio") {
    title = "LoRa radio driver"
    statement = "Send and receive LoRa packets and show them on the bonnet display."
}

ael.Component("navigation") {
    title = "Navigation"
    statement = "Choose rudder and sail trim from position, heading and wind."
    uses = [ref.component("wire"), ref.component("telemetry"), ref.component("utils")]
    forbids = [
        ael.Forbid(ref.component("controls")) { per = [ref.decision("decide_apart_from_actuate")] },
        ael.Forbid(ref.component("comms")) { per = [ref.decision("decide_apart_from_actuate")] },
        ael.Forbid(ref.component("radio")) { per = [ref.decision("decide_apart_from_actuate")] },
    ]
}

ael.Component("telemetry") {
    title = "Telemetry"
    statement = "Read sensors and record the current navigation parameters."
    uses = [ref.component("wire")]
    forbids = [
        ael.Forbid(ref.component("controls")) { per = [ref.decision("decide_apart_from_actuate")] },
        ael.Forbid(ref.component("navigation")) { per = [ref.decision("decide_apart_from_actuate")] },
        ael.Forbid(ref.component("radio")) { per = [ref.decision("decide_apart_from_actuate")] },
    ]
}

ael.Component("controls") {
    title = "Controls"
    statement = "Drive the sail and rudder servos and the motor within their physical limits."
    uses = [ref.component("wire"), ref.component("telemetry"), ref.component("utils")]
}

ael.Component("comms") {
    title = "Command receiver"
    statement = "Parse radio commands and route them to the controls."
    uses = [ref.component("wire"), ref.component("radio"), ref.component("controls"), ref.component("telemetry")]
}

ael.Component("boat_app") {
    title = "Boat program"
    statement = "Wire the components together and run the control loop."
    uses = [ref.component("wire"), ref.component("radio"), ref.component("controls"),
            ref.component("comms"), ref.component("navigation"), ref.component("telemetry")]
}

ael.Component("remote") {
    title = "Remote control"
    statement = "Read knobs or keys and send radio commands to the boat."
    uses = [ref.component("wire"), ref.component("radio")]
    forbids = [
        ael.Forbid(ref.component("navigation")) { per = [ref.decision("remote_apart_from_boat")] },
        ael.Forbid(ref.component("controls")) { per = [ref.decision("remote_apart_from_boat")] },
        ael.Forbid(ref.component("comms")) { per = [ref.decision("remote_apart_from_boat")] },
        ael.Forbid(ref.component("telemetry")) { per = [ref.decision("remote_apart_from_boat")] },
        ael.Forbid(ref.component("boat_app")) { per = [ref.decision("remote_apart_from_boat")] },
    ]
}

impl.Bind(ref.component("wire")) { owns = [impl.glob("src/main/python/api/**")] }
impl.Bind(ref.component("utils")) {
    owns = [impl.glob("src/main/python/utils/**"), impl.glob("src/__init__.py"), impl.glob("src/main/__init__.py"),
            impl.glob("src/main/python/__init__.py")]
}
impl.Bind(ref.component("radio")) { owns = [impl.glob("src/main/python/lora/**")] }
impl.Bind(ref.component("navigation")) { owns = [impl.glob("src/main/python/boat/navigation/**")] }
impl.Bind(ref.component("telemetry")) { owns = [impl.glob("src/main/python/boat/telemetry/**")] }
impl.Bind(ref.component("controls")) { owns = [impl.glob("src/main/python/boat/controls/**")] }
impl.Bind(ref.component("comms")) { owns = [impl.glob("src/main/python/boat/comms/**")] }
impl.Bind(ref.component("boat_app")) { owns = [impl.glob("src/main/python/boat/*")] }
impl.Bind(ref.component("remote")) { owns = [impl.glob("src/main/python/transmitter/**")] }
