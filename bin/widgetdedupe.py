#!/usr/bin/env python3
# Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
"""The strip dedupe (v0.5.1): one reading, one face.

A declared widget and a file widget can carry the SAME
reading — the container's own fleet-state.qml consumes the
updates / services / last-heal readings through
center.readings and renders them on its face, while
widgets.json also declares those readings as chips. On the
founder's box (2026-12-03 ~01:05 PT) the strip therefore
showed "updates pending" TWICE — the declared count chip
and the file chip saying the same thing — and the doubled
width helped push the header verbs off the window.

The rule: a declared widget and a file widget carrying the
same reading never both render. The file form REPLACES the
declared form for that reading: the declared row is marked
`replacedBy` (the panel's strip skips it as a chip; the
reading itself still resolves and still feeds
center.readings — the file widget consumes it there), the
file row names what it `carries`, and every replacement is
a stated note in the probe's problems, never a silent drop.

Carriage is read from the widget file's own text: the ids
it consumes through the readings extension —
reading("<id>"), readings["<id>"], readings.<id>. A file
that cannot be read carries nothing (its chip states the
absence on its own face, per W13).
"""

import os
import re

_PATTERNS = (
    re.compile(r"""reading\(\s*["']([^"']+)["']\s*\)"""),
    re.compile(r"""readings\[\s*["']([^"']+)["']\s*\]"""),
    re.compile(r"""readings\.([A-Za-z_][A-Za-z0-9_]*)"""),
)


def carried_readings(text):
    """The reading ids a widget file's text consumes
    through the readings extension, in first-use order."""
    found = []
    for pattern in _PATTERNS:
        for match in pattern.finditer(text or ""):
            rid = match.group(1)
            if rid not in found:
                found.append(rid)
    return found


def apply_dedupe(widget_rows, file_rows):
    """Mark replacements across one declaration set (the
    fleet set, or one surface's set — carriage never crosses
    sets: a surface's file widget replaces that surface's
    declared readings, the fleet's its own).

    Mutates the rows: each file row gains `carries` (the
    declared reading ids it consumes, restricted to ids
    actually declared in this set); each replaced declared
    row gains `replacedBy` (the file widget's id). Returns
    the stated notes, one per replacement."""
    declared_ids = {row.get("id") for row in widget_rows}
    notes = []
    for frow in file_rows:
        carries = []
        if not frow.get("missing"):
            try:
                with open(frow.get("path", ""),
                          encoding="utf-8") as fh:
                    text = fh.read()
            except OSError:
                text = ""
            carries = [rid for rid in carried_readings(text)
                       if rid in declared_ids]
        frow["carries"] = carries
        for rid in carries:
            for wrow in widget_rows:
                if wrow.get("id") == rid \
                        and "replacedBy" not in wrow:
                    wrow["replacedBy"] = frow.get("id")
                    notes.append(
                        "reading %r is carried by file "
                        "widget %r — the declared chip is "
                        "not rendered; the file form "
                        "replaces it (the reading still "
                        "resolves for center.readings)"
                        % (rid, frow.get("id")))
    return notes
