import QtQuick
import Quickshell.Io
import qs.Commons

// One hosted widget FILE (SOM-DOC-11054 §11, W10–W13).
//
// The single-file contract, as the two upstream hosts
// practice it (jankeesvw's notification center,
// kosmosoid's desktop widgets — both MIT, SOM-DOC-11059 /
// SOM-DOC-11060): a widget is one QML file whose root
// Item carries title / detail properties and a
// titleClicked() signal, and which reads a `center`
// object it never declares — the host injects it. The
// loading mechanism mirrors the upstream cards: the file
// is read as TEXT and built with Qt.createQmlObject under
// this chip (whose `center` property is the panel's
// shared center object), so the widget resolves `center`
// from its host chain exactly as it does upstream, and
// saving the file reloads it (no engine URL cache hides
// an edit).
//
// Fail-on-the-widget (W13): a load error, a non-Item
// root, or a faceless root (neither title nor detail —
// the strip's one strictness beyond upstream, where the
// face is optional because a card has room for pure
// content; a strip chip IS its face) renders its error
// text in this chip's slot. Siblings and the strip are
// unaffected; nothing fails silently and nothing blanks.
//
// What the strip renders is the contract's FACE — title
// and detail, the same two lines a reading chip shows.
// The widget item itself is fully instantiated (its
// logic, timers, and the center.opened visibility
// discipline all live) in an invisible slot; its visual
// tree is not parented into the header, whose geometry
// discipline (v0.3.2) is one line per chip. Full-content
// rendering belongs to card hosts, not the strip.
Item {
  id: root

  // Set by the panel: the probe-resolved path row.
  property string filePath: ""
  property string fileUrl: ""
  property bool missing: false
  // The panel's shared center object (W11/W12), assigned
  // before the widget is created; the widget resolves the
  // bare identifier `center` through this item.
  property var center: null

  property var widget: null
  property string errorText: ""
  readonly property bool loaded: widget !== null
    && errorText === ""
  readonly property string faceTitle: loaded
    && widget.title !== undefined ? String(widget.title) : ""
  readonly property string faceDetail: loaded
    && widget.detail !== undefined
    ? String(widget.detail) : ""
  readonly property bool opens: loaded
    && typeof widget.titleClicked === "function"

  implicitWidth: face.implicitWidth
  implicitHeight: face.implicitHeight

  FileView {
    id: source
    path: root.filePath
    watchChanges: true
    blockAllReads: true
    printErrors: false
    onFileChanged: settle.restart()
    onLoaded: root.load()
    onLoadFailed: {
      root.errorText = "widget file not found: "
        + root.filePath
    }
  }
  Timer {
    id: settle
    interval: 150
    onTriggered: { source.reload(); root.load() }
  }

  function load() {
    var old = widget
    widget = null
    errorText = ""
    if (old) old.destroy()
    if (root.filePath === "") return
    var text = ""
    try { text = source.text() } catch (e) { text = "" }
    if (text === "") {
      errorText = "widget file not found: " + root.filePath
      return
    }
    var made = null
    try {
      made = Qt.createQmlObject(text, slot, root.fileUrl)
    } catch (failure) {
      var all = failure.qmlErrors || []
      errorText = all.length === 0 ? String(failure)
        : all.map(function (one) {
            return "line " + one.lineNumber + ": "
              + one.message
          }).join("\n")
      return
    }
    if (!(made instanceof Item)) {
      errorText = "a widget has to be an Item"
      made.destroy()
      return
    }
    if (made.title === undefined
        && made.detail === undefined) {
      errorText = "the root Item carries neither title "
        + "nor detail — not the widget contract"
      made.destroy()
      return
    }
    widget = made
  }

  // The widget's home: instantiated, invisible. Its width
  // follows the chip so width-relative bindings compute;
  // its tree never enters the header's layout.
  Item {
    id: slot
    visible: false
    width: root.width
    height: 0
  }

  // The face: the same two lines, caps, and text
  // discipline as a reading chip (CT7, v0.3.2).
  Row {
    id: face
    spacing: 4
    visible: root.errorText === ""

    TextEdit {
      width: Math.min(implicitWidth, 150)
      clip: true
      text: root.faceTitle
      readOnly: true
      selectByMouse: true
      wrapMode: TextEdit.NoWrap
      font.bold: true
      font.pixelSize: Style.font.body
      color: Color.foreground
    }
    TextEdit {
      width: Math.min(implicitWidth, 170)
      clip: true
      text: root.faceDetail
      readOnly: true
      selectByMouse: true
      wrapMode: TextEdit.NoWrap
      font.pixelSize: Style.font.caption
      color: Qt.darker(Color.foreground, 1.6)
    }
  }

  MouseArea {
    anchors.fill: face
    enabled: root.opens
    cursorShape: root.opens ? Qt.PointingHandCursor
      : Qt.ArrowCursor
    onClicked: if (root.widget) root.widget.titleClicked()
  }

  // The failure, on the widget's own face (W13): one
  // line, clipped at the chip's cap — the first line of a
  // load error is its informative line.
  TextEdit {
    visible: root.errorText !== ""
    width: Math.min(implicitWidth, 320)
    clip: true
    text: root.errorText
    readOnly: true
    selectByMouse: true
    wrapMode: TextEdit.NoWrap
    font.pixelSize: Style.font.caption
    color: Color.urgent
  }
}
