#!/usr/bin/env python3
# Ghost Catalog: SOM-DOC-11056 | somacomarchy.container | SoMaCoSF
"""The widget loader harness (container v0.4.0, §11 W10).

Loads the tree's REAL WidgetFile.qml under a real Qt6
runtime (PySide6, offscreen, software scene graph) with
the qml-rig's stubs and registered Quickshell.Io types
(Process subclassed here to add the `exited` signal the
real Process carries; FileView is the rig's own type).
It points the host at one widget file with
one center object built from a JSON spec, lets it settle,
and prints the chip's verdict as one JSON object:
{loaded, faceTitle, faceDetail, errorText, opens}.

Usage:
  widget_harness.py <widget-file> [--center '<json>']
                    [--click]

The center spec's keys: opened (bool), readings (object).
Run it with the qml-rig's venv python; QML_RIG_DIR names
the rig (default: ../../qml-rig from this file). HOME is
the caller's — point it at a temp dir for hermetic runs.
"""

import json
import os
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QT_QUICK_BACKEND", "software")
os.environ.setdefault("QSG_RHI_BACKEND", "software")

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(HERE)
RIG = os.environ.get(
    "QML_RIG_DIR",
    os.path.normpath(os.path.join(HERE, "..", "..", "qml-rig")))

# The rig's syslibs (the .deb-extracted GL stack QtGui
# links against): LD_LIBRARY_PATH is cached by the loader
# at process start, so when the syslibs exist and the
# marker is unset, re-exec once with the path in place.
_SYSLIBS = os.path.join(
    RIG, "syslibs", "usr", "lib", "x86_64-linux-gnu")
if os.path.isdir(_SYSLIBS) \
        and os.environ.get("_WH_QML_LIBS") != "1":
    env = dict(os.environ)
    env["_WH_QML_LIBS"] = "1"
    env["LD_LIBRARY_PATH"] = _SYSLIBS + os.pathsep \
        + env.get("LD_LIBRARY_PATH", "")
    os.execvpe(sys.executable,
               [sys.executable, os.path.abspath(__file__)]
               + sys.argv[1:], env)


def pump(app, seconds):
    end = time.time() + seconds
    while time.time() < end:
        app.processEvents()
        time.sleep(0.02)


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    center_spec = {"opened": True, "readings": {}}
    click = "--click" in argv
    for i, a in enumerate(argv):
        if a == "--center" and i + 1 < len(argv):
            center_spec.update(json.loads(argv[i + 1]))
    if len(args) < 1:
        print(__doc__)
        return 2
    widget_path = os.path.abspath(args[0])

    sys.path.insert(0, RIG)
    try:
        import rig_types
        from PySide6.QtCore import QMetaObject, QUrl, Signal
        from PySide6.QtGui import QGuiApplication
        from PySide6.QtQml import (QQmlComponent, QQmlEngine,
                                   qmlRegisterSingletonType,
                                   qmlRegisterType)
    except ImportError as exc:
        print(json.dumps({"harnessError": str(exc)}))
        return 3

    app = QGuiApplication(argv[:1])

    # The rig's registrations, with its Process subclassed
    # to add the `exited` signal the real Quickshell.Io
    # Process carries (upstream widget files handle
    # onExited; the rig's stub predates the need).
    class Process(rig_types.Process):
        exited = Signal(int)

        def _on_finished(self, code, status):
            super()._on_finished(code, status)
            self.exited.emit(code)

    qmlRegisterType(Process, "Quickshell.Io", 1, 0, "Process")
    qmlRegisterType(rig_types.StdioCollector,
                    "Quickshell.Io", 1, 0, "StdioCollector")
    qmlRegisterType(rig_types.SplitParser,
                    "Quickshell.Io", 1, 0, "SplitParser")
    qmlRegisterSingletonType(
        rig_types.ColorStub, "qs.Commons", 1, 0, "Color",
        lambda engine: rig_types.ColorStub())
    qmlRegisterType(rig_types.FileView,
                    "Quickshell.Io", 1, 0, "FileView")

    engine = QQmlEngine()
    # The harness's shadow stubs first (Quickshell.env),
    # then the rig's.
    engine.addImportPath(os.path.join(HERE, "rig-stubs"))
    engine.addImportPath(os.path.join(RIG, "stubs"))

    readings = json.dumps(center_spec.get("readings") or {})
    center_src = (
        "import QtQuick\n"
        "QtObject {\n"
        "  property color foreground: \"#e8e4d8\"\n"
        "  property color accent: \"#C9A227\"\n"
        "  property string fontFamily: \"Harness Sans\"\n"
        "  property string textFamily: \"Liberation Sans\"\n"
        "  property bool opened: %s\n"
        "  property var readings: %s\n"
        "  property var surface: null\n"
        "  property string sessionUuid: \"harness-session\"\n"
        "  property bool carrying: false\n"
        "  function openUrl(url) {}\n"
        "  function close() {}\n"
        "}\n" % ("true" if center_spec.get("opened") else "false",
                 readings))
    center_comp = QQmlComponent(engine)
    center_comp.setData(center_src.encode(),
                        QUrl("qrc:/harness-center.qml"))
    if center_comp.isError():
        print(json.dumps({"harnessError": "; ".join(
            e.toString() for e in center_comp.errors())}))
        return 3
    center = center_comp.create()
    # The center must outlive the host's use of it; park it
    # on the engine's root context object list by parenting
    # to the app.
    center.setParent(app)

    host_comp = QQmlComponent(
        engine, QUrl.fromLocalFile(
            os.path.join(TREE, "WidgetFile.qml")))
    if host_comp.isError():
        print(json.dumps({"harnessError": "; ".join(
            e.toString() for e in host_comp.errors())}))
        return 3
    host = host_comp.create()
    if host is None:
        print(json.dumps({"harnessError": "host did not "
                                         "create"}))
        return 3
    host.setProperty("center", center)
    host.setProperty("fileUrl",
                     QUrl.fromLocalFile(widget_path).toString())
    host.setProperty("filePath", widget_path)
    pump(app, 2.0)

    if click:
        widget = host.property("widget")
        if widget is not None:
            QMetaObject.invokeMethod(widget, "titleClicked")
            pump(app, 0.5)

    print(json.dumps({
        "loaded": bool(host.property("loaded")),
        "faceTitle": host.property("faceTitle"),
        "faceDetail": host.property("faceDetail"),
        "errorText": host.property("errorText"),
        "opens": bool(host.property("opens")),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
