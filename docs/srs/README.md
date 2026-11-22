# SRS Version 2.0 (FYP2)

The FYP2 Software Requirements Specification is generated from the PSM 1 SRS (Version 1.0, in
`FYP1_final/5 chapters+SDD+SRS+STD.docx`) and the FYP2 SRS template. Text, tables and pictures that did not change are
read word for word from the PSM 1 document; the changes follow `CHANGES.md`.

| File | What it does |
|---|---|
| `build_srs.py` | Writes the whole document (sections 1 to 3, appendices). |
| `srs_usecases.py` | The 28 use case descriptions and the module list of Section 3.2. |
| `srs_doc.py` | Formatting helpers (PSM 1 look: Arial, blue rule under section titles, grid tables). |
| `fyp1.py` | Reads paragraphs, tables and pictures from the PSM 1 document. |
| `finish.ps1` | Opens the result in Word, updates the table of contents, saves, and exports a PDF. |
| `diagrams/specs.py` | Sequence and activity diagrams of the redrawn and new use cases. |
| `diagrams/structural.py` | Use case diagram, context diagram, domain model, state machine diagrams. |
| `diagrams/drawio/*.drawio` | Editable draw.io files; `diagrams/png/*.png` are the exported pictures. |

## Build

```
cd docs/srs/diagrams
python structural.py           # needs draw.io Desktop (C:\Users\GPC\Tools\drawio)
python build_diagrams.py
cd ..
python build_srs.py "<FYP2 folder>\SRS_v2.0.docx"
powershell -File finish.ps1 -docx "<FYP2 folder>\SRS_v2.0.docx" -pdf "<FYP2 folder>\SRS_v2.0.pdf"
```

A diagram edited by hand in draw.io must be exported again to `diagrams/png` (File → Export as → PNG, zoom 200 %);
running `structural.py` or `build_diagrams.py` again overwrites the hand-made changes.
