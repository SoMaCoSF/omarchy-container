#!/usr/bin/env python3
# Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
"""Suite for somacomarchy.container: discovery, admission
(issuance, refusal, ceiling), duplicate, close, persistence,
the session timeline read, settings, the artifact door, the
keymap data, QML delimiter balance, and the manifest.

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
                       "keys": []}})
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
                                          "key"}]}})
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
        # thirteen entries, namespaced actions, global scope.
        self.assertEqual(len(probe["keys"]["global"]), 13)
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
        self.assertEqual(len(keys["keys"]), 13)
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
