import QtQuick

// Fleet state — SoMaCoSF's own widget in the single-file
// contract (SOM-DOC-11054 §11, W14). The face is the
// container's own readings, consumed through the center
// superset's readings extension: updates pending, the
// services tally, the last heal. The reading rule binds
// here as it binds the strip's chips (W5/W12): a reading's
// text already carries its grade — a non-ok grade reads
// as its state word — so this face echoes the text and
// never invents a number the probe did not resolve.
//
// Portability discipline: `readings` is OUR extension,
// not part of the contract's portable subset (W11). On a
// foreign host (the desktop cards, the notification
// center) it is absent, and this file degrades to a plain
// subset face instead of failing — the guard below is
// the whole mechanism.

Item {
  id: root

  readonly property var readings: {
    if (typeof center === "undefined" || !center
        || center.readings === undefined
        || !center.readings)
      return ({})
    return center.readings
  }

  function reading(id) {
    var r = root.readings[id]
    return r === undefined ? null : r
  }

  readonly property string title: {
    var u = reading("updates")
    if (!u) return "fleet"
    return String(u.text) + " updates pending"
  }

  readonly property string detail: {
    var parts = []
    var s = reading("services")
    if (s) parts.push("services " + String(s.text))
    var h = reading("last-heal")
    if (h) parts.push("heal "
      + String(h.short !== undefined && h.short
               ? h.short : h.text))
    return parts.join(" · ")
  }

  implicitWidth: 0
  implicitHeight: 0
}
