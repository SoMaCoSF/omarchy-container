#!/usr/bin/env python3
# Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
"""Suite for the v0.5.1 convergence build: the HARD HEADER
BUDGET (the allocation order and the strip's bound width,
pinned structurally over Panel.qml), the strip DEDUPE
(one reading, one face — bin/widgetdedupe.py, unit-tested,
validated over the shipped registrations + widgets.json,
and exercised end-to-end through the real probe), and the
NARROW-WIDTH BOARDS (the Fleet board's and the switcher
list's columns bound to their Flickable's width by id).

The founder's box state that ordered this build
(2026-12-03 ~01:05 PT): the updates reading rendered
twice (the declared count chip and the fleet-state file
chip), the identity line clipped at the right edge, and
the container verbs pushed off the window entirely.

Run: python3 tests/test_header_budget.py
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bin")
sys.path.insert(0, BIN)


def _load(name):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(BIN, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


lib = _load("containerlib")
dedupe = _load("widgetdedupe")


def panel_src():
    with open(os.path.join(ROOT, "Panel.qml"),
              encoding="utf-8") as fh:
        return fh.read()


def header_of(src):
    return src[src.index("id: headerRow"):
               src.index("id: seatRow")]


class BudgetStructureCase(unittest.TestCase):
    """The budget as layout law, pinned over the QML."""

    def test_allocation_order_is_fixed(self):
        header = header_of(panel_src())
        order = ["id: hexMark", "id: switcher",
                 "id: surfaceVerbs", "id: widgetStrip",
                 "id: identityLine", "id: containerVerbs"]
        positions = [header.index(mark) for mark in order]
        self.assertEqual(positions, sorted(positions),
                         "the header's allocation order is "
                         "the budget's: hex, switcher, "
                         "surface verbs, strip, identity, "
                         "container verbs")
        # Close is the row's last verb (the never-shed
        # tail): Keys before Close, both after identity.
        tail = header[header.index("id: containerVerbs"):]
        self.assertLess(tail.index('text: "Keys"'),
                        tail.index('text: "Close"'))

    def test_strip_width_is_bound_to_the_budget(self):
        src = panel_src()
        # The budget property exists and reserves the
        # never-shed allocations by name: the hex + the
        # switcher's maximum + both verb groups at their
        # content widths + the identity's floor, capped
        # at the strip's 560 content cap.
        self.assertIn("readonly property int stripBudget",
                      src)
        budget = src[src.index("stripBudget"):
                     src.index("Canvas {")]
        self.assertIn("surfaceVerbs.implicitWidth", budget)
        self.assertIn("containerVerbs.implicitWidth",
                      budget)
        self.assertIn("Math.min(560", budget)
        self.assertIn("0, Math.min(560", budget)
        # The strip takes the bound as preferred AND
        # maximum, with a zero floor: it can never ask
        # for, or be granted, more than the budget.
        strip = src[src.index("id: widgetStrip"):
                    src.index("id: identityLine")]
        self.assertIn("Layout.minimumWidth: 0", strip)
        self.assertIn(
            "Layout.preferredWidth: headerRow.stripBudget",
            strip)
        self.assertIn(
            "Layout.maximumWidth: headerRow.stripBudget",
            strip)

    def test_verb_groups_are_rigid(self):
        header = header_of(panel_src())
        for group in ("id: surfaceVerbs",
                      "id: containerVerbs"):
            seg = header[header.index(group):
                         header.index(group) + 400]
            self.assertIn(
                "Layout.minimumWidth: implicitWidth", seg)
            self.assertIn(
                "Layout.maximumWidth: implicitWidth", seg)

    def test_identity_elides_at_its_floor(self):
        src = panel_src()
        self.assertIn("id: identityMetrics", src)
        self.assertIn("elide: Text.ElideRight", src)
        self.assertIn("elideWidth: Math.max(0, "
                      "identityLine.width)", src)
        self.assertIn("text: identityMetrics.elidedText",
                      src)
        ident = src[src.index("id: identityLine"):
                    src.index("id: containerVerbs")]
        self.assertIn("Layout.minimumWidth: 96", ident)
        self.assertIn("Layout.fillWidth: true", ident)
        self.assertIn("wrapMode: TextEdit.NoWrap", ident)

    def test_strip_renders_the_deduped_model(self):
        src = panel_src()
        # The readings Repeater renders stripChips (the
        # deduped set); the readings MAP still resolves
        # from the full set, so a carried reading still
        # feeds the file widget that replaced its chip.
        self.assertIn("readonly property var stripChips",
                      src)
        self.assertIn("if (!stripWidgets[i].replacedBy)",
                      src)
        strip = src[src.index("id: widgetStrip"):
                    src.index("id: identityLine")]
        self.assertIn("model: root.stripChips", strip)
        readings = src[src.index("widgetReadings: {"):
                       src.index("widgetReadings: {") + 800]
        self.assertIn("stripWidgets", readings)

    def test_narrow_boards_bind_column_width_by_id(self):
        src = panel_src()
        self.assertIn("id: fleetBoard", src)
        self.assertIn("width: fleetBoard.width", src)
        self.assertIn("width: switcherList.width", src)


class DedupeUnitCase(unittest.TestCase):
    """bin/widgetdedupe.py, unit level."""

    def test_carried_readings_patterns(self):
        text = ('var a = center.readings\n'
                'title: reading("updates").text\n'
                "detail: reading('services').text + "
                'readings["last-heal"].text + '
                "readings.activity.text\n")
        self.assertEqual(
            dedupe.carried_readings(text),
            ["updates", "services", "last-heal",
             "activity"])

    def test_apply_marks_and_states(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "w.qml")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write('title: reading("alpha").text\n')
            widgets = [{"id": "alpha"}, {"id": "beta"}]
            files = [{"id": "card", "path": path}]
            notes = dedupe.apply_dedupe(widgets, files)
            self.assertEqual(files[0]["carries"], ["alpha"])
            self.assertEqual(widgets[0]["replacedBy"],
                             "card")
            self.assertNotIn("replacedBy", widgets[1])
            self.assertEqual(len(notes), 1)
            self.assertIn("alpha", notes[0])
            self.assertIn("not rendered", notes[0])

    def test_missing_file_carries_nothing(self):
        widgets = [{"id": "alpha"}]
        files = [{"id": "gone", "path": "/nonexistent",
                  "missing": True}]
        notes = dedupe.apply_dedupe(widgets, files)
        self.assertEqual(files[0]["carries"], [])
        self.assertNotIn("replacedBy", widgets[0])
        self.assertEqual(notes, [])

    def test_carriage_restricted_to_the_declared_set(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "w.qml")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write('title: reading("other").text\n')
            widgets = [{"id": "alpha"}]
            files = [{"id": "card", "path": path}]
            dedupe.apply_dedupe(widgets, files)
            self.assertEqual(files[0]["carries"], [])
            self.assertNotIn("replacedBy", widgets[0])


class ShippedDedupeCase(unittest.TestCase):
    """The validator over the shipped tree: the container's
    own widgets.json + widgets/fleet-state.qml, resolved
    through the real library the probe uses."""

    def _fleet_set(self):
        ctx = {"fleetRows": [], "fleetIndexOk": False,
               "instancesData": {"instances": []},
               "records": [], "recordsOk": False}
        readings, _ = lib.resolve_widgets(
            lib.own_widgets(), ctx)
        files, _ = lib.file_widget_rows(
            lib.widget_report(lib.own_widgets())[0],
            lib.plugin_dir(), lib.PLUGIN_ID)
        notes = dedupe.apply_dedupe(readings, files)
        return readings, files, notes

    def test_fleet_state_replaces_the_three_readings(self):
        readings, files, notes = self._fleet_set()
        by_id = {row["id"]: row for row in readings}
        for rid in ("updates", "services", "last-heal"):
            self.assertEqual(by_id[rid].get("replacedBy"),
                             "fleet-state",
                             "%s renders on the file face "
                             "only" % rid)
        self.assertNotIn("replacedBy", by_id["activity"])
        card = [f for f in files
                if f["id"] == "fleet-state"][0]
        self.assertEqual(card["carries"],
                         ["updates", "services", "last-heal"])
        self.assertEqual(len(notes), 3)

    def test_single_face_invariant(self):
        readings, files, _ = self._fleet_set()
        rendered = {row["id"] for row in readings
                    if "replacedBy" not in row}
        carried = set()
        for frow in files:
            carried.update(frow.get("carries", []))
        # No reading renders as a chip AND rides a file's
        # face: the strip shows each reading once.
        self.assertEqual(rendered & carried, set())


class ProbeDedupeCase(unittest.TestCase):
    """End to end through the real probe: a fixture
    surface whose file widget consumes its declared
    reading gets the replacement, stated."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(
            prefix="header-budget-test-")
        self.plugins = os.path.join(self.tmp, "plugins")
        self.state = os.path.join(self.tmp, "state")
        os.makedirs(self.plugins)
        root = os.path.join(self.plugins,
                            "somacomarchy.filey")
        os.makedirs(os.path.join(root, "widgets"))
        with open(os.path.join(root, "manifest.json"),
                  "w", encoding="utf-8") as fh:
            json.dump({"id": "somacomarchy.filey",
                       "version": "0.0.1",
                       "name": "filey"}, fh)
        with open(os.path.join(root, "Content.qml"),
                  "w", encoding="utf-8") as fh:
            fh.write("import QtQuick\nItem {}\n")
        with open(os.path.join(root, "widgets", "card.qml"),
                  "w", encoding="utf-8") as fh:
            fh.write("import QtQuick\n"
                     "Item {\n"
                     "  property var center\n"
                     "  property string title: "
                     "reading(\"things\").text\n"
                     "  function reading(id) { "
                     "return center.readings[id] }\n"
                     "}\n")
        registration = {
            "surface": "filey", "displayName": "Filey",
            "adapter": "bin/filey-context",
            "modes": ["plain"], "threadKey": "filey",
            "proposalKinds": [],
            "container": {
                "content": "Content.qml",
                "capabilities": ["detach"],
                "keys": [],
                "widgets": [
                    {"id": "things", "type": "count",
                     "source": "instances:filey",
                     "gloss": "things open"},
                    {"id": "card", "file":
                     "widgets/card.qml"}]}}
        with open(os.path.join(root, "chat-surface.json"),
                  "w", encoding="utf-8") as fh:
            json.dump(registration, fh)
        self.env = dict(os.environ)
        self.env.update({
            "CONTAINER_STATE_DIR": self.state,
            "CONTAINER_PLUGINS_DIR": self.plugins,
            "CONTAINER_STATE_HOME": os.path.join(
                self.tmp, "statehome", "omarchy"),
            "HOME": self.tmp})

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_probe_marks_the_replacement(self):
        proc = subprocess.run(
            [os.path.join(BIN, "container-probe")],
            capture_output=True, text=True, env=self.env,
            timeout=60)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout + proc.stderr)
        probe = json.loads(proc.stdout)
        surface = [s for s in probe["surfaces"]
                   if s["surface"] == "filey"][0]
        by_id = {row["id"]: row
                 for row in surface["widgets"]}
        self.assertEqual(by_id["things"].get("replacedBy"),
                         "card")
        card = [f for f in surface["widgetFiles"]
                if f["id"] == "card"][0]
        self.assertEqual(card["carries"], ["things"])
        problems = surface["widgetsProblems"]
        self.assertTrue(
            any("carried by file widget" in p
                and "things" in p for p in problems),
            "the replacement is stated, never silent: %s"
            % (problems,))
        # The shipped fleet set dedupes in the same output.
        fleet = {row["id"]: row
                 for row in probe["widgets"]["fleet"]}
        self.assertEqual(
            fleet["updates"].get("replacedBy"),
            "fleet-state")


if __name__ == "__main__":
    unittest.main()
