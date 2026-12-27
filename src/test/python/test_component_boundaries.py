"""architecture: the forbids in .ael/system.k, checked on real imports with Python's own parser.

AEL enforces these in the gate. This test runs them in the native suite too, resolving imports the
way the programs do: from src/main/python and from src/main/python/boat.
"""
import ast
import os
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]
PY = ROOT / "src/main/python"

# component -> directory (relative to src/main/python), as bound in .ael/system.k
COMPONENTS = {
    "wire": "api", "utils": "utils", "radio": "lora", "remote": "transmitter",
    "navigation": "boat/navigation", "telemetry": "boat/telemetry", "controls": "boat/controls",
    "comms": "boat/comms",
}
# Top-level import names each component is reached by
IMPORT_NAMES = {
    "wire": {"api"}, "utils": {"utils"}, "radio": {"lora"}, "remote": {"transmitter"},
    "navigation": {"navigation", "boat.navigation"}, "telemetry": {"telemetry", "boat.telemetry"},
    "controls": {"controls", "boat.controls"}, "comms": {"comms", "boat.comms"}, "boat_app": {"corto", "boat.corto"},
}
FORBIDS = {
    "wire": {"radio", "navigation", "controls", "comms", "telemetry", "boat_app", "remote"},
    "navigation": {"controls", "comms", "radio"},
    "telemetry": {"controls", "navigation", "radio"},
    "remote": {"navigation", "controls", "comms", "telemetry", "boat_app"},
}


def imported_modules(source):
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module


def violations(component, source):
    found = []
    for module in imported_modules(source):
        for target in FORBIDS.get(component, ()):
            if any(module == name or module.startswith(name + ".") for name in IMPORT_NAMES[target]):
                found.append((module, target))
    return found


def real_files(directory):
    # os.walk does not follow the symlinks into sibling packages, so each file is checked once.
    found = []
    for folder, _dirs, names in os.walk(PY / directory):
        found += [pathlib.Path(folder, n) for n in names if n.endswith(".py") and not os.path.islink(os.path.join(folder, n))]
    return found


@pytest.mark.parametrize("component", sorted(FORBIDS))
def test_component_boundaries_hold(component):
    files = real_files(COMPONENTS[component])
    assert files
    broken = {str(p.relative_to(ROOT)): violations(component, p.read_text()) for p in files}
    assert {f: v for f, v in broken.items() if v} == {}


@pytest.mark.parametrize("component,line", [("navigation", "from controls.servos_controller import ServosController"),
                                            ("wire", "from transmitter.boat_remote import BoatRemote"),
                                            ("telemetry", "import lora.radio"),
                                            ("remote", "from boat.comms.command_receiver import CommandReceiver")])
def test_component_boundaries_reject_a_forbidden_import(component, line):
    assert violations(component, line) != []
