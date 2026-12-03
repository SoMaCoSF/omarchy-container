#!/usr/bin/env python3
# Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
"""Shared machinery for the panel container (SOM-DOC-11054,
SOM-DOC-11056): surface discovery and admissibility, the
admission act (session UUID issuance), the instance store, the
container's own append-only record log, settings, the artifact
door's file access, and the session timeline read.

Imported by every bin/container-* verb; the verbs stay thin.
Stdlib only, like every verb in the fleet.

Discovery: registrations are chat-surface.json files read from
every installed plugin dir (the surfacelib scan roots, same
order). A registration is CONTAINER-ADMISSIBLE when it carries
a `container` section naming a content component that exists
in its plugin tree and declaring capabilities from the closed
set below. A plugin without the section is listed as installed
but not admitted — stated, never an error (CT3).

Admission (CT13-CT14): a request names a subset of the
surface's declared capabilities; an over-request is refused
and receipted, never clamped — the imbue-panel crate's
attenuation rule (admission.rs step 5) in shell form. The
session UUID is minted GYST-shaped under the same discipline
as the somacomarchy CLI's invocation ids (SOM-DOC-11051):
canonical fnv1a12 fold of the lane label, type 0x400, prov
0x2, sha256-low42 tail over a canon carrying a per-mint nonce.
PROVISIONAL: local ids under the K1 gate (OPEN-3); they key
the container's own records and claim no registry authority.

Records: the container's own append-only log
(<state dir>/records.jsonl) is the session record's canonical
home. EVERY record the container writes — admissions,
refusals, switches, captures, detaches, duplicates, update
invocations, asks, exports, closes — carries its session UUID
as a top-level pullable field (`sessionUuid`) whenever the act
belongs to a session (founder consequence, 2026-12-02 ~22:09
PT: panel activity sessions are recordable because the UUID
rides every receipt). Each record is also mirrored into
imbuuid-mem through its mem-add verb when the mem plugin is
installed (kind "panel", body.surface "container",
body.sessionUuid the same value); the mirror's absence is
stated on the record, never silent.

The session read (`container-state session <uuid>`) derives a
session's timeline from these records alone: a read, never a
re-execution (the provops replay distinction, SOM-DOC-11033).

Capabilities (§12, v0.5.0): a widget — declaration form or
single-file form — may be composed into a CAPABILITY, a sealed
composition an agent may invoke as one unit under one
invocation receipt. An agent's authority for this lane is its
MANIFEST (a UUID-keyed record in the state dir naming the
capability ids granted; the latest per agent is the active
one). Resolution happens at every invocation against the
registry assembled here (this tree's capabilities.json plus
each admitted surface's container.agentCapabilities) — the
registry issues, never resolves: the manifest is checked, not
interpreted. A capability's sub-acts are receipted as children
of the invocation, acts of the capability, never of the agent;
a widget composed in a capability is not addressable outside
it, and a direct attempt is refused and receipted. Capability
ids, manifest ids and invocation ids are PROVISIONAL local
ids under the K1 gate, like every id above.
"""

import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request
from datetime import datetime

PLUGIN_ID = "somacomarchy.container"
SURFACE = "container"
REPO_URL = "https://github.com/SoMaCoSF/omarchy-container"

# The closed capability set (CT13). A registration declaring a
# name outside this set is inadmissible, by name — the crate's
# ManifestError::UnknownCapability in shell form.
CLOSED_CAPS = ("capture", "detach", "duplicate", "artifacts",
               "chat")

# Acts the free-standing receipt verb may write (its own list
# lives in bin/container-receipt). Acts that change instance
# state (admit, close, duplicate) go through
# bin/container-admit, and the display switch through
# bin/container-state, so the instance store and the log can
# never disagree.

_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")


# ----------------------------------------------------------------
# Paths.

def state_home():
    return os.environ.get("XDG_STATE_HOME") or os.path.join(
        os.path.expanduser("~"), ".local", "state")


def state_dir():
    return os.environ.get("CONTAINER_STATE_DIR") or os.path.join(
        state_home(), "omarchy", "container")


def plugin_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def plugins_dir():
    env = os.environ.get("CONTAINER_PLUGINS_DIR")
    if env:
        return env
    parent = os.path.dirname(plugin_dir())
    home_plugins = os.path.join(os.path.expanduser("~"),
                                ".config", "omarchy", "plugins")
    if os.path.isdir(parent) and os.path.basename(parent) == "plugins":
        return parent
    return home_plugins


def records_path():
    return os.path.join(state_dir(), "records.jsonl")


def instances_path():
    return os.path.join(state_dir(), "instances.json")


def settings_path():
    return os.path.join(state_dir(), "ui-state.json")


def tessera_state_dir():
    return os.environ.get("TESSERA_STATE_DIR") or os.path.join(
        state_home(), "omarchy", "tessera")


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="seconds")


# ----------------------------------------------------------------
# Ids (GYST-shaped, PROVISIONAL — see the module docstring).

def _fnv1a32(label):
    h = 0x811C9DC5
    for byte in label.encode("utf-8"):
        h ^= byte
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def _fnv1a12(label):
    return _fnv1a32(label) & 0xFFF


def mint_session_uuid(surface, nonce):
    """One session UUID for one admitted instance. The canon
    carries the surface, the wall second and a caller nonce, so
    two admissions of the same surface in the same second still
    mint distinct ids (the tail differs)."""
    canon = json.dumps({"lane": "container", "surface": surface,
                        "ts": int(time.time()), "nonce": nonce},
                       sort_keys=True, separators=(",", ":"))
    tail = int.from_bytes(
        hashlib.sha256(canon.encode()).digest()[:8], "big") \
        & ((1 << 42) - 1)
    ts = int(time.time()) & 0xFFFFFF
    ns = _fnv1a12("lane:container")
    value = ((0x400 << 116) | (ns << 104) | (ts << 80) | (8 << 76)
             | (0 << 64) | (0b10 << 62) | (0x2 << 58) | (0 << 42)
             | tail)
    h = "%032x" % value
    return "%s-%s-%s-%s-%s" % (h[0:8], h[8:12], h[12:16],
                               h[16:20], h[20:32])


def mint_record_id():
    """A PROVISIONAL IMBUUID-shaped record id (version nibble
    8, os.urandom) — the harness's own posture (surfacelib)."""
    raw = bytearray(os.urandom(16))
    raw[6] = (raw[6] & 0x0F) | 0x80
    raw[8] = (raw[8] & 0x3F) | 0x80
    hexed = raw.hex()
    return "%s-%s-%s-%s-%s" % (hexed[0:8], hexed[8:12],
                               hexed[12:16], hexed[16:20],
                               hexed[20:32])


# ----------------------------------------------------------------
# Discovery and admissibility.

def _read_json(path):
    try:
        with open(path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def _plugin_id_of(root):
    manifest = _read_json(os.path.join(root, "manifest.json"))
    if isinstance(manifest, dict) and manifest.get("id"):
        return str(manifest["id"]), manifest
    return os.path.basename(root), manifest


def admissibility(reg, root):
    """(ok, reason). The container section's own rules (CT15):
    content names a component file inside the plugin tree;
    capabilities come from the closed set only."""
    if not isinstance(reg, dict):
        return False, "registration is not a JSON object"
    surface = reg.get("surface")
    if not isinstance(surface, str) or not _SLUG.match(surface):
        return False, "surface must be a slug string"
    if not isinstance(reg.get("displayName"), str) \
            or not reg.get("displayName"):
        return False, "displayName must be a non-empty string"
    section = reg.get("container")
    if section is None:
        return False, "no container section — installed, not " \
                      "container-ready"
    if not isinstance(section, dict):
        return False, "container section is not an object"
    content = section.get("content")
    if not isinstance(content, str) or not content:
        return False, "container.content must name a component file"
    if os.path.isabs(content) or ".." in content.split("/"):
        return False, "container.content must stay inside the " \
                      "plugin tree"
    if not os.path.isfile(os.path.join(root, content)):
        return False, "container.content %r does not exist in " \
                      "the plugin tree" % content
    caps = section.get("capabilities")
    if not isinstance(caps, list) \
            or not all(isinstance(c, str) for c in caps):
        return False, "container.capabilities must be a list " \
                      "of strings"
    for cap in caps:
        if cap not in CLOSED_CAPS:
            return False, "unknown capability %r — the set is " \
                          "closed (CT13)" % cap
    artifacts = section.get("artifacts", [])
    if not isinstance(artifacts, list):
        return False, "container.artifacts must be a list"
    for entry in artifacts:
        if not isinstance(entry, dict) or not entry.get("label") \
                or entry.get("location") not in ("stateDir",
                                                  "capturesDir") \
                or not entry.get("pattern"):
            return False, "each artifact entry needs a label, " \
                          "a location (stateDir|capturesDir) " \
                          "and a pattern"
        if entry["location"] == "stateDir" \
                and not entry.get("stateKey"):
            return False, "a stateDir artifact entry needs a " \
                          "stateKey"
    keys = section.get("keys", [])
    if not isinstance(keys, list):
        return False, "container.keys must be a list"
    widgets = section.get("widgets", [])
    if not isinstance(widgets, list):
        return False, "container.widgets must be a list"
    # The capability form (§12): declaration shape is read by
    # capability_report under the same stated-never-fatal
    # discipline as widgets; only the list shape itself is an
    # admissibility question, exactly as for widgets above.
    agent_caps = section.get("agentCapabilities", [])
    if not isinstance(agent_caps, list):
        return False, "container.agentCapabilities must be " \
                      "a list"
    # Widget entry shape is read by widget_report, under the
    # same stated-never-fatal discipline as keys (§11, W3).
    # Entry-level shape is NOT an admissibility question: the
    # full declaration shape (KB2: key / action / gloss /
    # scope, optional context and shadows) is read by
    # keymap_report, and a malformed entry is stated in the
    # shortcuts popup's panel section, never a refusal of the
    # surface (the SOM-DOC-11058 reconciliation; see
    # keymap_report and BUILD.md).
    return True, ""


def discover():
    """Scan the plugins dir. Returns (admitted, others): each
    admitted entry is the registration annotated with _root,
    _panelId and the resolved content path; each other entry
    names the plugin and why it is not in the switcher."""
    admitted, others = [], []
    root_dir = plugins_dir()
    try:
        names = sorted(os.listdir(root_dir))
    except OSError:
        return admitted, others
    own = os.path.realpath(plugin_dir())
    for name in names:
        root = os.path.join(root_dir, name)
        if not os.path.isdir(root):
            continue
        if os.path.realpath(root) == own:
            continue  # the container is the host, not a surface
        panel_id, _manifest = _plugin_id_of(root)
        reg_path = os.path.join(root, "chat-surface.json")
        if not os.path.isfile(reg_path):
            others.append({"panelId": panel_id, "dir": name,
                           "reason": "no chat-surface.json — "
                                     "not a registered surface"})
            continue
        reg = _read_json(reg_path)
        if reg is None:
            others.append({"panelId": panel_id, "dir": name,
                           "reason": "chat-surface.json is "
                                     "unreadable or invalid JSON"})
            continue
        ok, reason = admissibility(reg, root)
        if not ok:
            others.append({"panelId": panel_id, "dir": name,
                           "surface": reg.get("surface"),
                           "reason": reason})
            continue
        reg = dict(reg)
        reg["_root"] = root
        reg["_panelId"] = panel_id
        reg["_contentPath"] = os.path.join(
            root, reg["container"]["content"])
        admitted.append(reg)
    return admitted, others


def find_surface(surface):
    admitted, _others = discover()
    for reg in admitted:
        if reg["surface"] == surface:
            return reg
    return None


def any_registration(surface):
    """A registration by surface name whether or not it is
    admissible — admission refusals name the real reason."""
    root_dir = plugins_dir()
    try:
        names = sorted(os.listdir(root_dir))
    except OSError:
        return None, None
    for name in names:
        root = os.path.join(root_dir, name)
        reg = _read_json(os.path.join(root, "chat-surface.json"))
        if isinstance(reg, dict) and reg.get("surface") == surface:
            return reg, root
    return None, None


# ----------------------------------------------------------------
# The record log (append-only) + the mem mirror.

def read_records():
    records = []
    try:
        with open(records_path(), "r", encoding="utf-8",
                  errors="replace") as fh:
            lines = fh.readlines()
    except OSError:
        return records
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except ValueError:
            continue  # per-line tolerant: one corrupt line
            # never blanks the log (the v0.10.0 lesson)
    return records


def mem_add_path():
    env = os.environ.get("CONTAINER_MEM_ADD")
    if env:
        return env if os.path.isfile(env) else None
    path = os.path.join(plugins_dir(), "somacomarchy.imbuuid-mem",
                        "bin", "mem-add")
    return path if os.path.isfile(path) else None


def _mirror_to_mem(record):
    """Best-effort mirror of one record into imbuuid-mem.
    Returns the receipt string the record carries."""
    path = mem_add_path()
    if not path:
        return "absent — imbuuid-mem is not installed"
    body = {"surface": SURFACE, "act": record["act"],
            "sessionUuid": record.get("sessionUuid"),
            "recordId": record["id"]}
    body.update(record.get("body") or {})
    try:
        proc = subprocess.run(
            [path, "--kind", "panel", "--source", PLUGIN_ID,
             "--summary", record["summary"],
             "--body", json.dumps(body)],
            capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError) as exc:
        return "failed — mem-add did not run: %s" % exc
    if proc.returncode != 0:
        return "failed — mem-add exited %d" % proc.returncode
    return "written"


def append_record(act, summary, session_uuid=None, surface=None,
                  body=None):
    """Append ONE record to the container's log and mirror it.
    The session UUID rides as a top-level field whenever the
    act belongs to a session — the pullable field the session
    read and the mem pull both select on."""
    os.makedirs(state_dir(), exist_ok=True)
    records = read_records()
    record = {
        "seq": (records[-1]["seq"] + 1) if records else 1,
        "ts": now_iso(),
        "id": mint_record_id(),
        "kind": "panel",
        "source": PLUGIN_ID,
        "surface": SURFACE,
        "sessionUuid": session_uuid,
        "act": act,
        "summary": summary,
        "body": body or {},
    }
    if surface is not None:
        record["body"] = dict(record["body"])
        record["body"]["surface"] = surface
    record["memReceipt"] = _mirror_to_mem(record)
    with open(records_path(), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    return record


# ----------------------------------------------------------------
# Instances.

def load_instances():
    data = _read_json(instances_path())
    if not isinstance(data, dict):
        return {"instances": [], "displayed": None}
    data.setdefault("instances", [])
    data.setdefault("displayed", None)
    return data


def save_instances(data):
    os.makedirs(state_dir(), exist_ok=True)
    tmp = instances_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, instances_path())


def open_instances(data=None):
    data = data if data is not None else load_instances()
    return [i for i in data["instances"] if i.get("state") == "open"]


def get_instance(instance_id, data=None):
    data = data if data is not None else load_instances()
    for inst in data["instances"]:
        if inst["instanceId"] == instance_id:
            return inst
    return None


# ----------------------------------------------------------------
# Settings (panel controls persisted by the panel itself).

SETTING_DEFAULTS = {"captureKind": "fullscreen", "captureDir": "",
                    "exportDir": ""}


def load_settings():
    data = _read_json(settings_path())
    merged = dict(SETTING_DEFAULTS)
    if isinstance(data, dict):
        for key in SETTING_DEFAULTS:
            if key in data:
                merged[key] = data[key]
    return merged


def save_setting(key, value):
    if key not in SETTING_DEFAULTS:
        raise KeyError("unknown setting %r" % key)
    data = _read_json(settings_path())
    if not isinstance(data, dict):
        data = {}
    data[key] = value
    os.makedirs(state_dir(), exist_ok=True)
    tmp = settings_path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=1)
    os.replace(tmp, settings_path())
    return load_settings()


# ----------------------------------------------------------------
# The global keymap (the shortcuts popup's global scope).

def global_keys():
    """The container's own keybinding declaration: keys.json at
    the tree root — the shipped copy of the SOM-DOC-11058
    global map (keybindings/global.json is the authored
    source), entries of {key, action, gloss, scope} — data,
    not code, so the map can be re-declared without a code
    change. An unreadable file degrades to an empty map the
    popup states, never a crash."""
    data = _read_json(os.path.join(plugin_dir(), "keys.json"))
    if isinstance(data, dict) and isinstance(data.get("keys"),
                                             list):
        return data["keys"]
    return []


def _global_keymap():
    """The whole keys.json document (entries + the reserved
    list), or an empty dict when unreadable."""
    data = _read_json(os.path.join(plugin_dir(), "keys.json"))
    return data if isinstance(data, dict) else {}


def keymap_report(entries):
    """Read one surface's declared keys (its registration's
    container.keys) into the popup's shape: (rows, problems).

    Rows are the entries the popup renders — dicts carrying
    the full KB2 shape ({key, action, gloss, scope} plus the
    optional context and shadows, and any further fields the
    surface declared, which ride along unread). An entry
    missing a core field (key / action / gloss as non-empty
    strings) cannot be a row; it becomes a problem line
    instead. Problems are stated, never fatal (the
    SOM-DOC-11058 reconciliation): the popup prints them in
    its panel section and the surface is admitted regardless
    — where KB9 puts the audit at admission as a refusal,
    this loader states the same findings beside the map.
    The audit itself is KB9's: scope discipline (a surface
    declares panel scope only, KB2/KB3), the reserved list
    (KB4), the Ctrl+Alt family (KB5), collisions with the
    global map, KB6's shadow legs (the declaration, a
    non-reserved target, a declared context), and duplicate
    chords without disjoint contexts (KB8d)."""
    rows, problems = [], []
    if entries is None:
        return rows, problems
    if not isinstance(entries, list):
        return rows, ["container.keys is not a list — the "
                      "declared map could not be read"]
    gmap = _global_keymap()
    global_by_key = {}
    for g in gmap.get("keys") or []:
        if isinstance(g, dict) and g.get("key"):
            global_by_key[g["key"]] = g.get("action")
    reserved = set()
    for r in gmap.get("reserved") or []:
        if isinstance(r, dict) and r.get("key") \
                and "<any>" not in str(r["key"]):
            reserved.add(r["key"])
    seen = {}
    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            problems.append("keys entry %d is not an object — "
                            "not rendered" % (idx + 1))
            continue
        missing = [f for f in ("key", "action", "gloss")
                   if not isinstance(entry.get(f), str)
                   or not entry.get(f)]
        if missing:
            problems.append(
                "keys entry %s lacks %s — not rendered"
                % (repr(entry.get("key") or entry.get("action")
                        or ("#%d" % (idx + 1))),
                   ", ".join(missing)))
            continue
        rows.append(entry)
        key = entry["key"]
        scope = entry.get("scope")
        if scope is None:
            problems.append("%s declares no scope — read as "
                            "panel scope (KB2)" % key)
        elif scope != "panel":
            problems.append("%s declares scope %r — a surface "
                            "may declare panel scope only; read "
                            "as panel (KB2)" % (key, scope))
        if key in seen:
            prev = seen[key]
            if not (prev.get("context")
                    and entry.get("context")
                    and prev["context"] != entry["context"]):
                problems.append("%s is declared twice without "
                                "disjoint contexts (KB8)" % key)
        else:
            seen[key] = entry
        shadows = entry.get("shadows")
        if key.startswith("Ctrl+Alt") or key in reserved:
            problems.append(
                "%s is reserved to the container (KB4/KB5) — "
                "the panel chord is inert while contained"
                % key)
        elif key in global_by_key:
            if shadows and shadows == global_by_key[key] \
                    and entry.get("context"):
                pass  # a lawful KB6 shadow: all three legs hold
            else:
                problems.append(
                    "%s collides with the global map (%s) "
                    "without a lawful KB6 shadow — the global "
                    "chord wins" % (key, global_by_key[key]))
        elif shadows:
            problems.append(
                "%s declares shadows %r, which names no global "
                "chord this key takes — the declaration is "
                "inert (KB6)" % (key, shadows))
        if shadows and (key.startswith("Ctrl+Alt")
                        or key in reserved):
            problems.append(
                "%s declares shadows %r over a reserved key — "
                "reserved keys cannot be shadowed (KB6)"
                % (key, shadows))
    return rows, problems


# ----------------------------------------------------------------
# The fleet view (God's View, v0.2.0 — founder direction from
# device use, 2026-12-02 ~23:39 PT).

def fleet_index_path():
    """The shipped fleet index: fleet.json at the tree root, a
    snapshot copy of the super repo's index (the same shape the
    somacomarchy CLI ships, SOM-DOC-11051/11055). Refreshed per
    release; since v0.5.2 it is the OFFLINE FALLBACK only — the
    probe refreshes the live index on run (fleet_index below)
    and this snapshot is what remains when the fetch and the
    cache both fail. The local scan is what grades each entry
    against THIS box."""
    env = os.environ.get("CONTAINER_FLEET_INDEX")
    if env:
        return env
    return os.path.join(plugin_dir(), "fleet.json")


FLEET_INDEX_URL_DEFAULT = (
    "https://raw.githubusercontent.com/SoMaCoSF/"
    "somacomarchy-plugins/HEAD/fleet.json")


def fleet_index_url():
    """Where the live index is fetched from. Env-overridable
    (CONTAINER_FLEET_INDEX_URL) so tests and mirrors can point
    it elsewhere — a file:// URL works."""
    return os.environ.get("CONTAINER_FLEET_INDEX_URL") \
        or FLEET_INDEX_URL_DEFAULT


def _fleet_index_cache_path():
    return os.path.join(state_dir(), "fleet-index-cache.json")


def _fetch_fleet_index():
    """One fetch of the live index. Returns the parsed entry
    list, or raises — the caller states the failure."""
    url = fleet_index_url()
    with urllib.request.urlopen(url, timeout=6) as fh:
        data = json.loads(fh.read().decode("utf-8"))
    if not isinstance(data, list):
        raise ValueError("the fetched index is not a list")
    return data


_fleet_index_memo = None


def _fleet_index_load():
    """The index + its provenance, computed once per process:
    (entries, status) where status is {source, stale,
    fetchedAt, reason}. The ladder: an env-pinned file
    (CONTAINER_FLEET_INDEX — no fetch, the operator's word);
    a live fetch, cached into the state dir; the cache, with
    its age stated; the shipped snapshot. Anything below a
    live fetch is stale and says so — the Fleet seat prints
    the staleness on the board (v0.5.2: the box's board read
    conversation 0.4.5 from the shipped snapshot while the
    index repo already said 0.4.6)."""
    global _fleet_index_memo
    if _fleet_index_memo is not None:
        return _fleet_index_memo
    if os.environ.get("CONTAINER_FLEET_INDEX"):
        data = _read_json(fleet_index_path())
        entries = data if isinstance(data, list) else []
        _fleet_index_memo = (entries, {
            "source": "override", "stale": False,
            "fetchedAt": None,
            "reason": "CONTAINER_FLEET_INDEX names the index "
                      "file; no fetch attempted"})
        return _fleet_index_memo
    reason = None
    try:
        entries = _fetch_fleet_index()
    except Exception as exc:  # stated, never fatal
        entries, reason = None, "fetch failed: %s" % exc
    if entries is not None:
        fetched_at = now_iso()
        try:
            os.makedirs(state_dir(), exist_ok=True)
            tmp = _fleet_index_cache_path() + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"fetchedAt": fetched_at,
                           "entries": entries}, fh)
            os.replace(tmp, _fleet_index_cache_path())
        except OSError:
            pass  # a failed cache write never blocks the read
        _fleet_index_memo = (entries, {
            "source": "fetched", "stale": False,
            "fetchedAt": fetched_at, "reason": None})
        return _fleet_index_memo
    cache = _read_json(_fleet_index_cache_path())
    if isinstance(cache, dict) \
            and isinstance(cache.get("entries"), list):
        _fleet_index_memo = (cache["entries"], {
            "source": "cache", "stale": True,
            "fetchedAt": cache.get("fetchedAt"),
            "reason": reason})
        return _fleet_index_memo
    data = _read_json(fleet_index_path())
    entries = data if isinstance(data, list) else []
    _fleet_index_memo = (entries, {
        "source": "shipped", "stale": True, "fetchedAt": None,
        "reason": reason})
    return _fleet_index_memo


def fleet_index():
    entries, _status = _fleet_index_load()
    return entries


def fleet_index_status():
    """The provenance of the index fleet_view grades against:
    {source, stale, fetchedAt, reason} — the probe carries it
    and the Fleet seat prints the staleness when stale."""
    _entries, status = _fleet_index_load()
    return status


def _entry_route(entry):
    """'plugin' when the entry's own install line is an
    `omarchy plugin add` (the CLI's rule, SOM-DOC-11051);
    anything else is 'package' — the entry arrives by another
    route and is never a plugin-add offer."""
    inst = (entry or {}).get("install") or ""
    return "plugin" if inst.startswith("omarchy plugin add") \
        else "package"


def _installed_dirs():
    """panelId -> {dir, root, version} for every plugin dir on
    this box (the container's own tree excluded — it is the
    host, not a row in its own switcher scan)."""
    out = {}
    root_dir = plugins_dir()
    try:
        names = sorted(os.listdir(root_dir))
    except OSError:
        return out
    own = os.path.realpath(plugin_dir())
    for name in names:
        root = os.path.join(root_dir, name)
        if not os.path.isdir(root):
            continue
        if os.path.realpath(root) == own:
            continue
        panel_id, manifest = _plugin_id_of(root)
        out[panel_id] = {
            "dir": name, "root": root,
            "version": (manifest or {}).get("version")}
    return out


def find_update_verb(root):
    """The installed tree's own update verb (bin/<name>-update,
    never the *-update-check half), or None. The fleet's
    convention is one apply verb per plugin; when several
    match, the one prefixed by the plugin dir's short name
    wins."""
    bin_dir = os.path.join(root, "bin")
    try:
        names = sorted(os.listdir(bin_dir))
    except OSError:
        return None
    cands = [n for n in names
             if n.endswith("-update")
             and os.path.isfile(os.path.join(bin_dir, n))
             and os.access(os.path.join(bin_dir, n), os.X_OK)]
    if not cands:
        return None
    if len(cands) == 1:
        return cands[0]
    short = os.path.basename(root).split(".")[-1]
    for cand in cands:
        if cand.startswith(short + "-"):
            return cand
    return cands[0]


def fleet_action(row):
    """The one act a fleet row offers, derived from its state
    (the Fleet seat's button, v0.3.1): {kind, label, whyNot}.
    kind is the verb `bin/container-fleet act <panelId>` will
    perform — install / update / admit / open — or None, in
    which case whyNot states why no act exists, in the same
    words the act itself would print. The derivation mirrors
    the act's own branches so the board never promises what
    the act would refuse; the one outcome only the act can
    know (an installed-unregistered row whose published repo
    carries no registration) is still the act's to state."""
    state = row.get("state")
    if state == "not-installed":
        if row.get("route") == "plugin" and row.get("repo"):
            return {"kind": "install", "label": "Install",
                    "whyNot": None}
        return {"kind": None, "label": None,
                "whyNot": "no plugin-add route is published "
                          "for this entry"}
    if state == "installed-unregistered":
        if row.get("repo"):
            return {"kind": "update", "label": "Update",
                    "whyNot": None}
        return {"kind": None, "label": None,
                "whyNot": "no fleet repo is tracked for this "
                          "panel — no published registration "
                          "can be checked, and no update can "
                          "be offered"}
    if state == "registered":
        return {"kind": "admit", "label": "Admit",
                "whyNot": None}
    if state == "admitted":
        return {"kind": "open", "label": "Open",
                "whyNot": None}
    # host and package-route rows offer nothing; the row's
    # own reason is the why-not.
    return {"kind": None, "label": None,
            "whyNot": row.get("reason")}


def fleet_view():
    """The merged fleet: the shipped index graded against the
    local plugins dir. Every row carries a state:

      host                    this container itself
      admitted                registered, with an open instance
      registered              container-ready, no open instance
      installed-unregistered  on the box, but its installed copy
                              carries no admissible registration
                              (the reason names why)
      not-installed           in the index, absent on this box
      package-route           seat/theme: named, never offered
                              as a plugin add

    Installed dirs the index does not carry (third-party
    plugins like infomarchy and station, or unindexed fleet
    members) are appended with their discovery reason, so the
    switcher shows every panel the box knows about."""
    admitted, others = discover()
    admitted_by_id = {reg["_panelId"]: reg for reg in admitted}
    reason_by_id = {o["panelId"]: o.get("reason") for o in others}
    installed = _installed_dirs()
    data = load_instances()
    open_by_surface = {}
    for inst in data["instances"]:
        if inst.get("state") == "open":
            open_by_surface.setdefault(
                inst["surface"], []).append(inst["instanceId"])
    rows, seen = [], set()
    for entry in fleet_index():
        pid = entry.get("id")
        if not pid:
            continue
        seen.add(pid)
        row = {"panelId": pid,
               "name": entry.get("name") or pid,
               "repo": entry.get("repo"),
               "install": entry.get("install"),
               "indexVersion": entry.get("version"),
               "route": _entry_route(entry)}
        if pid == PLUGIN_ID:
            row.update({"state": "host",
                        "reason": "this container — the host "
                                  "itself"})
            rows.append(row)
            continue
        if row["route"] == "package":
            row.update({"state": "package-route",
                        "reason": "package route — arrives by "
                                  "its own installer, never a "
                                  "plugin add"})
            rows.append(row)
            continue
        inst = installed.get(pid)
        if inst is None:
            row.update({"state": "not-installed",
                        "reason": "not installed on this box"})
        elif pid in admitted_by_id:
            reg = admitted_by_id[pid]
            row.update({"surface": reg["surface"],
                        "installedVersion": inst["version"],
                        "dir": inst["dir"]})
            if reg["surface"] in open_by_surface:
                row.update({
                    "state": "admitted",
                    "instances": open_by_surface[reg["surface"]]})
            else:
                row.update({"state": "registered"})
        else:
            row.update({
                "state": "installed-unregistered",
                "installedVersion": inst["version"],
                "dir": inst["dir"],
                "reason": reason_by_id.get(
                    pid, "installed, not container-ready"),
                "updateVerb": find_update_verb(inst["root"])})
        rows.append(row)
    for pid in sorted(installed):
        if pid in seen:
            continue
        inst = installed[pid]
        row = {"panelId": pid, "name": pid, "repo": None,
               "install": None, "indexVersion": None,
               "route": "plugin",
               "installedVersion": inst["version"],
               "dir": inst["dir"],
               "thirdParty": not pid.startswith("somacomarchy.")}
        if pid in admitted_by_id:
            reg = admitted_by_id[pid]
            row["surface"] = reg["surface"]
            if reg["surface"] in open_by_surface:
                row.update({
                    "state": "admitted",
                    "instances": open_by_surface[reg["surface"]]})
            else:
                row.update({"state": "registered"})
        else:
            row.update({
                "state": "installed-unregistered",
                "reason": reason_by_id.get(
                    pid, "installed, not container-ready"),
                "updateVerb": find_update_verb(inst["root"])})
        rows.append(row)
    for row in rows:
        row["action"] = fleet_action(row)
    return rows


def fleet_row(panel_id):
    for row in fleet_view():
        if row["panelId"] == panel_id:
            return row
    return None


def _repo_owner_name(repo):
    match = re.search(r"github\.com[:/]([^/]+)/([^/#?]+?)(?:\.git)?$",
                      repo or "")
    if not match:
        return None, None
    return match.group(1), match.group(2)


def published_registration(repo):
    """The registration the plugin's PUBLISHED repo carries,
    fetched at act time only (never in the probe — the probe
    stays local and fast). Returns the parsed chat-surface.json
    or None. The URL template is env-overridable so tests can
    point it at fixtures."""
    owner, name = _repo_owner_name(repo)
    if not owner:
        return None
    template = os.environ.get(
        "CONTAINER_RAW_TEMPLATE") or \
        "https://raw.githubusercontent.com/{owner}/{repo}" \
        "/HEAD/chat-surface.json"
    url = template.format(owner=owner, repo=name)
    try:
        with urllib.request.urlopen(url, timeout=15) as fh:
            data = json.loads(fh.read().decode("utf-8"))
    except Exception:
        return None
    return data if isinstance(data, dict) else None


def launch_fleet_command(command):
    """Run one install-class command the fleet's way:
    terminal-mediated (the tessera-deps pattern —
    xdg-terminal-exec with a bash that stays open on the
    verdict), detached. CONTAINER_FLEET_RUNNER overrides the
    launcher (tests point it at a logging stub). Returns the
    argv actually launched."""
    runner = os.environ.get("CONTAINER_FLEET_RUNNER")
    if runner:
        argv = [runner, command]
    else:
        argv = ["xdg-terminal-exec", "--", "bash", "-lc",
                command + "; echo; echo 'finished — you can "
                          "close this terminal.'; exec bash"]
    subprocess.Popen(argv, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL,
                     start_new_session=True)
    return argv


# ----------------------------------------------------------------
# The session read (founder consequence, 2026-12-02 ~22:09 PT).

def session_timeline(session_uuid):
    """The ordered timeline of one session, derived from the
    record log alone. A read, never a re-execution: nothing
    here runs a verb, a capture or an ask — it reports what
    the receipts say happened, in seq order, and nothing from
    any other session."""
    events = [r for r in read_records()
              if r.get("sessionUuid") == session_uuid]
    events.sort(key=lambda r: r.get("seq", 0))
    return {
        "sessionUuid": session_uuid,
        "found": bool(events),
        "count": len(events),
        "events": [{"seq": r.get("seq"), "ts": r.get("ts"),
                    "act": r.get("act"),
                    "summary": r.get("summary"),
                    "memReceipt": r.get("memReceipt")}
                   for r in events],
    }


# ----------------------------------------------------------------
# The widget language (v0.3.0 — SOM-DOC-11054 §11).
#
# A widget is a READING: a small live value in the container's
# header strip, declared as data ({id, type, source, gloss})
# in a surface's registration (container.widgets) or, for the
# fleet widgets, in the host's own widgets.json — the host
# eats its own cooking. The contract's shape (one declared
# unit, an injected context, the host renders) is credited to
# jankeesvw's notification center and kosmosoid's desktop
# widgets (both MIT; SOM-DOC-11059) — the vectored-harness
# doctrine: the contract is harvested, the harness is ours,
# and no foreign host is taken as a dependency.
#
# A source names a record or a verb the value reads, resolved
# through the container's existing probe/state paths only —
# never a new channel (W4). A widget whose source cannot be
# read renders its grade's state word, never a fabricated
# number (W5): the grade rides on the reading's face exactly
# as it does on a panel row.
#
# v0.4.0 adds the FILE form beside the declaration form
# (W10–W14): an entry {id, file} names one QML file in the
# declaring tree, written against the harvested contract's
# portable subset (title/detail/titleClicked + the center
# object's opened/foreground/accent/fontFamily/textFamily/
# openUrl — SOM-DOC-11059/11060), hosted by the panel with
# the container's center superset injected. The probe's part
# is only the path: resolution against the declaring tree,
# existence stated, never a silent blank.

WIDGET_TYPES = ("count", "state", "tally", "series")

# The closed set of fleet aggregates a `fleet:` source may
# read. A name outside this set does not resolve (W4).
FLEET_WIDGET_FIELDS = ("updatesPending",)

# A state document carrying a timestamp older than this
# grades its reading stale — stated on the face, not hidden.
WIDGET_STALE_AFTER_SEC = 24 * 3600


def own_widgets():
    """The container's OWN widget declaration: widgets.json
    at the tree root (the keys.json precedent — the host's
    declarations are data in its own tree). An unreadable
    file degrades to no fleet widgets, stated by the probe,
    never a crash."""
    data = _read_json(os.path.join(plugin_dir(), "widgets.json"))
    if isinstance(data, dict) \
            and isinstance(data.get("widgets"), list):
        return data["widgets"]
    return []


def widget_form(entry):
    """Which form a widget entry takes (v0.4.0, §11 W10):
    "file" when the entry carries a `file` key — the
    single-file QML form of the harvested contract — and
    "reading" otherwise (the v0.3.0 declaration form)."""
    if isinstance(entry, dict) and "file" in entry:
        return "file"
    return "reading"


def _widget_file_problem(entry):
    """Shape-check one file-form entry's path (W10): the
    file is a relative path naming a .qml file inside the
    declaring tree — never absolute, never a `..` escape
    (the state: source's containment discipline, one door
    over). Returns a reason string, or "" when the shape
    holds. Existence is resolution's question."""
    path = entry.get("file")
    if not isinstance(path, str) or not path:
        return "widget %r declares a file that is not a " \
               "path — not rendered" % (entry.get("id"),)
    if os.path.isabs(path) or ".." in path.split("/") \
            or not path.endswith(".qml"):
        return "widget %r names file %r — a widget file " \
               "is a relative .qml path inside the " \
               "declaring tree; not rendered" \
               % (entry.get("id"), path)
    return ""


def widget_report(entries):
    """Read one declaration set into (declarations, problems)
    — the keymap_report discipline: a well-formed entry is
    {id, type, source, gloss} with id a slug unique in the
    set, type one of WIDGET_TYPES, source and gloss non-empty
    strings — or, since v0.4.0 (W10), a file-form entry
    {id, file} naming one QML file in the declaring tree.
    A malformed entry is a stated problem, never a refusal
    of the surface and never a rendered widget."""
    decls, problems = [], []
    if entries is None:
        return decls, problems
    if not isinstance(entries, list):
        return decls, ["container.widgets is not a list — "
                       "the declared widgets could not be read"]
    seen = set()
    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            problems.append("widgets entry %d is not an "
                            "object — not rendered" % (idx + 1))
            continue
        if not isinstance(entry.get("id"), str) \
                or not entry.get("id"):
            problems.append(
                "widgets entry #%d lacks id — not rendered"
                % (idx + 1))
            continue
        if not _SLUG.match(entry["id"]):
            problems.append("widget id %r is not a slug — "
                            "not rendered" % entry["id"])
            continue
        if entry["id"] in seen:
            problems.append("widget id %r is declared twice "
                            "— the second is not rendered"
                            % entry["id"])
            continue
        # A widget's approval class (§12, CP7): a reading is
        # clean by default; a declaration may mark it gated
        # (a file whose click acts, a reading over a sensitive
        # source). The class only bites when the widget is
        # composed into a capability — the capability's
        # effective class is the max of its parts.
        if "approvalClass" in entry \
                and entry["approvalClass"] not in \
                CAPABILITY_CLASSES:
            problems.append(
                "widget %r declares approvalClass %r — the "
                "classes are clean and gated; not rendered"
                % (entry["id"], entry["approvalClass"]))
            continue
        if widget_form(entry) == "file":
            problem = _widget_file_problem(entry)
            if problem:
                problems.append(problem)
                continue
            seen.add(entry["id"])
            decls.append(entry)
            continue
        missing = [f for f in ("type", "source", "gloss")
                   if not isinstance(entry.get(f), str)
                   or not entry.get(f)]
        if missing:
            problems.append(
                "widgets entry %s lacks %s — not rendered"
                % (repr(entry.get("id")), ", ".join(missing)))
            continue
        if entry["type"] not in WIDGET_TYPES:
            problems.append(
                "widget %r declares type %r — the types are "
                "count, state, tally, series; not rendered"
                % (entry["id"], entry["type"]))
            continue
        seen.add(entry["id"])
        decls.append(entry)
    return decls, problems


# ----------------------------------------------------------------
# Sources (W4). Grammar:
#   fleet:<field>                     a fleet-view aggregate
#   instances:<surface>               open instances of a surface
#   state:<stateKey>/<rel>:<path>     a JSON document under a
#                                     surface's state dir (the
#                                     artifact door's base rule)
#   verb:<panelId>/<bin>:<path>       a plugin tree's bin verb,
#                                     run for its JSON object
#   records:<field>[=<value>]@<win>   the container's own record
#                                     log, filtered (series only)
# <path> is a dotted JSON path; <win> is <n>h or <n>d (24h when
# omitted).

def _parse_source(source):
    """Parse one source into (scheme, parts); on failure
    (None, reason). Shape only — existence is resolution's
    question, answered with a grade, never an exception."""
    if not isinstance(source, str) or ":" not in source:
        return None, "a source names a scheme: %r" % (source,)
    scheme, rest = source.split(":", 1)
    if scheme == "fleet":
        if rest not in FLEET_WIDGET_FIELDS:
            return None, "unknown fleet field %r — the set " \
                         "is %s" % (rest,
                                    ", ".join(FLEET_WIDGET_FIELDS))
        return ("fleet", (rest,)), ""
    if scheme == "instances":
        if not _SLUG.match(rest):
            return None, "instances: names a surface slug, " \
                         "got %r" % rest
        return ("instances", (rest,)), ""
    if scheme == "state":
        filepart, sep, path = rest.rpartition(":")
        key, slash, rel = filepart.partition("/")
        if not sep or not slash or not path:
            return None, "state: wants " \
                         "state:<key>/<file>.json:<path>"
        if not _SLUG.match(key) or os.path.isabs(rel) \
                or ".." in rel.split("/") \
                or not rel.endswith(".json"):
            return None, "state: the file must be a .json " \
                         "under the surface's state dir"
        return ("state", (key, rel, path)), ""
    if scheme == "verb":
        filepart, sep, path = rest.rpartition(":")
        panel_id, slash, bin_name = filepart.partition("/")
        if not sep or not slash or not path:
            return None, "verb: wants " \
                         "verb:<panelId>/<bin>:<path>"
        if not panel_id or "/" in bin_name or ".." in bin_name:
            return None, "verb: the bin stays inside the " \
                         "plugin tree's bin/"
        return ("verb", (panel_id, bin_name, path)), ""
    if scheme == "records":
        filt, at, window = rest.rpartition("@")
        if not at:
            filt, window = rest, "24h"
        field, eq, value = filt.partition("=")
        if not field or not re.match(r"^\d+[hd]$", window):
            return None, "records: wants records:<field>" \
                         "[=<value>]@<n>h|<n>d"
        return ("records", (field, value if eq else None,
                            window)), ""
    return None, "unknown source scheme %r" % scheme


def widget_source_check(source, verb_roots=None):
    """Shape-level validation of one declared source (the
    suite's validator pass, W8 — the keybindings validator's
    discipline): the source parses, the closed sets hold,
    and a verb source's bin exists in the named plugin's
    tree when verb_roots (panelId -> tree root) supplies it.
    Returns (ok, reason)."""
    parsed, reason = _parse_source(source)
    if parsed is None:
        return False, reason
    if parsed[0] == "verb" and verb_roots is not None:
        panel_id, bin_name, _path = parsed[1]
        root = verb_roots.get(panel_id)
        if root is None:
            return False, "no tree known for %s" % panel_id
        if not os.path.isfile(os.path.join(root, "bin",
                                           bin_name)):
            return False, "bin/%s does not exist in %s's tree" \
                % (bin_name, panel_id)
    return True, ""


def _json_path(data, path):
    """Walk a dotted path; (found, value). Numeric segments
    index lists."""
    cur = data
    if path in ("", "."):
        return True, cur
    for seg in path.split("."):
        if isinstance(cur, dict) and seg in cur:
            cur = cur[seg]
        elif isinstance(cur, list) and seg.isdigit() \
                and int(seg) < len(cur):
            cur = cur[int(seg)]
        else:
            return False, None
    return True, cur


def _state_base():
    """The fleet's state base — the artifact door's rule
    (CONTAINER_STATE_HOME, else <state home>/omarchy)."""
    return os.environ.get("CONTAINER_STATE_HOME") \
        or os.path.join(state_home(), "omarchy")


def _verb_json(panel_id, bin_name):
    """Run bin/<bin_name> in the named plugin's installed
    tree and parse its single JSON object. Returns
    (doc, state): state "ok", "absent" (the plugin or the
    bin is not on this box), or "failed" (it ran and did
    not answer with a JSON object)."""
    inst = _installed_dirs().get(panel_id)
    if inst is None:
        return None, "absent"
    path = os.path.join(inst["root"], "bin", bin_name)
    if not os.path.isfile(path):
        return None, "absent"
    try:
        proc = subprocess.run([path], capture_output=True,
                              text=True, timeout=15)
        doc = json.loads(proc.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return None, "failed"
    if not isinstance(doc, dict):
        return None, "failed"
    return doc, "ok"


def _parse_ts(text):
    if not isinstance(text, str):
        return None
    try:
        return datetime.fromisoformat(
            text.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _version_key(value):
    if not isinstance(value, str):
        return None
    parts = re.findall(r"\d+", value)
    if not parts:
        return None
    return tuple(int(p) for p in parts)


def _updates_pending(rows):
    """Fleet rows whose installed copy is behind the index —
    plugin-route rows with both versions readable and the
    installed tuple strictly older. A row whose versions
    cannot be read is not counted: the count never guesses."""
    n = 0
    for row in rows or []:
        if row.get("route") != "plugin":
            continue
        if row.get("state") not in ("admitted", "registered",
                                    "installed-unregistered"):
            continue
        inst = _version_key(row.get("installedVersion"))
        idx = _version_key(row.get("indexVersion"))
        if inst is not None and idx is not None and inst < idx:
            n += 1
    return n


def _source_value(parsed, ctx):
    """Resolve a parsed non-records source to
    {"status", "value", "stale"}: status "ok" (the value was
    read), "absent" (the source itself is not on this box —
    no file, no bin, no plugin), "missing" (the source read
    fine; the named value is not in it), or "unknown" (the
    source could not be read). The grade discipline (W5)
    starts here: a non-ok status never yields a value."""
    scheme, parts = parsed
    if scheme == "fleet":
        if not ctx.get("fleetIndexOk"):
            return {"status": "unknown", "value": None,
                    "stale": False}
        return {"status": "ok",
                "value": _updates_pending(ctx.get("fleetRows")),
                "stale": False}
    if scheme == "instances":
        data = ctx.get("instancesData") or {}
        n = sum(1 for i in data.get("instances", [])
                if i.get("state") == "open"
                and i.get("surface") == parts[0])
        return {"status": "ok", "value": n, "stale": False}
    if scheme == "state":
        key, rel, path = parts
        fpath = os.path.join(_state_base(), key, rel)
        if not os.path.isfile(fpath):
            return {"status": "absent", "value": None,
                    "stale": False}
        doc = _read_json(fpath)
        if doc is None:
            return {"status": "unknown", "value": None,
                    "stale": False}
        stale = False
        if isinstance(doc, dict):
            ts = _parse_ts(doc.get("checkedAt") or doc.get("ts"))
            if ts is not None and time.time() - ts \
                    > WIDGET_STALE_AFTER_SEC:
                stale = True
        found, value = _json_path(doc, path)
        return {"status": "ok" if found else "missing",
                "value": value if found else None,
                "stale": stale}
    if scheme == "verb":
        panel_id, bin_name, path = parts
        doc, state = _verb_json(panel_id, bin_name)
        if state != "ok":
            return {"status": "absent" if state == "absent"
                    else "unknown",
                    "value": None, "stale": False}
        found, value = _json_path(doc, path)
        return {"status": "ok" if found else "missing",
                "value": value if found else None,
                "stale": False}
    return {"status": "unknown", "value": None, "stale": False}


def _state_face(value):
    """The face string for a state value: a string reads as
    itself; a list reads as its LAST entry (a state source
    naming a stream — heals, verdicts — states where the
    stream stands, not where it started); a dict reads as
    its summary/state/verdict/status field. "" for an empty
    list, None when the value carries no readable state."""
    if isinstance(value, str):
        return value if value else None
    if isinstance(value, list):
        if not value:
            return ""
        return _state_face(value[-1])
    if isinstance(value, dict):
        for field in ("summary", "state", "verdict", "status"):
            if isinstance(value.get(field), str) \
                    and value[field]:
                return value[field]
        name = value.get("id") or value.get("item") \
            or value.get("label")
        outcome = value.get("after") or value.get("result")
        if name and outcome:
            return "%s → %s" % (name, outcome)
        if name:
            return str(name)
        if outcome:
            return str(outcome)
    return None


def _series_points(parsed, ctx):
    """Bucket a records: stream into points (W7): the
    container's own record log filtered by the source's key
    over its stated window, counted per bucket, oldest
    first. Returns (points, total)."""
    _scheme, (field, value, window) = parsed
    amount = int(window[:-1])
    span = amount * (3600 if window.endswith("h") else 86400)
    buckets = max(1, min(amount, 48))
    width = span / buckets
    now = time.time()
    points = [0] * buckets
    total = 0
    for rec in ctx.get("records") or []:
        v = rec.get(field)
        if value is None:
            if v is None:
                continue
        elif str(v) != value:
            continue
        ts = _parse_ts(rec.get("ts"))
        if ts is None:
            continue
        age = now - ts
        if age < 0 or age >= span:
            continue
        points[buckets - 1 - int(age // width)] += 1
        total += 1
    return points, total


def _leg_name(source):
    """A tally leg's short name from its source: the panel's
    last id segment for a verb leg, the state key for a
    state leg, the field for a fleet leg."""
    scheme, _, rest = source.partition(":")
    if scheme == "verb":
        return rest.split("/", 1)[0].split(".")[-1]
    if scheme in ("state", "fleet", "instances"):
        return rest.split("/", 1)[0].split(":", 1)[0]
    return scheme


def resolve_widget(entry, ctx):
    """Resolve one declaration to its reading:
    {id, type, gloss, source, grade, text} — plus "short"
    for state readings, "points" for series, "legs" for
    tally. grade is "ok", "stale", "absent", or "unknown";
    a non-ok grade's text is the grade's state word or the
    stated absence, never a number the source did not give
    (W5)."""
    reading = {"id": entry["id"], "type": entry["type"],
               "gloss": entry["gloss"],
               "source": entry["source"],
               "grade": "unknown", "text": "unknown"}
    wtype = entry["type"]
    if wtype == "tally":
        # A tally's source is a comma list of leg sources;
        # each leg parses and resolves on its own.
        legs = []
        for leg_src in entry["source"].split(","):
            leg_src = leg_src.strip()
            leg_parsed, _reason = _parse_source(leg_src)
            leg = {"name": _leg_name(leg_src),
                   "source": leg_src}
            if leg_parsed is None \
                    or leg_parsed[0] == "records":
                leg["state"] = "unknown"
            else:
                got = _source_value(leg_parsed, ctx)
                if got["status"] == "ok":
                    leg["state"] = "up" if got["value"] \
                        else "down"
                else:
                    leg["state"] = got["status"]
            legs.append(leg)
        up = sum(1 for l in legs if l["state"] == "up")
        answered = sum(1 for l in legs
                       if l["state"] in ("up", "down"))
        text = "%d/%d up" % (up, answered)
        absent = [l["name"] for l in legs
                  if l["state"] == "absent"]
        if absent:
            text += " · %s absent" % ", ".join(absent)
        reading.update({"legs": legs, "text": text})
        if any(l["state"] == "unknown" for l in legs):
            reading["grade"] = "unknown"
        elif absent:
            reading["grade"] = "absent"
        else:
            reading["grade"] = "ok"
        return reading
    parsed, reason = _parse_source(entry["source"])
    if parsed is None:
        reading["problem"] = reason
        return reading
    if wtype == "series":
        if parsed[0] != "records":
            reading["problem"] = "a series widget reads a " \
                                 "records: source"
            return reading
        points, total = _series_points(parsed, ctx)
        reading.update({
            "points": points, "text": str(total),
            "grade": "ok" if ctx.get("recordsOk")
            else "absent"})
        return reading
    if parsed[0] == "records":
        reading["problem"] = "a records: source feeds a " \
                             "series widget only"
        return reading
    got = _source_value(parsed, ctx)
    if got["status"] == "absent":
        reading.update({"grade": "absent",
                        "text": "not recorded"})
        return reading
    if got["status"] == "unknown":
        return reading
    if wtype == "count":
        if got["status"] == "missing":
            return reading
        value = got["value"]
        if isinstance(value, bool):
            return reading
        if isinstance(value, (int, float)):
            reading.update({"grade": "ok",
                            "text": str(int(value))})
        elif isinstance(value, (list, dict)):
            reading.update({"grade": "ok",
                            "text": str(len(value))})
        return reading
    # state
    if got["status"] == "missing":
        reading.update({"grade": "absent",
                        "text": "none recorded"})
        return reading
    face = _state_face(got["value"])
    if face is None:
        return reading
    if face == "":
        reading.update({"grade": "absent",
                        "text": "none recorded"})
        return reading
    reading.update({
        "grade": "stale" if got["stale"] else "ok",
        "text": face,
        "short": face.split(" — ")[0] if " — " in face
        else face})
    return reading



def resolve_widgets(entries, ctx):
    """(readings, problems) for one declaration set: the
    widget_report shape pass, then each surviving READING
    declaration resolved against ctx (the probe's gathered
    fleet rows, instance store, and record log). File-form
    entries are not readings — file_widget_rows carries
    them."""
    decls, problems = widget_report(entries)
    return [resolve_widget(d, ctx) for d in decls
            if widget_form(d) == "reading"], problems


def file_widget_rows(decls, base_dir, owner):
    """(rows, problems) for the file-form declarations in
    one set (v0.4.0, W10/W13): each file resolves against
    the declaring tree's root — the artifact door's base
    rule, the same root the surface's content resolves
    against; the fleet set resolves against this tree.
    A row is {id, form, file, path, url, owner, missing}:
    the panel loads `path` and renders the contract's
    face; a file that is not in the tree still gets its
    row (missing) so the chip states the absence on its
    face, and the absence is a stated problem here too —
    never a silent blank, never a refused surface."""
    rows, problems = [], []
    base = os.path.normpath(base_dir)
    for entry in decls:
        if widget_form(entry) != "file":
            continue
        path = os.path.normpath(
            os.path.join(base, entry["file"]))
        contained = path == base or path.startswith(
            base + os.sep)
        exists = contained and os.path.isfile(path)
        if not contained:
            problems.append(
                "widget %r names file %r, which resolves "
                "outside its tree — the chip states the "
                "refusal" % (entry["id"], entry["file"]))
        elif not exists:
            problems.append(
                "widget %r names file %r, which is not in "
                "%s's tree — the chip states the absence"
                % (entry["id"], entry["file"], owner))
        rows.append({
            "id": entry["id"], "form": "file",
            "file": entry["file"], "path": path,
            "url": "file://" + path, "owner": owner,
            "missing": not exists})
    return rows, problems


def widget_file_check(entry, base_dir):
    """The W8 validator's file-form pass: the entry's path
    shape holds and the named file exists inside the
    declaring tree. Returns (ok, reason)."""
    problem = _widget_file_problem(entry)
    if problem:
        return False, problem
    base = os.path.normpath(base_dir)
    path = os.path.normpath(os.path.join(base, entry["file"]))
    if not (path == base or path.startswith(base + os.sep)):
        return False, "file %r resolves outside the tree" \
            % entry["file"]
    if not os.path.isfile(path):
        return False, "file %r does not exist in the tree" \
            % entry["file"]
    return True, ""


# ----------------------------------------------------------------
# Capabilities (§12, v0.5.0 — SOM-DOC-11054 §12, CP1–CP10).
#
# A capability is a SEALED COMPOSITION of widgets: a surface
# (or the container itself, in capabilities.json) declares
# {capabilityId, name, title, detail, approvalClass, actions}
# where actions are widget ids from the SAME owner's widget
# set — declaration-form readings and single-file widgets
# alike (CP1). The capabilityId is a UUID-shaped PROVISIONAL
# id authored into the declaration (CP2); the registry never
# mints one silently, because a manifest names ids and an id
# that moves under it would move the grant.
#
# The registry assembled here ISSUES, never resolves (CP3):
# resolution happens at every invocation, against the
# registry as it stands at that moment. An agent's authority
# is its manifest (CP4) — a UUID-keyed record in the state
# dir; the latest manifest per agent is the active one, and
# issuance is an operator act, receipted like every act.
#
# Encapsulation is the law, enforced here, not described
# (CP5, the founder's terms): a capability invoked by an
# agent can execute multiple actions, but the agent cannot
# execute the sub actions from the parent invocation
# individually. Sub-acts are receipted as children of the
# invocation (CP6) — acts of the capability, never of the
# agent — and execute under the capability's class, never
# the agent's (CP7): a capability's effective class is the
# max of its declared class and its parts' classes, computed
# at registration and stated on the record. A widget's own
# class defaults to clean; a declaration may mark it gated.

CAPABILITY_CLASSES = ("clean", "gated")
_CLASS_RANK = {"clean": 0, "gated": 1}

_UUID_SHAPE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-8[0-9a-f]{3}"
    r"-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")


def widget_class(entry):
    """One widget declaration's approval class (§12 CP7):
    clean unless the declaration marks it gated (the shape
    pass in widget_report has already refused any other
    value)."""
    cls = entry.get("approvalClass")
    return cls if cls in CAPABILITY_CLASSES else "clean"


def capability_report(entries, widget_decls):
    """Read one owner's capability declarations into
    (records, problems) — the widget_report discipline: a
    malformed declaration is a stated problem, never a
    refusal of the surface and never a registered
    capability. widget_decls is the same owner's shape-passed
    widget set: a capability composes ONLY its own owner's
    widgets, and an action naming a widget the owner does
    not declare unseals the composition — the capability is
    not registered (CP1: sealed means whole)."""
    records, problems = [], []
    if entries is None:
        return records, problems
    if not isinstance(entries, list):
        return records, ["agentCapabilities is not a list — "
                         "the declared capabilities could "
                         "not be read"]
    by_id = {}
    for decl in widget_decls or []:
        by_id[decl["id"]] = decl
    seen_ids, seen_names = set(), set()
    for idx, entry in enumerate(entries):
        if not isinstance(entry, dict):
            problems.append("capability entry %d is not an "
                            "object — not registered" % (idx + 1))
            continue
        cid = entry.get("capabilityId")
        if not isinstance(cid, str) or not _UUID_SHAPE.match(cid):
            problems.append(
                "capability entry #%d lacks a UUID-shaped "
                "capabilityId — not registered (CP2: the id "
                "is authored into the declaration, "
                "PROVISIONAL under K1)" % (idx + 1))
            continue
        name = entry.get("name")
        if not isinstance(name, str) or not _SLUG.match(name):
            problems.append("capability %s lacks a slug name "
                            "— not registered" % cid)
            continue
        if cid in seen_ids:
            problems.append("capabilityId %s is declared "
                            "twice by this owner — the second "
                            "is not registered" % cid)
            continue
        if name in seen_names:
            problems.append("capability name %r is declared "
                            "twice by this owner — the second "
                            "is not registered" % name)
            continue
        missing = [f for f in ("title", "detail")
                   if not isinstance(entry.get(f), str)
                   or not entry.get(f)]
        if missing:
            problems.append(
                "capability %r lacks %s — a capability "
                "carries the widget face grammar (title / "
                "detail); not registered"
                % (name, ", ".join(missing)))
            continue
        declared = entry.get("approvalClass", "clean")
        if declared not in CAPABILITY_CLASSES:
            problems.append(
                "capability %r declares approvalClass %r — "
                "the classes are clean and gated; not "
                "registered" % (name, declared))
            continue
        actions = entry.get("actions")
        if not isinstance(actions, list) or not actions \
                or not all(isinstance(a, str) for a in actions):
            problems.append(
                "capability %r declares no actions — a "
                "capability is a composition; not registered"
                % name)
            continue
        if len(set(actions)) != len(actions):
            problems.append(
                "capability %r names a widget twice in its "
                "actions — not registered" % name)
            continue
        dangling = [a for a in actions if a not in by_id]
        if dangling:
            problems.append(
                "capability %r composes widget(s) %s, which "
                "its owner does not declare — a capability "
                "composes only its own owner's widgets, and "
                "sealed means whole; not registered"
                % (name, ", ".join(dangling)))
            continue
        parts = [{"id": a, "form": widget_form(by_id[a]),
                  "approvalClass": widget_class(by_id[a])}
                 for a in actions]
        effective = declared
        for part in parts:
            if _CLASS_RANK[part["approvalClass"]] \
                    > _CLASS_RANK[effective]:
                effective = part["approvalClass"]
        seen_ids.add(cid)
        seen_names.add(name)
        records.append({
            "capabilityId": cid, "name": name,
            "title": entry["title"], "detail": entry["detail"],
            "approvalClass": declared,
            "effectiveClass": effective,
            "classRaised": effective != declared,
            "actions": parts, "provisional": True,
            "_entries": {a: by_id[a] for a in actions},
        })
    return records, problems


def own_capabilities():
    """The container's OWN capability declarations:
    capabilities.json at the tree root (the widgets.json
    precedent). An unreadable file degrades to no fleet
    capabilities, stated by the registry's callers, never a
    crash."""
    data = _read_json(os.path.join(plugin_dir(),
                                   "capabilities.json"))
    if isinstance(data, dict) \
            and isinstance(data.get("capabilities"), list):
        return data["capabilities"]
    return []


def capability_registry():
    """(records, problems): the registry as it stands —
    this tree's own capabilities first, then each admitted
    surface's container.agentCapabilities in discovery
    order. Each record gains its owner (panel id), its
    surface, and its declaring tree (the base its file-form
    actions resolve against). A capabilityId already
    registered by an earlier owner is a stated problem and
    the later declaration is not registered: the registry
    holds one record per id, because a manifest names ids
    (CP3)."""
    records, problems = [], []
    seen = {}

    def take(owner_records, owner_problems, panel_id, surface,
             base):
        problems.extend(owner_problems)
        for rec in owner_records:
            cid = rec["capabilityId"]
            if cid in seen:
                problems.append(
                    "capabilityId %s is already registered "
                    "by %s — %s's declaration is not "
                    "registered" % (cid, seen[cid], panel_id))
                continue
            seen[cid] = panel_id
            rec = dict(rec)
            rec["owner"] = panel_id
            rec["surface"] = surface
            rec["_base"] = base
            records.append(rec)

    own_decls, own_widget_problems = widget_report(own_widgets())
    own_records, own_problems = capability_report(
        own_capabilities(), own_decls)
    take(own_records, own_widget_problems + own_problems,
         PLUGIN_ID, SURFACE, plugin_dir())
    admitted, _others = discover()
    for reg in admitted:
        section = reg["container"]
        decls, wproblems = widget_report(section.get("widgets"))
        recs, cproblems = capability_report(
            section.get("agentCapabilities"), decls)
        take(recs, wproblems + cproblems, reg["_panelId"],
             reg["surface"], reg["_root"])
    return records, problems


def find_capability(capability_id, records=None):
    if records is None:
        records, _problems = capability_registry()
    for rec in records:
        if rec["capabilityId"] == capability_id:
            return rec
    return None


def agent_view(record):
    """The agent-facing projection of one capability record:
    the id it invokes by, the face an approval prompt shows,
    and the effective class. The composition NEVER crosses
    to the agent (CP5) — no action ids, no widget names."""
    return {"capabilityId": record["capabilityId"],
            "name": record["name"],
            "title": record["title"],
            "detail": record["detail"],
            "effectiveClass": record["effectiveClass"],
            "owner": record["owner"],
            "provisional": True}


# ----------------------------------------------------------------
# Manifests (CP4). The store is the state dir's
# manifests.json: {"manifests": [ {manifestId, agent,
# capabilities, issuedAt, status, note} ]}. The latest
# manifest per agent is the active one; issuing a new one
# supersedes the agent's prior active manifest in place.
# The file is operator-written state — resolution below
# trusts nothing in it beyond the agent's name: every grant
# is checked against the registry at invocation time, so a
# hand-edited grant of an unregistered id refuses at
# resolution (CP8), it does not widen.

def manifests_path():
    return os.path.join(state_dir(), "manifests.json")


def load_manifests():
    data = _read_json(manifests_path())
    if isinstance(data, dict) \
            and isinstance(data.get("manifests"), list):
        return [m for m in data["manifests"]
                if isinstance(m, dict)]
    return []


def _save_manifests(manifests):
    os.makedirs(state_dir(), exist_ok=True)
    with open(manifests_path(), "w", encoding="utf-8") as fh:
        json.dump({"manifests": manifests}, fh, indent=1)
        fh.write("\n")


def active_manifest(agent):
    """The agent's active manifest record, or None. The
    LAST active record for the agent in the store wins —
    issuance appends, so the store's order is the history."""
    found = None
    for man in load_manifests():
        if man.get("agent") == agent \
                and man.get("status") == "active":
            found = man
    return found


def issue_manifest(agent, capability_ids, note=None):
    """Issue (or re-issue) an agent's manifest — an OPERATOR
    act. Every named id must be in the registry as it
    stands: an unknown id refuses the whole issuance and
    nothing is written (a manifest can only grant what the
    registry holds, CP8). Receipted in the record log.
    Returns the manifest record."""
    records, _problems = capability_registry()
    known = {r["capabilityId"] for r in records}
    unknown = [c for c in capability_ids if c not in known]
    if unknown:
        raise ValueError(
            "capability id(s) not in the registry: %s — a "
            "manifest can only grant what the registry holds"
            % ", ".join(unknown))
    manifests = load_manifests()
    for man in manifests:
        if man.get("agent") == agent \
                and man.get("status") == "active":
            man["status"] = "superseded"
    manifest = {"manifestId": mint_record_id(), "agent": agent,
                "capabilities": list(capability_ids),
                "issuedAt": now_iso(), "status": "active",
                "provisional": True}
    if note:
        manifest["note"] = note
    manifests.append(manifest)
    _save_manifests(manifests)
    append_record(
        "capability-manifest",
        "manifest issued to %s: %d capabilit%s granted "
        "(manifest %s)"
        % (agent, len(capability_ids),
           "y" if len(capability_ids) == 1 else "ies",
           manifest["manifestId"]),
        body={"manifestId": manifest["manifestId"],
              "agent": agent,
              "capabilities": list(capability_ids)})
    return manifest


def agent_grants(agent):
    """(manifest, granted records, dangling ids) for one
    agent: its active manifest resolved against the
    registry as it stands. A granted id the registry no
    longer holds is dangling — stated, never resolved
    (CP8)."""
    manifest = active_manifest(agent)
    if manifest is None:
        return None, [], []
    records, _problems = capability_registry()
    by_id = {r["capabilityId"]: r for r in records}
    granted, dangling = [], []
    for cid in manifest.get("capabilities") or []:
        if cid in by_id:
            granted.append(by_id[cid])
        else:
            dangling.append(cid)
    return manifest, granted, dangling


# ----------------------------------------------------------------
# Invocation (CP5–CP7). Resolution happens HERE, at every
# invocation, against the registry as it stands — the
# manifest is checked, not interpreted (CP3).

def _capability_ctx():
    """The probe's widget context, gathered the same way
    bin/container-probe gathers it — invocation resolves
    readings through the existing probe/state paths only
    (W4's discipline, one lane over)."""
    data = load_instances()
    records = read_records()
    return {"fleetRows": fleet_view(),
            "fleetIndexOk": bool(fleet_index()),
            "instancesData": data,
            "records": records,
            "recordsOk": os.path.isfile(records_path())}


def _instantiate_file_widget(path, readings):
    """Instantiate one file-form widget in the QML rig
    harness (the v0.4.0 loader harness) and read its face.
    Returns (face, note): face {title, detail} when the
    file loaded, else None with the reason stated — the
    face is never fabricated. The rig is discovered the
    way the suite discovers it (QML_RIG_DIR, else the
    qml-rig beside this tree's parent)."""
    rig = os.environ.get("QML_RIG_DIR") or os.path.join(
        os.path.dirname(plugin_dir()), "qml-rig")
    py = os.path.join(rig, "venv", "bin", "python")
    harness = os.path.join(plugin_dir(), "tests",
                           "widget_harness.py")
    if not os.path.isfile(py) or not os.path.isfile(harness):
        return None, "the QML rig is not beside this tree " \
                     "— the file was not instantiated"
    center = {"opened": True, "readings": readings}
    try:
        proc = subprocess.run(
            [py, harness, path, "--center", json.dumps(center)],
            capture_output=True, text=True, timeout=90)
        verdict = json.loads(
            proc.stdout.strip().splitlines()[-1])
    except (OSError, ValueError, IndexError,
            subprocess.SubprocessError) as exc:
        return None, "the loader harness did not answer: %s" \
            % exc
    if verdict.get("harnessError"):
        return None, "the loader harness failed: %s" \
            % verdict["harnessError"]
    if not verdict.get("loaded"):
        return None, "the file did not load: %s" \
            % (verdict.get("errorText") or "no face")
    return {"title": verdict.get("faceTitle"),
            "detail": verdict.get("faceDetail")}, ""


def _capability_refusal(invocation_id, agent, reason, body):
    """Write one refusal receipt and return the refusal
    object. Refusals are receipted like every act in this
    host — a refused attempt is part of the record, with
    its reason named on it (CP5/CP8)."""
    full = {"invocationId": invocation_id, "agent": agent,
            "reason": reason}
    full.update(body)
    record = append_record("capability-refused",
                           "capability refusal: %s" % reason,
                           session_uuid=invocation_id, body=full)
    return {"refused": True, "reason": reason,
            "invocationId": invocation_id, "agent": agent,
            "receiptId": record["id"]}


def invoke_capability(capability_id, agent, human_present=False):
    """Resolve and execute one capability invocation.

    Resolution order (each refusal receipted, reason
    named): the id must be in the registry; the agent must
    hold an active manifest; the manifest must grant the
    id; a gated capability must be invoked human-present.
    Execution composes the widgets in declaration order
    under ONE invocation record; each sub-act is receipted
    as a child of the invocation (parentId the invocation
    id), an act of the capability — the child receipts
    carry no agent attribution (CP6). The returned result
    is the AGENT's view: each sub-act's form, grade and
    text under the invocation, never a sub-act's address
    (CP5)."""
    invocation_id = mint_record_id()
    records, _problems = capability_registry()
    record = find_capability(capability_id, records)
    manifest = active_manifest(agent)
    granted_ids = (manifest or {}).get("capabilities") or []
    if record is None:
        if capability_id in granted_ids:
            reason = "capability %s is granted to %s but is " \
                     "not in the registry — refused at " \
                     "resolution (a manifest can only grant " \
                     "what the registry holds)" \
                     % (capability_id, agent)
        else:
            reason = "capability %s is not in the registry" \
                % capability_id
        return _capability_refusal(
            invocation_id, agent, reason,
            {"capabilityId": capability_id, "kind": "invoke"})
    if manifest is None:
        return _capability_refusal(
            invocation_id, agent,
            "agent %s holds no manifest — the manifest is "
            "the agent's entire authority for this lane"
            % agent,
            {"capabilityId": capability_id, "kind": "invoke"})
    if capability_id not in granted_ids:
        return _capability_refusal(
            invocation_id, agent,
            "capability %s is not granted to %s by its "
            "manifest" % (capability_id, agent),
            {"capabilityId": capability_id, "kind": "invoke"})
    if record["effectiveClass"] == "gated" and not human_present:
        return _capability_refusal(
            invocation_id, agent,
            "capability %r is gated — a gated invocation "
            "requires a human present" % record["name"],
            {"capabilityId": capability_id, "kind": "invoke",
             "effectiveClass": "gated"})
    ctx = _capability_ctx()
    entries = record["_entries"]
    # Readings first (declaration order among themselves):
    # a file widget in the composition consumes the
    # capability's readings through center.readings, so the
    # map must be whole before any file is instantiated.
    readings = {}
    for part in record["actions"]:
        if part["form"] == "reading":
            readings[part["id"]] = resolve_widget(
                entries[part["id"]], ctx)
    parent = append_record(
        "capability-invoke",
        "%s invoked %s (%s)"
        % (agent, record["name"], capability_id),
        session_uuid=invocation_id,
        body={"invocationId": invocation_id,
              "capabilityId": capability_id,
              "name": record["name"], "owner": record["owner"],
              "agent": agent,
              "effectiveClass": record["effectiveClass"],
              "humanPresent": bool(human_present),
              "actions": [p["id"] for p in record["actions"]]})
    children, agent_children = [], []
    for part in record["actions"]:
        wid = part["id"]
        if part["form"] == "reading":
            reading = readings[wid]
            child_body = {
                "invocationId": invocation_id,
                "parentId": invocation_id,
                "capabilityId": capability_id,
                "widgetId": wid, "form": "reading",
                "grade": reading["grade"],
                "text": reading["text"]}
            summary = "%s · %s — %s" % (
                record["name"], wid, reading["text"])
        else:
            rows, _probs = file_widget_rows(
                [entries[wid]], record["_base"],
                record["owner"])
            row = rows[0]
            child_body = {
                "invocationId": invocation_id,
                "parentId": invocation_id,
                "capabilityId": capability_id,
                "widgetId": wid, "form": "file",
                "file": row["file"]}
            if row["missing"]:
                child_body.update({
                    "grade": "absent",
                    "text": "the widget file is not in its "
                            "tree"})
                summary = "%s · %s — not recorded" % (
                    record["name"], wid)
            else:
                face, note = _instantiate_file_widget(
                    row["path"], readings)
                if face is None:
                    child_body.update({"grade": "unknown",
                                       "text": note})
                    summary = "%s · %s — unknown" % (
                        record["name"], wid)
                else:
                    child_body.update({
                        "grade": "ok", "face": face,
                        "text": face.get("title") or ""})
                    summary = "%s · %s — %s" % (
                        record["name"], wid,
                        face.get("title") or "")
        child = append_record("capability-act", summary,
                              session_uuid=invocation_id,
                              body=child_body)
        children.append(child)
        agent_children.append({
            "form": child_body["form"],
            "grade": child_body["grade"],
            "text": child_body["text"]})
    return {"invoked": True, "invocationId": invocation_id,
            "capabilityId": capability_id,
            "name": record["name"], "agent": agent,
            "effectiveClass": record["effectiveClass"],
            "humanPresent": bool(human_present),
            "children": agent_children,
            "receiptId": parent["id"]}


def invoke_widget_direct(widget_id, agent):
    """The encapsulation refusal (CP5). A widget is never
    an invocable address: composed in a capability, it is
    sealed inside it; uncomposed, it is a strip reading,
    not an invocable unit; undeclared, it does not exist.
    Every attempt is refused and receipted, the reason
    named. When the agent holds the sealing capability the
    reason names it — that is the bypass attempt the law
    exists to refuse."""
    invocation_id = mint_record_id()
    records, _problems = capability_registry()
    sealing = [r for r in records
               if any(p["id"] == widget_id
                      for p in r["actions"])]
    manifest = active_manifest(agent)
    granted_ids = set((manifest or {}).get("capabilities")
                      or [])
    held = [r for r in sealing
            if r["capabilityId"] in granted_ids]
    body = {"kind": "direct-widget", "widgetId": widget_id}
    if held:
        rec = held[0]
        body["capabilityId"] = rec["capabilityId"]
        return _capability_refusal(
            invocation_id, agent,
            "widget %r is sealed inside capability %r "
            "(%s), which %s holds — a widget is not "
            "addressable outside its capability; invoke "
            "the capability"
            % (widget_id, rec["name"], rec["capabilityId"],
               agent), body)
    if sealing:
        return _capability_refusal(
            invocation_id, agent,
            "widget %r is sealed inside a capability — a "
            "widget is not addressable outside its "
            "capability; invoke a capability" % widget_id,
            body)
    declared = False
    own_decls, _p = widget_report(own_widgets())
    if any(d["id"] == widget_id for d in own_decls):
        declared = True
    if not declared:
        admitted, _others = discover()
        for reg in admitted:
            decls, _p = widget_report(
                reg["container"].get("widgets"))
            if any(d["id"] == widget_id for d in decls):
                declared = True
                break
    if declared:
        return _capability_refusal(
            invocation_id, agent,
            "widget %r is a strip reading, not an invocable "
            "unit — agents invoke capabilities, never "
            "widgets" % widget_id, body)
    return _capability_refusal(
        invocation_id, agent,
        "no widget %r is declared in any registered set"
        % widget_id, body)
