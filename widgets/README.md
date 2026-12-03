<!--
Ghost Catalog
SOM-DOC-11056-v1.0.0
Title: widgets/ — the container's hosted widget files and their provenance
Status: SHIPPED with container v0.4.0
-->

# widgets/ — hosted widget files

The container's own file-form widgets (SOM-DOC-11054 §11,
W10–W14) live here. A surface may equally keep its widget
files in its own tree; the path in its declaration is
resolved against its tree's root.

```mermaid
flowchart LR
    DECL["widgets.json / a registration's<br/>container.widgets entry {id, file}"] --> PROBE["container-probe<br/>path resolved, existence stated"]
    PROBE --> HOST["Panel.qml + WidgetFile.qml<br/>loads the file's text, injects center"]
    HOST --> FACE["the chip renders the file's<br/>title / detail — or its error"]
```

## Provenance

- `fleet-state.qml` — **ours** (SoMaCoSF). The fleet's
  readings (updates, services, last heal) as one file in
  the contract, consuming the center superset's `readings`
  extension and degrading to a subset face on foreign
  hosts.
- `weather.qml` — **upstream, UNMODIFIED.**
  kosmosoid/omarchy-desktop-widgets at pin
  `004e85622e1a99adc91559aef275a140eca2c1a0`,
  sha256 `8b8a82d859cbc1b03ab429a2484cbf2a419aded318fc220b22876385231a84dc`.
  MIT, Copyright (c) 2026 kosmosoid (LICENSE read at the
  pin, holder verified 2026-12-03). Carried as the
  compatibility proof for the hosted contract (W14): it
  loads in this host against the portable subset, and it
  is **not declared in the live strip** — the strip is
  readings-first (W1), and weather is not a fleet reading.
- `KLang.qml` — **upstream, UNMODIFIED**, same pin,
  sha256 `97f2f5afd06b976813041e0e745a8fcefda74495ef73203c20b423b9830ffc21`.
  The weather widget's sibling i18n part; the contract's
  files resolve their siblings against their own
  directory, so it rides beside the file it serves.
