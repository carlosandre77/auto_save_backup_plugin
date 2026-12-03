Auto Save Backup - Plugin for QGIS 3
====================================

Plugin for automated and rotating backups of project files (.qgz/.qgs)
and selected vector layers (ESRI Shapefile).

Main features:
- Individual or batch selection of vector layers in the project;
- Configurable execution interval in minutes and immediate manual backup option;
- Retention control (maximum number of copies kept per file);
- Automatic creation of the _backup/projetos and _backup/shapes/<layer> folder structure;
- Optional custom root directory selection for backups.

Installation:
1. Copy the 'auto_save_backup' folder into the python/plugins directory of your
   active QGIS profile (Settings > User Profiles > Open Active Profile Folder).
2. Restart QGIS and enable 'Auto Save Backup' under Plugins > Manage and Install Plugins.

Author: Carlos André Carvalho da Silva
Repository: https://github.com/carlosandre77/auto_save_backup