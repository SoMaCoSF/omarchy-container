import QtQuick

// A widget on OUR extension: it consumes center.readings
// and must receive each reading whole — value and grade
// together (W12). The harness feeds it a stale count;
// the face must show both.
Item {
  readonly property var upd: (center.readings
    && center.readings.updates) || null
  readonly property string title: upd
    ? String(upd.text) : "none"
  readonly property string detail: upd
    ? "grade " + String(upd.grade) : "no reading"
}
