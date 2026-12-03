#!/usr/bin/env python3
# Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
"""Suite for somacomarchy.container: discovery, admission
(issuance, refusal, ceiling), duplicate, close, persistence,
the session timeline read, settings, the artifact door, the
keymap data, the widget language (§11: declaration parsing,
the four renderers, the shipped-registration validator;
v0.4.0: the file form's parsing, probe rows, and the
loader-harness verdicts), QML delimiter balance, and the
manifest.

Everything runs against fixture plugin trees in a temp dir
with a stub mem-add — no real plugins dir, no real memory
store, no network except the update check's own grading
(which must degrade to a typed state, never a crash).

Run: python3 tests/test_container.py
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "bin")

GYST = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-8[0-9a-f]{3}"
                  r"-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def plugin(base, dirname, plugin_id, registration=None,
           content=True):
    root = os.path.join(base, dirname)
    os.makedirs(root, exist_ok=True)
    write(os.path.join(root, "manifest.json"),
          json.dumps({"id": plugin_id, "version": "0.0.1",
                      "name": dirname}))
    if registration is not None:
        write(os.path.join(root, "chat-surface.json"),
              json.dumps(registration))
    if content:
        write(os.path.join(root, "Content.qml"),
              "import QtQuick\nItem {}\n")
    return root


class ContainerCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="container-test-")
        self.plugins = os.path.join(self.tmp, "plugins")
        self.state = os.path.join(self.tmp, "state")
        self.state_home = os.path.join(self.tmp, "statehome")
        os.makedirs(self.plugins)
        plugin(self.plugins, "somacomarchy.conversation",
               "somacomarchy.conversation", {
                   "surface": "conversation",
                   "displayName": "Conversation",
                   "adapter": "bin/conversation-context",
                   "modes": ["plain"], "threadKey": "conversation",
                   "proposalKinds": [],
                   "container": {
                       "content": "Content.qml",
                       "capabilities": ["capture", "detach",
                                        "duplicate", "artifacts",
                                        "chat"],
                       "artifacts": [
                           {"label": "Verdicts",
                            "location": "stateDir",
                            "stateKey": "conversation",
                            "pattern": "verdicts.jsonl"}],
                       "keys": [],
                       "widgets": [
                           {"id": "sessions", "type": "count",
                            "source": "instances:conversation",
                            "gloss": "sessions open"}]}})
        plugin(self.plugins, "somacomarchy.preflight",
               "somacomarchy.preflight", {
                   "surface": "preflight",
                   "displayName": "Preflight",
                   "adapter": "bin/preflight-context",
                   "modes": ["plain"], "threadKey": "preflight",
                   "proposalKinds": [],
                   "container": {
                       "content": "Content.qml",
                       "capabilities": ["detach", "duplicate",
                                        "artifacts"],
                       "artifacts": [
                           {"label": "Runs",
                            "location": "stateDir",
                            "stateKey": "preflight",
                            "pattern": "runs.jsonl"}],
                       "keys": [{"key": "Ctrl+R",
                                 "action": "bin/preflight-run",
                                 "gloss": "Run the selected "
                                          "checks",
                                 "scope": "panel"},
                                {"key": "Ctrl+Return",
                                 "action": "bin/preflight-remedy",
                                 "gloss": "Run the remedy for "
                                          "the selected result",
                                 "scope": "panel",
                                 "context": "Results tab"},
                                {"key": "Ctrl+Alt+C",
                                 "action": "ui.capture",
                                 "gloss": "A chord in the "
                                          "container's family",
                                 "scope": "panel"},
                                {"key": "Ctrl+U",
                                 "action":
                                     "bin/preflight-update-check",
                                 "gloss": "Check, with a shadow "
                                          "declared over a "
                                          "reserved action",
                                 "scope": "panel",
                                 "context": "State tab",
                                 "shadows": "container.capture"},
                                {"action": "ui.broken",
                                 "gloss": "An entry with no "
                                          "key"}],
                       "widgets": [
                           {"id": "verdict", "type": "state",
                            "source": "state:preflight/"
                                      "last-run.json:verdict",
                            "gloss": "last verdict"},
                           {"id": "sourceless", "type": "count",
                            "gloss": "an entry with no "
                                     "source"}]}})
        plugin(self.plugins, "somacomarchy.plain",
               "somacomarchy.plain", {
                   "surface": "plain", "displayName": "Plain",
                   "adapter": "bin/plain-context",
                   "modes": ["plain"], "threadKey": "plain",
                   "proposalKinds": []})
        over = os.path.join(self.plugins, "somacomarchy.over")
        os.makedirs(over)
        write(os.path.join(over, "manifest.json"),
              json.dumps({"id": "somacomarchy.over",
                          "version": "0.0.1"}))
        write(os.path.join(over, "chat-surface.json"),
              json.dumps({"surface": "over",
                          "displayName": "Over",
                          "container": {
                              "content": "Content.qml",
                              "capabilities": ["teleport"]}}))
        write(os.path.join(over, "Content.qml"),
              "import QtQuick\nItem {}\n")
        broken = os.path.join(self.plugins, "somacomarchy.broken")
        os.makedirs(broken)
        write(os.path.join(broken, "chat-surface.json"),
              "{not json")
        # The stub mem-add: logs its argv, prints a record.
        self.mem_log = os.path.join(self.tmp, "mem-add.log")
        stub = os.path.join(self.tmp, "mem-add")
        write(stub, "#!/bin/sh\necho \"$@\" >> %s\n"
                    "echo '{\"id\": \"stub\"}'\n" % self.mem_log)
        os.chmod(stub, 0o755)
        self.env = dict(os.environ)
        self.env.update({
            "CONTAINER_STATE_DIR": self.state,
            "CONTAINER_PLUGINS_DIR": self.plugins,
            "CONTAINER_MEM_ADD": stub,
            "CONTAINER_STATE_HOME": os.path.join(self.state_home,
                                                 "omarchy"),
            "HOME": self.tmp,
        })

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_verb(self, name, *args, expect=0):
        proc = subprocess.run([os.path.join(BIN, name), *args],
                              capture_output=True, text=True,
                              env=self.env, timeout=60)
        if expect is not None:
            self.assertEqual(proc.returncode, expect,
                             "%s %s -> %d: %s"
                             % (name, args, proc.returncode,
                                proc.stdout + proc.stderr))
        return proc

    def verb_json(self, name, *args, expect=0):
        proc = self.run_verb(name, *args, expect=expect)
        return json.loads(proc.stdout)

    def admit(self, surface, *extra):
        return self.verb_json("container-admit", "admit",
                              "--surface", surface, *extra)

    # ---- discovery ----

    def test_discovery_admits_only_container_ready(self):
        probe = self.verb_json("container-probe")
        admitted = {s["surface"] for s in probe["surfaces"]}
        self.assertEqual(admitted, {"conversation", "preflight"})
        reasons = {o["panelId"]: o["reason"]
                   for o in probe["notAdmitted"]}
        self.assertIn("no container section",
                      reasons["somacomarchy.plain"])
        self.assertIn("teleport", reasons["somacomarchy.over"])
        self.assertIn("invalid JSON",
                      reasons["somacomarchy.broken"])

    def test_keys_ride_the_probe(self):
        probe = self.verb_json("container-probe")
        # The global map is the adopted SOM-DOC-11058 map:
        # eighteen entries (the thirteen of the v1 map plus
        # the five container.selectSeat chords, v0.3.1),
        # namespaced actions, global scope.
        self.assertEqual(len(probe["keys"]["global"]), 18)
        actions = {k["action"] for k in probe["keys"]["global"]}
        self.assertIn("container.shortcuts", actions)
        self.assertIn("container.capture", actions)
        self.assertTrue(all(k["scope"] == "global"
                            for k in probe["keys"]["global"]))
        chords = {k["key"] for k in probe["keys"]["global"]}
        self.assertIn("Ctrl+Alt+C", chords)
        self.assertNotIn("Ctrl+Shift+C", chords)
        by_surface = {s["surface"]: s["keys"]
                      for s in probe["surfaces"]}
        self.assertEqual(by_surface["conversation"], [])
        self.assertEqual(by_surface["preflight"][0]["key"],
                         "Ctrl+R")

    def test_keymap_full_shape_rides_and_problems_are_stated(self):
        # The preflight fixture declares the full KB2 shape:
        # a context-carrying entry (a clean row), a chord in
        # the reserved Ctrl+Alt family, a shadows declaration
        # over a reserved action, and an entry missing its
        # key. The surface is still admitted and displayed;
        # the readable rows carry context/shadows verbatim,
        # and every defect is a stated problem, not a refusal.
        probe = self.verb_json("container-probe")
        admitted = {s["surface"] for s in probe["surfaces"]}
        self.assertIn("preflight", admitted)
        surf = {s["surface"]: s for s in probe["surfaces"]}
        rows = surf["preflight"]["keys"]
        by_key = {r["key"]: r for r in rows}
        self.assertEqual(by_key["Ctrl+Return"]["context"],
                         "Results tab")
        self.assertEqual(by_key["Ctrl+U"]["shadows"],
                         "container.capture")
        self.assertEqual(by_key["Ctrl+U"]["context"],
                         "State tab")
        # The keyless entry is not a row; it is a problem.
        self.assertNotIn("ui.broken",
                         {r["action"] for r in rows})
        problems = "\n".join(surf["preflight"]["keysProblems"])
        self.assertIn("Ctrl+Alt+C", problems)
        self.assertIn("reserved", problems)
        self.assertIn("shadows", problems)
        self.assertIn("lacks", problems)
        # The well-formed fixture surface states no problems.
        self.assertEqual(surf["conversation"]["keysProblems"],
                         [])
        # And admission itself is untouched by the defects.
        inst = self.admit("preflight")
        self.assertEqual(inst["state"], "open")

    # ---- admission ----

    def test_admission_mints_gyst_session_and_persists(self):
        inst = self.admit("conversation")
        self.assertRegex(inst["sessionUuid"], GYST)
        self.assertEqual(inst["panelId"],
                         "somacomarchy.conversation")
        self.assertEqual(inst["state"], "open")
        snap = self.verb_json("container-state")
        self.assertEqual(snap["displayed"], inst["instanceId"])
        self.assertEqual(len(snap["instances"]), 1)

    def test_two_admissions_mint_distinct_sessions(self):
        a = self.admit("conversation")
        b = self.admit("conversation")
        self.assertNotEqual(a["sessionUuid"], b["sessionUuid"])
        self.assertNotEqual(a["instanceId"], b["instanceId"])

    def test_admission_refuses_unknown_surface_by_name(self):
        out = self.verb_json("container-admit", "admit",
                             "--surface", "nope", expect=1)
        self.assertIn("nope", out["error"])
        probe = self.verb_json("container-probe")
        self.assertTrue(any("nope" in r["summary"]
                            for r in probe["records"]["refusals"]))

    def test_admission_refuses_uncontained_surface(self):
        out = self.verb_json("container-admit", "admit",
                             "--surface", "plain", expect=1)
        self.assertIn("no container section", out["error"])

    def test_ceiling_over_request_refused_not_clamped(self):
        out = self.verb_json("container-admit", "admit",
                             "--surface", "preflight",
                             "--capabilities", "detach,chat",
                             expect=1)
        self.assertIn("chat", out["error"])
        self.assertIn("not clamped", out["error"])
        snap = self.verb_json("container-state")
        self.assertEqual(snap["instances"], [])

    def test_duplicate_is_a_second_admission(self):
        a = self.admit("conversation")
        b = self.admit("conversation", "--via", "duplicate",
                       "--of-instance", a["instanceId"])
        self.assertEqual(b["duplicateOf"], a["instanceId"])
        self.assertNotEqual(b["sessionUuid"], a["sessionUuid"])
        snap = self.verb_json("container-state")
        self.assertEqual(len(snap["instances"]), 2)
        self.assertEqual(snap["displayed"], b["instanceId"])

    def test_close_falls_back_to_remaining_instance(self):
        a = self.admit("conversation")
        b = self.admit("preflight")
        self.verb_json("container-admit", "close",
                       "--instance", b["instanceId"])
        snap = self.verb_json("container-state")
        self.assertEqual(snap["displayed"], a["instanceId"])
        states = {i["instanceId"]: i["state"]
                  for i in snap["instances"]}
        self.assertEqual(states[b["instanceId"]], "closed")

    # ---- the session read (founder consequence) ----

    def test_session_timeline_is_ordered_and_exclusive(self):
        a = self.admit("conversation")
        b = self.admit("preflight")
        self.verb_json("container-receipt", "--session",
                       a["sessionUuid"], "--act", "capture",
                       "--surface", "conversation",
                       "--summary", "capture landed")
        self.verb_json("container-receipt", "--session",
                       b["sessionUuid"], "--act", "detach",
                       "--surface", "preflight",
                       "--summary", "detached b")
        self.verb_json("container-receipt", "--session",
                       a["sessionUuid"], "--act", "ask",
                       "--surface", "conversation",
                       "--summary", "asked a question")
        self.verb_json("container-admit", "close",
                       "--instance", a["instanceId"])
        timeline = self.verb_json("container-state", "session",
                                  a["sessionUuid"])
        self.assertTrue(timeline["found"])
        acts = [e["act"] for e in timeline["events"]]
        self.assertEqual(acts, ["admit", "capture", "ask",
                                "close"])
        seqs = [e["seq"] for e in timeline["events"]]
        self.assertEqual(seqs, sorted(seqs))
        other = self.verb_json("container-state", "session",
                               b["sessionUuid"])
        self.assertEqual([e["act"] for e in other["events"]],
                         ["admit", "detach"])
        # Every record under A carries the pullable field.
        with open(os.path.join(self.state, "records.jsonl"),
                  encoding="utf-8") as fh:
            records = [json.loads(l) for l in fh if l.strip()]
        a_records = [r for r in records
                     if r.get("sessionUuid") == a["sessionUuid"]]
        self.assertEqual(len(a_records), 4)
        self.assertTrue(all(r["sessionUuid"] == a["sessionUuid"]
                            for r in a_records))
        # The mem mirror saw the same session UUID.
        with open(self.mem_log, encoding="utf-8") as fh:
            self.assertIn(a["sessionUuid"], fh.read())

    def test_session_timeline_unknown_uuid_is_empty_not_error(self):
        timeline = self.verb_json(
            "container-state", "session",
            "559efef5-d8cd-8000-8200-0341203e5c3f")
        self.assertFalse(timeline["found"])
        self.assertEqual(timeline["count"], 0)

    # ---- discovery regression on the real trees (v0.2.0) ----

    def test_discovery_regression_real_trees(self):
        # The founder's device finding (2026-12-02 ~23:39 PT):
        # the box's State view listed somacomarchy.conversation
        # as "no chat-surface.json — not a registered surface"
        # even though conversation ships a registration. This
        # test runs discovery against the REAL conversation and
        # preflight trees (copied into an installed layout): if
        # both admit, discovery is correct against current
        # trees and the box symptom comes from the installed
        # copy, not the scan. (The registration entered
        # conversation's repo in v0.4.0; a pre-0.4.0 installed
        # copy has no chat-surface.json at all — the stale-copy
        # shape is exercised in test_fleet_view_states below.)
        copied = []
        for name, surface in (("conversation-panel",
                               "conversation"),
                              ("preflight-panel", "preflight")):
            tree = os.path.join(ROOT, "..", name)
            reg_path = os.path.join(tree, "chat-surface.json")
            man_path = os.path.join(tree, "manifest.json")
            if not (os.path.isfile(reg_path)
                    and os.path.isfile(man_path)):
                continue
            with open(reg_path, encoding="utf-8") as fh:
                reg = json.load(fh)
            content = reg["container"]["content"]
            if not os.path.isfile(os.path.join(tree, content)):
                continue
            dest = os.path.join(self.plugins,
                                "somacomarchy." + surface)
            for fname in ("manifest.json", "chat-surface.json",
                          content):
                shutil.copy(os.path.join(tree, fname),
                            os.path.join(dest, fname))
            copied.append(surface)
        if not copied:
            self.skipTest("real fleet trees not present "
                          "beside this tree")
        probe = self.verb_json("container-probe")
        admitted = {s["surface"]: s for s in probe["surfaces"]}
        for surface in copied:
            self.assertIn(surface, admitted)
            self.assertTrue(admitted[surface]["contentPath"]
                            .endswith("Content.qml"))

    # ---- the fleet view (God's View, v0.2.0) ----

    def _fleet_fixture(self):
        plugin(self.plugins, "somacomarchy.forma",
               "somacomarchy.forma", None, content=False)
        plugin(self.plugins, "somacomarchy.manager",
               "somacomarchy.manager", None, content=False)
        plugin(self.plugins, "yakumy.station",
               "yakumy.station", None, content=False)
        base = "https://github.com/SoMaCoSF/omarchy-"
        index = [
            {"id": "somacomarchy.conversation",
             "name": "Conversation", "version": "0.4.3",
             "repo": base + "conversation",
             "install": "omarchy plugin add " + base
                        + "conversation --enable"},
            {"id": "somacomarchy.preflight",
             "name": "Preflight", "version": "0.2.4",
             "repo": base + "preflight",
             "install": "omarchy plugin add " + base
                        + "preflight --enable"},
            {"id": "somacomarchy.forma", "name": "Forma",
             "version": "0.3.0", "repo": base + "forma",
             "install": "omarchy plugin add " + base
                        + "forma --enable"},
            {"id": "somacomarchy.manager", "name": "Manager",
             "version": "0.1.1", "repo": base + "manager",
             "install": "omarchy plugin add " + base
                        + "manager --enable"},
            {"id": "somacomarchy.tessera", "name": "Tessera",
             "version": "0.12.0", "repo": base + "tessera",
             "install": "omarchy plugin add " + base
                        + "tessera --enable"},
            {"id": "somacomarchy.container",
             "name": "Container", "version": "0.2.0",
             "repo": base + "container",
             "install": "omarchy plugin add " + base
                        + "container --enable"},
            {"id": "somacomarchy.imbue-seat",
             "name": "Imbue Seat", "version": "1.0.0",
             "repo": None, "install": None},
        ]
        path = os.path.join(self.tmp, "fleet-index.json")
        write(path, json.dumps(index))
        self.env["CONTAINER_FLEET_INDEX"] = path

    def _runner_stub(self):
        log = os.path.join(self.tmp, "runner.log")
        stub = os.path.join(self.tmp, "runner-stub")
        write(stub, "#!/bin/sh\necho \"$1\" >> %s\n" % log)
        os.chmod(stub, 0o755)
        self.env["CONTAINER_FLEET_RUNNER"] = stub
        return log

    def _wait_log(self, path, needle, timeout=5.0):
        import time as _time
        deadline = _time.time() + timeout
        while _time.time() < deadline:
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as fh:
                    if needle in fh.read():
                        return True
            _time.sleep(0.05)
        return False

    def test_fleet_view_states(self):
        self._fleet_fixture()
        probe = self.verb_json("container-probe")
        rows = {r["panelId"]: r for r in probe["fleet"]}
        self.assertEqual(rows["somacomarchy.container"]["state"],
                         "host")
        self.assertEqual(rows["somacomarchy.conversation"]
                         ["state"], "registered")
        self.assertEqual(rows["somacomarchy.preflight"]
                         ["state"], "registered")
        # The stale-copy shape: an installed tree with no
        # chat-surface.json at all (a pre-registration copy,
        # the box's conversation) reads installed-unregistered
        # with the missing file named.
        forma = rows["somacomarchy.forma"]
        self.assertEqual(forma["state"],
                         "installed-unregistered")
        self.assertIn("no chat-surface.json", forma["reason"])
        self.assertEqual(rows["somacomarchy.tessera"]["state"],
                         "not-installed")
        self.assertEqual(rows["somacomarchy.imbue-seat"]
                         ["state"], "package-route")
        station = rows["yakumy.station"]
        self.assertEqual(station["state"],
                         "installed-unregistered")
        self.assertTrue(station["thirdParty"])
        self.assertIn("no chat-surface.json",
                      station["reason"])
        # Every row carries its Fleet-seat action (v0.3.1):
        # the act it offers, or the why-not where none exists.
        self.assertIsNone(rows["somacomarchy.container"]
                          ["action"]["kind"])
        self.assertIn("host itself",
                      rows["somacomarchy.container"]
                      ["action"]["whyNot"])
        self.assertEqual(rows["somacomarchy.conversation"]
                         ["action"]["kind"], "admit")
        self.assertEqual(rows["somacomarchy.preflight"]
                         ["action"]["kind"], "admit")
        self.assertEqual(rows["somacomarchy.forma"]
                         ["action"]["kind"], "update")
        self.assertEqual(rows["somacomarchy.tessera"]
                         ["action"]["kind"], "install")
        seat = rows["somacomarchy.imbue-seat"]["action"]
        self.assertIsNone(seat["kind"])
        self.assertIn("package route", seat["whyNot"])
        # A third-party row with no tracked repo offers no
        # act, and the why-not says why.
        self.assertIsNone(station["action"]["kind"])
        self.assertIn("no fleet repo", station["action"]
                      ["whyNot"])
        # Admission moves a registered row to admitted, live.
        inst = self.admit("conversation")
        probe = self.verb_json("container-probe")
        rows = {r["panelId"]: r for r in probe["fleet"]}
        conv = rows["somacomarchy.conversation"]
        self.assertEqual(conv["state"], "admitted")
        self.assertEqual(conv["instances"],
                         [inst["instanceId"]])
        self.assertEqual(conv["action"]["kind"], "open")

    # ---- the index refresh (v0.5.2) ----

    def _live_index(self, version):
        path = os.path.join(self.tmp, "live-index.json")
        write(path, json.dumps([
            {"id": "somacomarchy.conversation",
             "name": "Conversation", "version": version,
             "repo": "https://github.com/SoMaCoSF/"
                     "omarchy-conversation",
             "install": "omarchy plugin add "
                        "https://github.com/SoMaCoSF/"
                        "omarchy-conversation --enable"}]))
        return path

    def test_fleet_index_fetch_on_run(self):
        # No env pin: the probe fetches the live index on run,
        # grades against it, and caches it in the state dir.
        live = self._live_index("9.9.9")
        self.env["CONTAINER_FLEET_INDEX_URL"] = "file://" + live
        probe = self.verb_json("container-probe")
        self.assertEqual(probe["fleetIndex"]["source"],
                         "fetched")
        self.assertFalse(probe["fleetIndex"]["stale"])
        rows = {r["panelId"]: r for r in probe["fleet"]}
        conv = rows["somacomarchy.conversation"]
        self.assertEqual(conv["indexVersion"], "9.9.9")
        cache = os.path.join(self.state,
                             "fleet-index-cache.json")
        with open(cache, encoding="utf-8") as fh:
            cached = json.load(fh)
        self.assertEqual(cached["entries"][0]["version"],
                         "9.9.9")
        self.assertTrue(cached["fetchedAt"])

    def test_fleet_index_stale_cache_on_fetch_failure(self):
        # The fetch fails; the cache answers, graded stale,
        # with its fetch time carried.
        cache = os.path.join(self.state,
                             "fleet-index-cache.json")
        write(cache, json.dumps({
            "fetchedAt": "2026-12-01T00:00:00+00:00",
            "entries": [
                {"id": "somacomarchy.conversation",
                 "name": "Conversation", "version": "8.8.8",
                 "repo": "https://github.com/SoMaCoSF/"
                         "omarchy-conversation",
                 "install": "omarchy plugin add "
                            "https://github.com/SoMaCoSF/"
                            "omarchy-conversation --enable"}]}))
        self.env["CONTAINER_FLEET_INDEX_URL"] = \
            "file://" + os.path.join(self.tmp, "no-such.json")
        probe = self.verb_json("container-probe")
        self.assertEqual(probe["fleetIndex"]["source"],
                         "cache")
        self.assertTrue(probe["fleetIndex"]["stale"])
        self.assertEqual(probe["fleetIndex"]["fetchedAt"],
                         "2026-12-01T00:00:00+00:00")
        self.assertIn("fetch failed",
                      probe["fleetIndex"]["reason"])
        rows = {r["panelId"]: r for r in probe["fleet"]}
        self.assertEqual(
            rows["somacomarchy.conversation"]["indexVersion"],
            "8.8.8")

    def test_fleet_index_stale_shipped_on_total_failure(self):
        # No cache either: the shipped snapshot answers,
        # graded stale — never a silent old read (the box's
        # conversation 0.4.5-vs-0.4.6 defect).
        self.env["CONTAINER_FLEET_INDEX_URL"] = \
            "file://" + os.path.join(self.tmp, "no-such.json")
        probe = self.verb_json("container-probe")
        self.assertEqual(probe["fleetIndex"]["source"],
                         "shipped")
        self.assertTrue(probe["fleetIndex"]["stale"])
        self.assertTrue(probe["fleet"])

    def test_fleet_index_override_never_fetches(self):
        # An env-pinned index is the operator's word: no fetch
        # is attempted (the URL is unusable and never read),
        # and the grade is not stale.
        self._fleet_fixture()
        self.env["CONTAINER_FLEET_INDEX_URL"] = \
            "file://" + os.path.join(self.tmp, "no-such.json")
        probe = self.verb_json("container-probe")
        self.assertEqual(probe["fleetIndex"]["source"],
                         "override")
        self.assertFalse(probe["fleetIndex"]["stale"])

    def test_fleet_act_install_and_package(self):
        self._fleet_fixture()
        log = self._runner_stub()
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.tessera")
        self.assertTrue(out["ran"])
        self.assertEqual(out["act"], "install")
        self.assertTrue(self._wait_log(
            log, "omarchy plugin add "
                 "https://github.com/SoMaCoSF/omarchy-tessera "
                 "--enable"))
        with open(os.path.join(self.state, "records.jsonl"),
                  encoding="utf-8") as fh:
            self.assertIn("fleet-install", fh.read())
        # A package-route row issues no command.
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.imbue-seat")
        self.assertFalse(out["offered"])
        self.assertIn("package route", out["reason"])
        # A third-party row with no tracked repo offers nothing.
        out = self.verb_json("container-fleet", "act",
                             "yakumy.station")
        self.assertFalse(out["offered"])
        with open(log, encoding="utf-8") as fh:
            self.assertEqual(len(fh.read().strip().split("\n")),
                             1)

    def test_fleet_act_update_offer_and_refusal(self):
        self._fleet_fixture()
        log = self._runner_stub()
        # Forma's installed tree gains its update verb, and its
        # published repo (the raw-template fixture) carries a
        # container registration the installed copy predates.
        verb = os.path.join(self.plugins, "somacomarchy.forma",
                            "bin", "forma-update")
        write(verb, "#!/bin/sh\nexit 0\n")
        os.chmod(verb, 0o755)
        raw_dir = os.path.join(self.tmp, "raw", "SoMaCoSF",
                               "omarchy-forma")
        write(os.path.join(raw_dir, "chat-surface.json"),
              json.dumps({
                  "surface": "forma", "displayName": "Forma",
                  "container": {"content": "Content.qml",
                                "capabilities": ["detach"]}}))
        self.env["CONTAINER_RAW_TEMPLATE"] = \
            "file://" + os.path.join(
                self.tmp, "raw", "{owner}", "{repo}",
                "chat-surface.json")
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.forma")
        self.assertTrue(out["ran"])
        self.assertEqual(out["act"], "update")
        self.assertTrue(out["command"].endswith(
            "bin/forma-update"))
        self.assertTrue(self._wait_log(log, "forma-update"))
        # Manager's published repo (no fixture file) carries no
        # registration: cannot be hosted, nothing offered.
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.manager")
        self.assertFalse(out["offered"])
        self.assertIn("cannot be hosted", out["reason"])
        with open(log, encoding="utf-8") as fh:
            self.assertEqual(len(fh.read().strip().split("\n")),
                             1)

    def test_fleet_act_admit_open_and_host(self):
        self._fleet_fixture()
        # A dry-run admit names the verb and changes nothing.
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.preflight",
                             "--dry-run")
        self.assertEqual(out["act"], "admit")
        self.assertFalse(out["ran"])
        self.assertIn("container-admit admit", out["command"])
        probe = self.verb_json("container-probe")
        rows = {r["panelId"]: r for r in probe["fleet"]}
        self.assertEqual(rows["somacomarchy.preflight"]
                         ["state"], "registered")
        # Act on a registered row admits it — the admission
        # lands, the instance is displayed, and both the
        # admission record and the fleet-admit receipt exist.
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.conversation")
        self.assertTrue(out["ran"])
        self.assertEqual(out["act"], "admit")
        self.assertTrue(out["instanceId"])
        self.assertTrue(out["sessionUuid"])
        probe = self.verb_json("container-probe")
        self.assertEqual(probe["displayed"], out["instanceId"])
        rows = {r["panelId"]: r for r in probe["fleet"]}
        self.assertEqual(rows["somacomarchy.conversation"]
                         ["state"], "admitted")
        with open(os.path.join(self.state, "records.jsonl"),
                  encoding="utf-8") as fh:
            log = fh.read()
        self.assertIn('"fleet-admit"', log)
        self.assertIn('"admit"', log)
        # Act on the now-admitted row opens it (displays its
        # instance) and receipts the fleet-open.
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.conversation")
        self.assertTrue(out["ran"])
        self.assertEqual(out["act"], "open")
        self.assertEqual(out["instanceId"],
                         probe["displayed"])
        with open(os.path.join(self.state, "records.jsonl"),
                  encoding="utf-8") as fh:
            self.assertIn('"fleet-open"', fh.read())
        # The host row offers nothing, with the reason named.
        out = self.verb_json("container-fleet", "act",
                             "somacomarchy.container")
        self.assertFalse(out["offered"])
        self.assertIn("host itself", out["reason"])

    def test_fleet_seat_structure(self):
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        # The Fleet seat: its own button in declared seat
        # order (Content, State, Fleet, Settings, Docs), its
        # own view over the probe's fleet rows, and the row
        # act dispatch through bin/container-fleet act.
        self.assertIn('text: "Fleet"', src)
        self.assertIn('root.showSeat("fleet")', src)
        self.assertIn('visible: root.view === "fleet"', src)
        self.assertIn('id: fleetCol', src)
        self.assertIn("model: probe.fleet", src)
        self.assertIn("root.fleetRowAct(modelData)", src)
        self.assertIn("modelData.action", src)
        order = [src.index('text: "%s"' % name) for name in
                 ("Content", "State", "Fleet", "Settings",
                  "Docs")]
        self.assertEqual(order, sorted(order))
        # The seat chords are wired in the same declared
        # order, in the container's Ctrl+Alt family.
        for n, seat in enumerate(
                ("content", "state", "fleet", "settings",
                 "docs"), start=1):
            self.assertIn('"Ctrl+Alt+Shift+%d"' % n, src)
            self.assertIn('root.showSeat("%s")' % seat, src)
        # keys.json (the shipped global map) declares the
        # same five seat chords, in the same order.
        keys = json.loads(open(os.path.join(
            ROOT, "keys.json"), encoding="utf-8").read())
        seat_entries = [k for k in keys["keys"]
                        if k["action"]
                        == "container.selectSeat"]
        self.assertEqual([k["key"] for k in seat_entries],
                         ["Ctrl+Alt+Shift+%d" % n
                          for n in range(1, 6)])
        self.assertTrue(all("seat" in k["gloss"].lower()
                            for k in seat_entries))

    def test_settings_seat_structure(self):
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn('text: "Settings"', src)
        self.assertIn('text: "Docs"', src)
        self.assertIn('root.showSeat("settings")', src)
        self.assertIn('id: settingsCol', src)
        self.assertIn('id: docsCol', src)
        # The settings controls live in the settings seat, not
        # in the State column.
        self.assertLess(src.index("id: stateCol"),
                        src.index("id: settingsCol"))
        self.assertGreater(src.index("Settings — panel "
                                     "controls"),
                           src.index("id: settingsCol"))
        self.assertGreater(src.index("Docs — the files"),
                           src.index("id: docsCol"))

    # ---- settings ----

    def test_settings_roundtrip_and_unknown_key_refused(self):
        self.verb_json("container-state", "set", "captureDir",
                       "/tmp/caps")
        got = self.verb_json("container-state", "get",
                             "captureDir")
        self.assertEqual(got["captureDir"], "/tmp/caps")
        self.verb_json("container-state", "set", "nope", "x",
                       expect=1)

    # ---- artifacts ----

    def test_artifact_door_lists_reads_exports(self):
        folder = os.path.join(self.state_home, "omarchy",
                              "preflight")
        write(os.path.join(folder, "runs.jsonl"),
              '{"run": 1}\n{"run": 2}\n')
        listed = self.verb_json("container-artifacts",
                                "--surface", "preflight")
        names = {a["name"] for a in listed["artifacts"]}
        self.assertIn("runs.jsonl", names)
        read = self.verb_json("container-artifacts",
                              "--surface", "preflight", "read",
                              "runs.jsonl")
        self.assertIn('"run": 2', read["text"])
        self.verb_json("container-state", "set", "exportDir",
                       os.path.join(self.tmp, "exports"))
        out = self.verb_json("container-artifacts",
                             "--surface", "preflight", "export",
                             "runs.jsonl")
        self.assertTrue(os.path.isfile(out["exportedTo"]))

    # ---- update check degrades, never crashes ----

    def test_update_check_prints_typed_state(self):
        self.env["CONTAINER_REPO_URL"] = \
            "https://invalid.example.invalid/omarchy-container"
        self.env["CONTAINER_UPDATE_RAW_URL"] = \
            "https://invalid.example.invalid/manifest.json"
        proc = self.run_verb("container-update-check", expect=0)
        out = json.loads(proc.stdout)
        self.assertIn(out["state"], ("current", "available",
                                     "ahead", "unknown"))

    # ---- the widget language (§11, v0.3.0) ----

    def _write_preflight_run(self, **extra):
        run = {"verdict": "NOT READY — 2 required item(s) "
                          "MISSING",
               "checkedAt": datetime.now().astimezone()
               .isoformat(timespec="seconds")}
        run.update(extra)
        folder = os.path.join(self.state_home, "omarchy",
                              "preflight")
        write(os.path.join(folder, "last-run.json"),
              json.dumps(run))

    def _fleet_widget(self, probe, wid):
        for w in probe["widgets"]["fleet"]:
            if w["id"] == wid:
                return w
        self.fail("no fleet widget %s" % wid)

    def _serve_stub(self, dirname, plugin_id, bin_name, payload,
                    version=None):
        root = plugin(self.plugins, dirname, plugin_id, None,
                      content=False)
        if version:
            write(os.path.join(root, "manifest.json"),
                  json.dumps({"id": plugin_id,
                              "version": version,
                              "name": dirname}))
        stub = os.path.join(root, "bin", bin_name)
        write(stub, "#!/bin/sh\necho '%s'\n"
              % json.dumps(payload))
        os.chmod(stub, 0o755)
        return root

    def test_widgets_resolve_against_real_sources(self):
        self._fleet_fixture()
        self._write_preflight_run()
        self._serve_stub("somacomarchy.tessera",
                         "somacomarchy.tessera", "tessera-probe",
                         {"server": {"up": True}},
                         version="0.12.0")
        self._serve_stub("somacomarchy.removeyourdata",
                         "somacomarchy.removeyourdata",
                         "ryd-probe",
                         {"server": {"up": False, "port": 8765}},
                         version="0.5.0")
        self.admit("conversation")
        probe = self.verb_json("container-probe")
        # Updates pending, from the fixture index graded
        # against the fixture installs: conversation 0.0.1 <
        # 0.4.3, preflight 0.0.1 < 0.2.4, forma 0.0.1 < 0.3.0,
        # manager 0.0.1 < 0.1.1 — four. Tessera is current,
        # RYD has no index row to grade against.
        updates = self._fleet_widget(probe, "updates")
        self.assertEqual(updates["grade"], "ok")
        self.assertEqual(updates["text"], "4")
        # The services tally: tessera up, RYD down.
        services = self._fleet_widget(probe, "services")
        self.assertEqual(services["grade"], "ok")
        self.assertEqual(services["text"], "1/2 up")
        legs = {l["name"]: l["state"]
                for l in services["legs"]}
        self.assertEqual(legs["tessera"], "up")
        self.assertEqual(legs["removeyourdata"], "down")
        # No heals in the run: the absence is the reading.
        heal = self._fleet_widget(probe, "last-heal")
        self.assertEqual(heal["grade"], "absent")
        self.assertEqual(heal["text"], "none recorded")
        # The activity series: 24 hourly buckets over the
        # record log; the admission's session-bearing records
        # are in it, and the points sum to the face total.
        activity = self._fleet_widget(probe, "activity")
        self.assertEqual(len(activity["points"]), 24)
        self.assertEqual(sum(activity["points"]),
                         int(activity["text"]))
        self.assertGreaterEqual(int(activity["text"]), 1)
        # Surface widgets: conversation counts its one open
        # instance; preflight states its last verdict.
        surf = {s["surface"]: s for s in probe["surfaces"]}
        sessions = surf["conversation"]["widgets"][0]
        self.assertEqual(sessions["grade"], "ok")
        self.assertEqual(sessions["text"], "1")
        verdict = surf["preflight"]["widgets"][0]
        self.assertEqual(verdict["grade"], "ok")
        self.assertEqual(verdict["short"], "NOT READY")
        # The malformed entry is a stated problem, and the
        # surface is admitted regardless.
        problems = "\n".join(
            surf["preflight"]["widgetsProblems"])
        self.assertIn("sourceless", problems)
        self.assertIn("lacks source", problems)

    def test_widget_heal_reading_and_stale_grade(self):
        self._write_preflight_run(
            heals=[{"id": "cargo", "after": "PASS"}])
        probe = self.verb_json("container-probe")
        heal = self._fleet_widget(probe, "last-heal")
        self.assertEqual(heal["grade"], "ok")
        self.assertIn("cargo", heal["text"])
        self.assertIn("PASS", heal["text"])
        # A run three days old grades its verdict widget
        # stale — stated on the face, value still shown.
        old = (datetime.now().astimezone()
               - timedelta(days=3)).isoformat(timespec="seconds")
        self._write_preflight_run(checkedAt=old)
        probe = self.verb_json("container-probe")
        surf = {s["surface"]: s for s in probe["surfaces"]}
        verdict = surf["preflight"]["widgets"][0]
        self.assertEqual(verdict["grade"], "stale")
        self.assertEqual(verdict["short"], "NOT READY")

    def test_widget_unreadable_sources_render_state_words(self):
        plugin(self.plugins, "somacomarchy.widgety",
               "somacomarchy.widgety", {
                   "surface": "widgety",
                   "displayName": "Widgety",
                   "adapter": "bin/widgety-context",
                   "modes": ["plain"], "threadKey": "widgety",
                   "proposalKinds": [],
                   "container": {
                       "content": "Content.qml",
                       "capabilities": ["detach"],
                       "keys": [],
                       "widgets": [
                           {"id": "gone", "type": "state",
                            "source": "state:preflight/"
                                      "absent.json:verdict",
                            "gloss": "a file that is not there"},
                           {"id": "noverb", "type": "count",
                            "source": "verb:somacomarchy."
                                      "widgety/widgety-probe:"
                                      "count",
                            "gloss": "a bin that does not "
                                     "exist"}]}})
        probe = self.verb_json("container-probe")
        surf = {s["surface"]: s for s in probe["surfaces"]}
        self.assertIn("widgety", surf)
        by_id = {w["id"]: w
                 for w in surf["widgety"]["widgets"]}
        self.assertEqual(by_id["gone"]["grade"], "absent")
        self.assertEqual(by_id["gone"]["text"], "not recorded")
        self.assertEqual(by_id["noverb"]["grade"], "absent")
        self.assertEqual(by_id["noverb"]["text"],
                         "not recorded")
        inst = self.admit("widgety")
        self.assertEqual(inst["state"], "open")

    def test_widget_validator_over_shipped_registrations(self):
        # The W8 pass over the registrations this release
        # ships: every declared source resolves in shape
        # against the real trees (a verb source's bin exists
        # in the named plugin's tree). Skips in a bare clone,
        # like the discovery regression.
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "containerlib", os.path.join(BIN, "containerlib.py"))
        lib = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lib)
        parent = os.path.join(ROOT, "..")
        siblings = {}
        for name in os.listdir(parent):
            man = os.path.join(parent, name, "manifest.json")
            if not os.path.isfile(man):
                continue
            try:
                with open(man, encoding="utf-8") as fh:
                    siblings[json.load(fh)["id"]] = \
                        os.path.join(parent, name)
            except (OSError, ValueError, KeyError):
                continue
        # (decl, declaring tree) pairs: a reading decl's
        # sources are checked in shape; a file decl (v0.4.0)
        # is checked against the tree that declares it.
        decls = []
        with open(os.path.join(ROOT, "widgets.json"),
                  encoding="utf-8") as fh:
            decls += [(d, ROOT)
                      for d in json.load(fh)["widgets"]]
        for tree_name in ("omarchy-conversation",
                          "preflight-panel"):
            path = os.path.join(parent, tree_name,
                                "chat-surface.json")
            if not os.path.isfile(path):
                self.skipTest("shipped surface trees not "
                              "present beside this tree")
            with open(path, encoding="utf-8") as fh:
                reg = json.load(fh)
            decls += [(d, os.path.join(parent, tree_name))
                      for d in
                      reg["container"].get("widgets") or []]
        self.assertTrue(decls)
        for decl, base in decls:
            if "file" in decl:
                ok, reason = lib.widget_file_check(decl, base)
                self.assertTrue(ok, "%s: %s"
                                % (decl["file"], reason))
                continue
            for src in decl["source"].split(","):
                ok, reason = lib.widget_source_check(
                    src.strip(), verb_roots=siblings)
                self.assertTrue(ok, "%s: %s" % (src, reason))

    def test_widget_strip_structure(self):
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        self.assertIn("id: widgetStrip", src)
        self.assertIn("stripWidgets", src)
        # The strip's place in the header is the v0.5.1
        # budget's fixed allocation order (this pin
        # supersedes the v0.3.0 placement, which put the
        # strip right of the switcher with the surface
        # verbs in the window row): hex mark, switcher,
        # the SURFACE verbs, the strip, the identity, the
        # CONTAINER verbs (Keys, then Close last).
        header = src[src.index("id: headerRow"):
                     src.index("id: seatRow")]
        self.assertLess(header.index("id: switcher"),
                        header.index('text: "Capture"'))
        self.assertLess(header.index('text: "Capture"'),
                        header.index("id: widgetStrip"))
        self.assertLess(header.index("id: widgetStrip"),
                        header.index("id: identityLine"))
        self.assertLess(header.index("id: identityLine"),
                        header.index('text: "Keys"'))
        self.assertLess(header.index('text: "Keys"'),
                        header.index('text: "Close"'))

    # ---- the file form (§11 W10–W14, v0.4.0) ----

    def _lib(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "containerlib", os.path.join(BIN, "containerlib.py"))
        lib = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lib)
        return lib

    def test_widget_file_form_parsing(self):
        lib = self._lib()
        decls, problems = lib.widget_report([
            {"id": "card", "file": "widgets/card.qml"},
            {"id": "num", "type": "count",
             "source": "instances:conversation",
             "gloss": "sessions open"}])
        self.assertEqual(problems, [])
        self.assertEqual([d["id"] for d in decls],
                         ["card", "num"])
        self.assertEqual(lib.widget_form(decls[0]), "file")
        self.assertEqual(lib.widget_form(decls[1]), "reading")
        # The contained path shapes are refused, stated.
        for bad in ("../escape.qml", "/abs/path.qml",
                    "widgets/notqml.txt", "a/../../b.qml"):
            decls, problems = lib.widget_report(
                [{"id": "bad", "file": bad}])
            self.assertEqual(decls, [], bad)
            self.assertIn("not rendered",
                          "\n".join(problems), bad)
        # A duplicate id across the two forms is refused.
        decls, problems = lib.widget_report([
            {"id": "card", "file": "widgets/card.qml"},
            {"id": "card", "type": "count",
             "source": "instances:conversation",
             "gloss": "again"}])
        self.assertEqual(len(decls), 1)
        self.assertIn("declared twice", "\n".join(problems))
        # resolve_widgets never tries to read a file entry
        # as a reading (it would KeyError on type).
        readings, _ = lib.resolve_widgets(
            [{"id": "card", "file": "widgets/card.qml"}],
            {"fleetRows": [], "instancesData": {"instances": []},
             "records": [], "recordsOk": False})
        self.assertEqual(readings, [])

    def test_widget_file_rows_in_probe(self):
        root = plugin(self.plugins, "somacomarchy.filey",
                      "somacomarchy.filey", {
                          "surface": "filey",
                          "displayName": "Filey",
                          "adapter": "bin/filey-context",
                          "modes": ["plain"],
                          "threadKey": "filey",
                          "proposalKinds": [],
                          "container": {
                              "content": "Content.qml",
                              "capabilities": ["detach"],
                              "keys": [],
                              "widgets": [
                                  {"id": "card",
                                   "file": "widgets/card.qml"},
                                  {"id": "ghost",
                                   "file": "widgets/ghost.qml"}]}})
        write(os.path.join(root, "widgets", "card.qml"),
              "import QtQuick\nItem {}\n")
        probe = self.verb_json("container-probe")
        surf = {s["surface"]: s for s in probe["surfaces"]}
        self.assertIn("filey", surf)
        rows = {r["id"]: r
                for r in surf["filey"]["widgetFiles"]}
        # The present file resolves inside the declaring
        # tree (the artifact door's base rule).
        self.assertEqual(rows["card"]["path"],
                         os.path.join(root, "widgets",
                                      "card.qml"))
        self.assertFalse(rows["card"]["missing"])
        self.assertEqual(rows["card"]["owner"],
                         "somacomarchy.filey")
        # The missing file still gets its row, marked, and
        # the absence is a stated problem — never silent.
        self.assertTrue(rows["ghost"]["missing"])
        problems = "\n".join(surf["filey"]["widgetsProblems"])
        self.assertIn("ghost", problems)
        self.assertIn("not in", problems)
        # The fleet's own file widget rides the same path:
        # widgets.json's fleet-state resolves against THIS
        # tree and exists.
        fleet_rows = {r["id"]: r
                      for r in probe["widgets"]["fleetFiles"]}
        self.assertIn("fleet-state", fleet_rows)
        self.assertEqual(
            fleet_rows["fleet-state"]["path"],
            os.path.join(ROOT, "widgets", "fleet-state.qml"))
        self.assertFalse(fleet_rows["fleet-state"]["missing"])

    def test_widget_file_strip_structure(self):
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        # The strip carries file chips beside the readings,
        # under the panel's shared center.
        self.assertIn("stripWidgetFiles", src)
        self.assertIn("delegate: WidgetFile", src)
        self.assertIn("center: root.widgetCenter", src)
        # The center: the portable subset exact (W11) —
        # names as upstream spells them.
        for name in ("foreground", "accent", "fontFamily",
                     "textFamily", "opened", "openUrl"):
            self.assertIn(name, src)
        self.assertIn('"Liberation Sans"', src)
        # Our additive extensions (W12), named as ours.
        for name in ("sessionUuid", "readings", "surface"):
            self.assertIn(name, src)
        # The host component: the upstream loading
        # mechanism and the fail-on-the-widget faces.
        with open(os.path.join(ROOT, "WidgetFile.qml"),
                  encoding="utf-8") as fh:
            host = fh.read()
        self.assertIn("Qt.createQmlObject", host)
        self.assertIn("a widget has to be an Item", host)
        self.assertIn("neither title", host)
        self.assertIn("widget file not found", host)

    # ---- the loader harness (real QML, rig venv) ----

    def _harness(self, widget, center=None, click=False):
        """Run tests/widget_harness.py under the qml-rig's
        venv python; skip (stated) when the rig is not
        beside this tree — the bare-clone discipline."""
        rig = os.path.normpath(os.path.join(
            ROOT, "..", "qml-rig"))
        py = os.path.join(rig, "venv", "bin", "python")
        if not os.path.isfile(py):
            self.skipTest("qml-rig venv not present beside "
                          "this tree")
        cmd = [py, os.path.join(ROOT, "tests",
                                "widget_harness.py"),
               widget]
        if center is not None:
            cmd += ["--center", json.dumps(center)]
        if click:
            cmd += ["--click"]
        env = dict(os.environ)
        env["HOME"] = self.tmp
        proc = subprocess.run(cmd, capture_output=True,
                              text=True, env=env, timeout=120)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout + proc.stderr)
        verdict = json.loads(proc.stdout.strip().splitlines()
                             [-1])
        self.assertNotIn("harnessError", verdict,
                         str(verdict))
        return verdict

    def _fixture_widget(self, name):
        return os.path.join(ROOT, "tests", "fixtures",
                            "widgets", name)

    def test_harness_conforming_widget_loads(self):
        v = self._harness(self._fixture_widget("good.qml"))
        self.assertTrue(v["loaded"])
        self.assertEqual(v["faceTitle"], "Good")
        self.assertEqual(v["faceDetail"], "clicks 0")
        self.assertEqual(v["errorText"], "")
        self.assertTrue(v["opens"])
        # titleClicked is wired through the host.
        v = self._harness(self._fixture_widget("good.qml"),
                          click=True)
        self.assertEqual(v["faceDetail"], "clicks 1")

    def test_harness_broken_widget_renders_its_error(self):
        v = self._harness(self._fixture_widget("broken.qml"))
        self.assertFalse(v["loaded"])
        self.assertIn("line ", v["errorText"])
        self.assertEqual(v["faceTitle"], "")

    def test_harness_nonconforming_widgets_state_it(self):
        v = self._harness(self._fixture_widget("faceless.qml"))
        self.assertFalse(v["loaded"])
        self.assertIn("neither title nor detail",
                      v["errorText"])
        v = self._harness(self._fixture_widget("notitem.qml"))
        self.assertFalse(v["loaded"])
        self.assertIn("a widget has to be an Item",
                      v["errorText"])

    def test_harness_foreign_widget_loads_on_subset(self):
        v = self._harness(self._fixture_widget("foreign.qml"))
        self.assertTrue(v["loaded"])
        self.assertEqual(v["faceTitle"], "Foreign")
        # center.opened resolved through the host chain.
        self.assertEqual(v["faceDetail"], "seen")
        v = self._harness(self._fixture_widget("foreign.qml"),
                          center={"opened": False})
        self.assertEqual(v["faceDetail"], "covered")

    def test_harness_readings_arrive_with_grade(self):
        v = self._harness(
            self._fixture_widget("readings.qml"),
            center={"readings": {"updates": {
                "id": "updates", "type": "count",
                "grade": "stale", "text": "3"}}})
        self.assertTrue(v["loaded"])
        self.assertEqual(v["faceTitle"], "3")
        self.assertEqual(v["faceDetail"], "grade stale")

    def test_harness_upstream_weather_unmodified(self):
        # The compatibility proof (W14): kosmosoid's
        # weather file, byte-identical to its pin (sha256
        # in widgets/README.md), loads in this host.
        # opened=false keeps it off the network; its
        # settings read falls back in the harness (the
        # Quickshell.env stub), so the face is its own
        # fallback place.
        path = os.path.join(ROOT, "widgets", "weather.qml")
        import hashlib
        with open(path, "rb") as fh:
            self.assertEqual(
                hashlib.sha256(fh.read()).hexdigest(),
                "8b8a82d859cbc1b03ab429a2484cbf2a419aded"
                "318fc220b22876385231a84dc")
        v = self._harness(path, center={"opened": False})
        self.assertTrue(v["loaded"], str(v))
        self.assertEqual(v["faceTitle"], "Weather")
        self.assertEqual(v["faceDetail"], "Amsterdam")
        self.assertTrue(v["opens"])

    def test_harness_our_fleet_state_widget(self):
        v = self._harness(
            os.path.join(ROOT, "widgets", "fleet-state.qml"),
            center={"readings": {
                "updates": {"id": "updates", "type": "count",
                            "grade": "ok", "text": "6"},
                "services": {"id": "services", "type": "tally",
                             "grade": "ok", "text": "2/2 up"},
                "last-heal": {"id": "last-heal",
                              "type": "state",
                              "grade": "absent",
                              "text": "none recorded",
                              "short": "none recorded"}}})
        self.assertTrue(v["loaded"], str(v))
        self.assertEqual(v["faceTitle"], "6 updates pending")
        self.assertIn("services 2/2 up", v["faceDetail"])
        # The absent grade's state word rides the face —
        # the reading rule, through a file widget.
        self.assertIn("heal none recorded", v["faceDetail"])

    def test_header_layout_structure(self):
        # The v0.3.2 guards for the device defect of
        # 2026-12-03 ~00:31 PT: the unconstrained strip plus
        # the floored-by-nothing identity line collapsed the
        # identity to a one-character column whose height
        # pushed the seats and the content out of the window.
        # These pin STRUCTURE, not pixels — QML rendering
        # stays box-verified only.
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        # The header row is the root column's first item and
        # the seat row its second: nothing renders above the
        # header, and the seats directly follow it.
        col = src.index("ColumnLayout {")
        hdr = src.index("id: headerRow")
        seats = src.index("id: seatRow")
        self.assertLess(col, hdr)
        self.assertLess(hdr, seats)
        header = src[hdr:seats]
        # The header row itself carries a height cap.
        self.assertIn("Layout.maximumHeight", header)
        # The identity line: fillWidth (the flexible
        # element) WITH a minimum width, single-line, and a
        # one-line height cap — it clips, it never wraps
        # into a column and never collapses to a sliver.
        ident = src[src.index("id: identityLine"):seats]
        self.assertIn("Layout.fillWidth: true", ident)
        self.assertIn("Layout.minimumWidth", ident)
        self.assertIn("Layout.maximumHeight", ident)
        self.assertIn("wrapMode: TextEdit.NoWrap", ident)
        self.assertNotIn("wrapMode: TextEdit.Wrap\n", ident)
        # The strip's chips: both TextEdits width-capped,
        # height-capped, and single-line.
        strip = src[src.index("id: widgetStrip"):
                    src.index("id: identityLine")]
        self.assertGreaterEqual(
            strip.count("Layout.maximumWidth"), 2)
        self.assertGreaterEqual(
            strip.count("Layout.maximumHeight"), 2)
        self.assertGreaterEqual(
            strip.count("wrapMode: TextEdit.NoWrap"), 2)
        # The seat row is unconditional chrome: no visible
        # binding on the row itself (its only conditional
        # child is the notice text, which is content, not
        # the row).
        row_head = src[seats:src.index('text: "Content"',
                                        seats)]
        self.assertNotIn("visible:", row_head)

    def test_switcher_no_popup_class(self):
        # v0.4.1: the popup class is removed, structurally.
        # The ComboBox popup is a separate surface whose
        # geometry the shell derives from layout state — on
        # the founder's box it rendered as a giant empty
        # rectangle over the panel (2026-12-03 ~00:37 PT),
        # and the offscreen rig reproduced the class (the
        # settings ComboBox's popup ballooning off a hidden
        # seat). No ComboBox type may be declared anywhere
        # in the panel; the switcher is a toggle button and
        # an in-layout list.
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("ComboBox {", src)
        self.assertNotIn("ItemDelegate", src)
        # The toggle: a Button carrying the switcher id, its
        # label read from the same model the ComboBox used,
        # its click flipping the open state.
        sw = src.index("id: switcher\n")
        self.assertIn("Button {", src[max(0, sw - 200):sw])
        self.assertIn("property bool switcherOpen", src)
        self.assertIn("root.switcherOpen = !root.switcherOpen",
                      src)
        self.assertIn("root.switcherLabels[root.switcherIndex]",
                      src)
        # The list: in the layout (after the seat row, before
        # the content view), visible only while open, rows
        # over the same targets model, picks through the
        # same dispatch the ComboBox used.
        lst = src.index("id: switcherList\n")
        self.assertLess(src.index("id: seatRow\n"), lst)
        self.assertLess(lst, src.index("---------- content view"))
        region = src[lst:src.index("---------- content view")]
        self.assertIn("visible: root.switcherOpen", region)
        self.assertIn("model: root.switcherTargets", region)
        self.assertIn("root.switcherPicked(index)", region)
        self.assertIn("Layout.maximumHeight", region)
        # A pick closes the list.
        picked = src[src.index("function switcherPicked"):
                     src.index("function duplicateDisplayed")]
        self.assertIn("root.switcherOpen = false", picked)

    def test_seat_row_and_strip_constraints(self):
        # v0.4.1: the constraint treatment, completed. The
        # seat buttons carry minimum-width floors (they can
        # never be squeezed to the clipped "Co…" the founder
        # saw under the popup), the notice is height-capped,
        # and the widget strip is capped as a whole (the
        # rig's 1280-wide render of v0.3.2 showed its
        # uncapped total pushing the header verbs off the
        # window's edge).
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        seats = src[src.index("id: seatRow\n"):
                    src.index("id: switcherList\n")]
        self.assertGreaterEqual(
            seats.count("Layout.minimumWidth: implicitWidth"),
            5)
        self.assertIn("Layout.maximumHeight", seats)
        strip = src[src.index("id: widgetStrip"):
                    src.index("id: identityLine")]
        self.assertIn("Layout.maximumWidth", strip)
        # The header verbs carry the same floors.
        header = src[src.index("id: headerRow"):
                     src.index("id: seatRow\n")]
        self.assertGreaterEqual(
            header.count("Layout.minimumWidth: implicitWidth"),
            5)

    def test_open_lands_on_fleet_seat(self):
        # A generic open lands on the Fleet seat (v0.3.2):
        # no invocation carries a target instance (the bar
        # toggles with no payload, the door summons with
        # "{}"), so open() itself selects the seat. The
        # in-panel fleet acts keep their Content landing.
        with open(os.path.join(ROOT, "Panel.qml"),
                  encoding="utf-8") as fh:
            src = fh.read()
        start = src.index("function open(payloadJson)")
        body = src[start:src.index("function close()", start)]
        self.assertIn('root.showSeat("fleet")', body)
        self.assertIn('root.view = "content"', src)

    # ---- tree shape ----

    def test_manifest_and_entry_points(self):
        manifest = json.loads(open(os.path.join(
            ROOT, "manifest.json"), encoding="utf-8").read())
        self.assertEqual(manifest["id"], "somacomarchy.container")
        for entry in manifest["entryPoints"].values():
            self.assertTrue(os.path.isfile(os.path.join(
                ROOT, entry)), entry)
        keys = json.loads(open(os.path.join(
            ROOT, "keys.json"), encoding="utf-8").read())
        # keys.json is the shipped copy of the SOM-DOC-11058
        # global map: the stamp rides the file, every entry
        # carries the full shape at global scope.
        self.assertEqual(keys["stamp"], "SOM-DOC-11058")
        self.assertEqual(len(keys["keys"]), 18)
        for entry in keys["keys"]:
            self.assertTrue(entry["key"] and entry["action"]
                            and entry["gloss"])
            self.assertEqual(entry["scope"], "global")

    def test_qml_delimiter_balance(self):
        def scan(src):
            counts = {"{": 0, "}": 0, "(": 0, ")": 0,
                      "[": 0, "]": 0}
            i, n = 0, len(src)
            while i < n:
                ch = src[i]
                if ch == "/" and i + 1 < n and src[i + 1] == "/" \
                        and (i == 0 or src[i - 1] != "\\"):
                    # A // right after a backslash is a regex
                    # escape (the fleet's /^file:\/\// idiom),
                    # not a comment.
                    j = src.find("\n", i)
                    i = n if j < 0 else j
                    continue
                if ch in "\"'`":
                    quote = ch
                    i += 1
                    while i < n:
                        if src[i] == "\\":
                            i += 2
                            continue
                        if src[i] == quote:
                            i += 1
                            break
                        i += 1
                    continue
                if ch in counts:
                    counts[ch] += 1
                i += 1
            return counts

        for name in ("Panel.qml", "Service.qml", "Probe.qml",
                     "BarWidget.qml"):
            src = open(os.path.join(ROOT, name),
                       encoding="utf-8").read()
            counts = scan(src)
            for open_c, close_c in (("{", "}"), ("(", ")"),
                                    ("[", "]")):
                self.assertEqual(counts[open_c],
                                 counts[close_c],
                                 "%s: %s vs %s" % (name, open_c,
                                                   close_c))


    # ---- capabilities (§12, v0.5.0 — CP1–CP10) ----

    CAP_ROOM = "11111111-1111-8111-8111-111111111111"
    CAP_MIXED = "22222222-2222-8222-8222-222222222222"
    CAP_CARD = "33333333-3333-8333-8333-333333333333"
    CAP_UNSEALED = "44444444-4444-8444-8444-444444444444"
    CAP_TAMPER = "99999999-9999-8999-8999-999999999999"

    def _agentbox(self):
        """A fixture surface declaring widgets of every
        shape the capability form composes — a clean
        reading, a gated reading, a file widget — and
        capabilities over them, one of them unsealed."""
        root = plugin(self.plugins, "somacomarchy.agentbox",
                      "somacomarchy.agentbox", {
                          "surface": "agentbox",
                          "displayName": "Agentbox",
                          "adapter": "bin/agentbox-context",
                          "modes": ["plain"],
                          "threadKey": "agentbox",
                          "proposalKinds": [],
                          "container": {
                              "content": "Content.qml",
                              "capabilities": [],
                              "artifacts": [], "keys": [],
                              "widgets": [
                                  {"id": "ping", "type": "count",
                                   "source":
                                       "instances:conversation",
                                   "gloss": "conversations "
                                            "open"},
                                  {"id": "verdict-gated",
                                   "type": "state",
                                   "source": "state:preflight/"
                                             "last-run.json:"
                                             "verdict",
                                   "gloss": "the verdict",
                                   "approvalClass": "gated"},
                                  {"id": "card",
                                   "file": "widgets/card.qml"}],
                              "agentCapabilities": [
                                  {"capabilityId": self.CAP_ROOM,
                                   "name": "read-the-room",
                                   "title": "Read the room",
                                   "detail": "How many "
                                             "conversations "
                                             "are open",
                                   "approvalClass": "clean",
                                   "actions": ["ping"]},
                                  {"capabilityId": self.CAP_MIXED,
                                   "name": "mixed-bag",
                                   "title": "Mixed bag",
                                   "detail": "The room and "
                                             "the verdict",
                                   "approvalClass": "clean",
                                   "actions": ["ping",
                                               "verdict-gated"]},
                                  {"capabilityId": self.CAP_CARD,
                                   "name": "the-card",
                                   "title": "The card",
                                   "detail": "One file widget",
                                   "actions": ["card"]},
                                  {"capabilityId":
                                       self.CAP_UNSEALED,
                                   "name": "unsealed",
                                   "title": "Unsealed",
                                   "detail": "Composes a "
                                             "widget its "
                                             "owner does "
                                             "not declare",
                                   "actions": ["ping",
                                               "ghost"]}]}})
        write(os.path.join(root, "widgets", "card.qml"),
              "import QtQuick\n"
              "Item {\n"
              "  readonly property string title: \"Card\"\n"
              "  readonly property string detail: "
              "\"a fixture card\"\n"
              "}\n")
        return root

    def _records(self):
        path = os.path.join(self.state, "records.jsonl")
        if not os.path.isfile(path):
            return []
        with open(path, encoding="utf-8") as fh:
            return [json.loads(line) for line in fh
                    if line.strip()]

    def _issue(self, agent, *cap_ids):
        return self.verb_json(
            "container-capability", "issue", "--agent", agent,
            "--capabilities", ",".join(cap_ids))

    def test_capability_registry_and_class_max(self):
        self._agentbox()
        out = self.verb_json("container-capability", "list")
        by_name = {c["name"]: c
                   for c in out["capabilities"]}
        # The shipped fleet capability registers beside the
        # fixture surface's.
        self.assertIn("fleet-overview", by_name)
        self.assertEqual(by_name["fleet-overview"]
                         ["effectiveClass"], "clean")
        room = by_name["read-the-room"]
        self.assertEqual(room["effectiveClass"], "clean")
        self.assertFalse(room["classRaised"])
        # The class-max rule (CP7): a gated widget inside a
        # capability declared clean makes the CAPABILITY
        # gated, computed at registration, stated on the
        # record.
        mixed = by_name["mixed-bag"]
        self.assertEqual(mixed["approvalClass"], "clean")
        self.assertEqual(mixed["effectiveClass"], "gated")
        self.assertTrue(mixed["classRaised"])
        parts = {p["id"]: p for p in mixed["actions"]}
        self.assertEqual(parts["verdict-gated"]
                         ["approvalClass"], "gated")
        # Both widget forms compose (CP1).
        card = by_name["the-card"]
        self.assertEqual(card["actions"][0]["form"], "file")
        # Unsealed means unregistered, with the reason
        # stated (CP1).
        self.assertNotIn("unsealed", by_name)
        problems = "\n".join(out["problems"])
        self.assertIn("unsealed", problems)
        self.assertIn("ghost", problems)

    def test_capability_agent_view_hides_composition(self):
        self._agentbox()
        self._issue("agent-1", self.CAP_ROOM)
        out = self.verb_json("container-capability",
                             "manifest", "--agent", "agent-1")
        self.assertEqual(len(out["grants"]), 1)
        grant = out["grants"][0]
        self.assertEqual(grant["capabilityId"], self.CAP_ROOM)
        self.assertEqual(grant["title"], "Read the room")
        # CP5: the composition never crosses to the agent.
        self.assertNotIn("actions", grant)
        self.assertEqual(out["dangling"], [])

    def test_encapsulation_direct_widget_refused(self):
        # THE headline (CP5): an agent holding a capability
        # cannot invoke one of its composed widgets
        # directly — the widget is not addressable outside
        # its capability — while invoking the capability
        # executes the widget as a child of the invocation.
        self._agentbox()
        self._write_preflight_run()
        self.admit("conversation")
        self._issue("agent-1", self.CAP_MIXED)
        proc = self.run_verb("container-capability",
                             "invoke-widget", "verdict-gated",
                             "--agent", "agent-1", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertTrue(refusal["refused"])
        self.assertIn("sealed inside capability",
                      refusal["reason"])
        self.assertIn("mixed-bag", refusal["reason"])
        # The same agent invoking the capability executes
        # both widgets — under the invocation, not under
        # the agent.
        out = self.verb_json("container-capability", "invoke",
                             self.CAP_MIXED, "--agent",
                             "agent-1", "--human-present")
        self.assertTrue(out["invoked"])
        self.assertEqual(len(out["children"]), 2)
        # The agent's view of the children carries no
        # sub-act address (CP5).
        for child in out["children"]:
            self.assertNotIn("widgetId", child)
            self.assertNotIn("id", child)
        records = self._records()
        parents = [r for r in records
                   if r["act"] == "capability-invoke"
                   and r["body"].get("invocationId")
                   == out["invocationId"]]
        self.assertEqual(len(parents), 1)
        children = [r for r in records
                    if r["act"] == "capability-act"
                    and r["body"].get("parentId")
                    == out["invocationId"]]
        self.assertEqual(len(children), 2)
        by_widget = {r["body"]["widgetId"]: r
                     for r in children}
        # The readings really resolved: one conversation
        # instance is open; the verdict file was written.
        self.assertEqual(by_widget["ping"]["body"]["text"],
                         "1")
        self.assertEqual(by_widget["verdict-gated"]
                         ["body"]["grade"], "ok")
        # Sub-acts are acts of the capability, never of the
        # agent (CP6): no child receipt attributes itself
        # to the agent.
        for child in children:
            self.assertNotIn("agent", child["body"])
            self.assertEqual(child["body"]["capabilityId"],
                             self.CAP_MIXED)
        # The refusal was receipted too.
        refusals = [r for r in records
                    if r["act"] == "capability-refused"
                    and r["body"].get("kind")
                    == "direct-widget"]
        self.assertEqual(len(refusals), 1)
        # And the whole invocation reads back as one
        # timeline (CP6).
        timeline = self.verb_json("container-state",
                                  "session",
                                  out["invocationId"])
        acts = [e["act"] for e in timeline["events"]]
        self.assertEqual(acts, ["capability-invoke",
                                "capability-act",
                                "capability-act"])

    def test_capability_grants_enforced(self):
        self._agentbox()
        # An agent whose manifest grants a DIFFERENT
        # capability is refused this one.
        self._issue("agent-2", self.CAP_ROOM)
        proc = self.run_verb("container-capability", "invoke",
                             self.CAP_MIXED, "--agent",
                             "agent-2", "--human-present",
                             expect=1)
        refusal = json.loads(proc.stdout)
        self.assertTrue(refusal["refused"])
        self.assertIn("not granted", refusal["reason"])
        # An agent with no manifest at all is refused.
        proc = self.run_verb("container-capability", "invoke",
                             self.CAP_ROOM, "--agent",
                             "agent-3", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertIn("holds no manifest", refusal["reason"])
        # An unknown capability id is refused at
        # resolution.
        proc = self.run_verb("container-capability", "invoke",
                             self.CAP_TAMPER, "--agent",
                             "agent-2", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertIn("not in the registry",
                      refusal["reason"])

    def test_capability_gated_needs_human_present(self):
        self._agentbox()
        self._issue("agent-1", self.CAP_MIXED)
        proc = self.run_verb("container-capability", "invoke",
                             self.CAP_MIXED, "--agent",
                             "agent-1", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertTrue(refusal["refused"])
        self.assertIn("gated", refusal["reason"])
        self.assertIn("human present", refusal["reason"])
        out = self.verb_json("container-capability", "invoke",
                             self.CAP_MIXED, "--agent",
                             "agent-1", "--human-present")
        self.assertTrue(out["invoked"])
        self.assertEqual(out["effectiveClass"], "gated")
        self.assertTrue(out["humanPresent"])

    def test_manifest_tamper_refuses_at_resolution(self):
        # CP8: a hand-edited manifest granting an id the
        # registry does not hold refuses at resolution —
        # the grant does not widen by being written down.
        self._agentbox()
        store = {"manifests": [{
            "manifestId": "55555555-5555-8555-8555-"
                          "555555555555",
            "agent": "mallory", "capabilities":
                [self.CAP_TAMPER],
            "issuedAt": "2026-12-03T00:00:00-08:00",
            "status": "active", "provisional": True}]}
        write(os.path.join(self.state, "manifests.json"),
              json.dumps(store))
        out = self.verb_json("container-capability",
                             "manifest", "--agent", "mallory")
        self.assertEqual(out["dangling"], [self.CAP_TAMPER])
        proc = self.run_verb("container-capability", "invoke",
                             self.CAP_TAMPER, "--agent",
                             "mallory", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertTrue(refusal["refused"])
        self.assertIn("not in the registry",
                      refusal["reason"])
        self.assertIn("refused at resolution",
                      refusal["reason"])
        # Issuance itself refuses an unknown id, whole.
        proc = self.run_verb("container-capability", "issue",
                             "--agent", "agent-9",
                             "--capabilities", self.CAP_TAMPER,
                             expect=1)
        self.assertIn("not in the registry",
                      json.loads(proc.stdout)["error"])

    def test_direct_widget_uncomposed_and_unknown(self):
        self._agentbox()
        self._issue("agent-1", self.CAP_ROOM)
        # Declared but composed nowhere: a strip reading,
        # not an invocable unit.
        proc = self.run_verb("container-capability",
                             "invoke-widget", "sessions",
                             "--agent", "agent-1", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertIn("not an invocable unit",
                      refusal["reason"])
        # Undeclared anywhere.
        proc = self.run_verb("container-capability",
                             "invoke-widget", "nope",
                             "--agent", "agent-1", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertIn("no widget", refusal["reason"])
        # A composed widget named by an agent that does NOT
        # hold the sealing capability: still refused, and
        # the reason does not hand it the capability's name.
        self._issue("agent-4", self.CAP_CARD)
        proc = self.run_verb("container-capability",
                             "invoke-widget", "ping",
                             "--agent", "agent-4", expect=1)
        refusal = json.loads(proc.stdout)
        self.assertIn("sealed inside a capability",
                      refusal["reason"])
        self.assertNotIn("read-the-room", refusal["reason"])

    def test_capability_file_widget_executes(self):
        self._agentbox()
        self._issue("agent-1", self.CAP_CARD)
        out = self.verb_json("container-capability", "invoke",
                             self.CAP_CARD, "--agent",
                             "agent-1")
        self.assertTrue(out["invoked"])
        self.assertEqual(len(out["children"]), 1)
        self.assertEqual(out["children"][0]["form"], "file")
        records = self._records()
        children = [r for r in records
                    if r["act"] == "capability-act"
                    and r["body"].get("parentId")
                    == out["invocationId"]]
        self.assertEqual(len(children), 1)
        body = children[0]["body"]
        self.assertEqual(body["widgetId"], "card")
        self.assertEqual(body["file"], "widgets/card.qml")
        # Where the rig is beside the tree the file is
        # really instantiated and its face receipted; in a
        # bare clone the child states the rig's absence
        # instead — never a fabricated face.
        if "face" in body:
            self.assertEqual(body["face"]["title"], "Card")
            self.assertEqual(body["grade"], "ok")
        else:
            self.assertEqual(body["grade"], "unknown")
            self.assertIn("rig", body["text"])

    def test_capability_admissibility_shape(self):
        # A non-list agentCapabilities is an admissibility
        # failure, like widgets; entry shape is not.
        plugin(self.plugins, "somacomarchy.badcaps",
               "somacomarchy.badcaps", {
                   "surface": "badcaps",
                   "displayName": "Badcaps",
                   "container": {"content": "Content.qml",
                                 "capabilities": [],
                                 "agentCapabilities":
                                     {"nope": 1}}})
        probe = self.verb_json("container-probe")
        others = {o["panelId"]: o
                  for o in probe["notAdmitted"]}
        self.assertIn("somacomarchy.badcaps", others)
        self.assertIn("agentCapabilities",
                      others["somacomarchy.badcaps"]["reason"])

    def test_shipped_capabilities_register(self):
        # The shipped registry's own cooking: this tree's
        # capabilities.json composes only widgets this
        # tree's widgets.json declares, ids UUID-shaped,
        # and the fleet capability's class computes clean.
        lib = self._lib()
        decls, problems = lib.widget_report(lib.own_widgets())
        self.assertEqual(problems, [])
        records, problems = lib.capability_report(
            lib.own_capabilities(), decls)
        self.assertEqual(problems, [])
        self.assertTrue(records)
        for rec in records:
            self.assertTrue(lib._UUID_SHAPE.match(
                rec["capabilityId"]))
            self.assertEqual(rec["effectiveClass"], "clean")


if __name__ == "__main__":
    unittest.main(verbosity=2)
