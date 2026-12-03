# Auto Save Backup — Plugin for QGIS 3

Plugin for **QGIS 3.16+** that performs automated and rotating backups of project files (`.qgz` / `.qgs`) and selected vector layers (exported as ESRI Shapefile `.shp`), saving each version with a timestamp (`YYYYMMDD_HHMMSS`).

---

## Features

- **Multiple layer selection:** Choose which open vector layers in the project should be included in the backup routine.
- **Project file backup:** Option to include copies of the `.qgz` or `.qgs` project without interfering with the active file in QGIS.
- **Configurable interval:** Set the automatic frequency in minutes (from 1 min to 24h) or trigger a manual backup at any time via the **Run Now** button.
- **Automatic rotation (copy limit):** Sets the maximum number of backups kept per layer and per project, automatically removing the oldest versions (including all auxiliary Shapefile files: `.shp`, `.shx`, `.dbf`, `.prj`, `.cpg`).
- **Customizable directory:** Saves to the current project folder by default, while allowing you to choose any destination directory.
- **Safe saving while editing:** If a selected layer is currently in edit mode, the plugin commits pending changes before exporting the backup.

---

## Generated Folder Structure

Inside the chosen directory (or the project folder), the plugin automatically creates and organizes the following hierarchy:

```text
destination_folder/
└── _backup/
    ├── projetos/
    │   └── my_project_20261201_132500.qgz
    └── shapes/
        ├── municipal_boundary/
        │   ├── municipal_boundary_20261201_132500.shp
        │   ├── municipal_boundary_20261201_132500.shx
        │   ├── municipal_boundary_20261201_132500.dbf
        │   ├── municipal_boundary_20261201_132500.prj
        │   └── municipal_boundary_20261201_132500.cpg
        └── hydrography/
            └── hydrography_20261201_132500.shp