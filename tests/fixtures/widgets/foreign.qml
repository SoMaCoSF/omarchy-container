import QtQuick

// An upstream-shaped widget: readonly title/detail, a
// titleClicked, and reads ONLY the portable subset of
// center (opened, foreground, accent, fontFamily,
// textFamily) — the shape the desktop and notification
// center hosts render. It must load against this host's
// center unchanged.
Item {
  id: root

  readonly property string title: "Foreign"
  readonly property string detail: center.opened
    ? "seen" : "covered"
  function titleClicked() {}

  Timer {
    interval: 60000
    running: center.opened
    repeat: true
  }

  Text {
    text: "glyph"
    color: center.accent
    font.family: center.fontFamily
  }
  Text {
    text: "words"
    color: center.foreground
    font.family: center.textFamily
  }
}
