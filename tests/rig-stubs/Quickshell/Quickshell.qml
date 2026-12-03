pragma Singleton
import QtQuick

// Harness shadow of the qml-rig's Quickshell stub (the
// widget harness's import path puts this directory first
// for its own runs only; the rig's renders are
// unaffected). Same surface as the rig's stub, plus
// env() — upstream widget files call Quickshell.env for
// their settings paths. The stub answers "" for every
// name: a widget that reads a settings file then takes
// its own load-failed fallback, which is the behavior
// the harness means to exercise. Recorded as a harness
// limitation in the container's BUILD.md.
QtObject {
  function execDetached(args) {
    console.log("[harness] Quickshell.execDetached "
                + "(stubbed): " + JSON.stringify(args))
  }
  function env(name) { return "" }
}
