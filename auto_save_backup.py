# -*- coding: utf-8 -*-
import os
import re
import glob
import shutil
from datetime import datetime
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QAction, QMessageBox
from qgis.PyQt.QtGui import QIcon
from qgis.core import (
    QgsProject, Qgis, QgsVectorFileWriter, QgsCoordinateTransformContext
)
from .auto_save_backup_dialog import AutoSaveBackupDialog


class AutoSaveBackup:
    def __init__(self, iface):
        self.iface = iface
        self.dlg = None
        self.action = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.run_backup)

    def initGui(self):
        icon_path = os.path.join(os.path.dirname(__file__), "icon.png")
        icon = QIcon(icon_path)
        self.action = QAction(icon, "Auto Save Backup", self.iface.mainWindow())
        self.action.triggered.connect(self.show_dialog)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu("&Auto Save Backup", self.action)

    def unload(self):
        self.timer.stop()
        self.iface.removePluginMenu("&Auto Save Backup", self.action)
        self.iface.removeToolBarIcon(self.action)

    def show_dialog(self):
        if self.dlg is None:
            self.dlg = AutoSaveBackupDialog(self.iface.mainWindow())
            self.dlg.btn_start.clicked.connect(self.start_backup)
            self.dlg.btn_stop.clicked.connect(self.stop_backup)
            self.dlg.btn_backup_now.clicked.connect(self.run_backup)

        self.dlg.populate_layers()
        self.dlg.show()
        self.dlg.raise_()

    def get_base_directory(self):
        """Retorna o diretório customizado ou a pasta do projeto salvo."""
        custom_dir = self.dlg.get_custom_backup_dir()
        if custom_dir:
            return custom_dir

        project_path = QgsProject.instance().fileName()
        if project_path:
            return os.path.dirname(project_path)

        return None

    def start_backup(self):
        project_path = QgsProject.instance().fileName()
        custom_dir = self.dlg.get_custom_backup_dir()

        if not project_path and not custom_dir:
            QMessageBox.warning(
                self.dlg,
                "Diretório indefinido",
                "Salve o arquivo de projeto (.qgz/.qgs) ou escolha um diretório de backup personalizado antes de iniciar."
            )
            return

        if self.dlg.chk_save_project.isChecked() and not project_path:
            QMessageBox.warning(
                self.dlg,
                "Projeto não salvo",
                "Para incluir o arquivo de projeto no backup, salve o projeto no QGIS primeiro."
            )
            return

        selected_ids = self.dlg.get_selected_layer_ids()
        if not selected_ids and not self.dlg.chk_save_project.isChecked():
            QMessageBox.warning(
                self.dlg,
                "Nada selecionado",
                "Selecione pelo menos uma camada ou marque a opção de salvar o projeto."
            )
            return

        interval_ms = self.dlg.spin_interval.value() * 60 * 1000
        self.timer.start(interval_ms)

        self.dlg.btn_start.setEnabled(False)
        self.dlg.btn_stop.setEnabled(True)
        self.dlg.lbl_status.setText(
            f"Status: Ativo (a cada {self.dlg.spin_interval.value()} min)"
        )
        self.dlg.lbl_status.setStyleSheet("font-weight: bold; color: #1b5e20;")

        self.run_backup()

    def stop_backup(self):
        self.timer.stop()
        if self.dlg:
            self.dlg.btn_start.setEnabled(True)
            self.dlg.btn_stop.setEnabled(False)
            self.dlg.lbl_status.setText("Status: Parado")
            self.dlg.lbl_status.setStyleSheet("font-weight: bold; color: #b71c1c;")

    def sanitize_name(self, name):
        return re.sub(r'[\\/*?:"<>|]', "_", name)

    def cleanup_old_backups(self, target_dir, prefix, extension, max_keep):
        pattern = os.path.join(target_dir, f"{prefix}_*{extension}")
        files = glob.glob(pattern)
        files.sort(key=os.path.getmtime)

        while len(files) > max_keep:
            oldest_file = files.pop(0)
            base_to_remove = os.path.splitext(oldest_file)[0]
            if extension.lower() == ".shp":
                for aux_file in glob.glob(f"{base_to_remove}.*"):
                    try:
                        os.remove(aux_file)
                    except OSError:
                        pass
            else:
                try:
                    os.remove(oldest_file)
                except OSError:
                    pass

    def run_backup(self):
        project = QgsProject.instance()
        project_path = project.fileName()
        base_dir = self.get_base_directory()

        if not base_dir:
            self.stop_backup()
            self.iface.messageBar().pushMessage(
                "Auto Save Backup",
                "Backup interrompido: projeto não salvo e nenhum diretório personalizado definido.",
                level=Qgis.Warning,
                duration=5
            )
            return

        backup_dir = os.path.join(base_dir, "_backup")
        projects_backup_dir = os.path.join(backup_dir, "projetos")
        shapes_backup_dir = os.path.join(backup_dir, "shapes")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        max_backups = self.dlg.spin_max_backups.value()

        # 1. Salvar Projeto em _backup/projetos sem alterar o fileName ativo do QGIS
        if self.dlg.chk_save_project.isChecked() and project_path:
            os.makedirs(projects_backup_dir, exist_ok=True)
            
            # Salva o projeto no destino original (mantendo o estado sincronizado no QGIS)
            if project.write():
                proj_basename = os.path.splitext(os.path.basename(project_path))[0]
                proj_ext = os.path.splitext(project_path)[1]
                backup_proj_name = f"{proj_basename}_{timestamp}{proj_ext}"
                backup_proj_path = os.path.join(projects_backup_dir, backup_proj_name)

                # Copia o arquivo já salvo para a pasta de backup
                shutil.copy2(project_path, backup_proj_path)

                self.cleanup_old_backups(projects_backup_dir, proj_basename, proj_ext, max_backups)

        # 2. Salvar cada camada em sua própria pasta dentro de _backup/shapes/<nome_da_camada>
        selected_ids = self.dlg.get_selected_layer_ids()
        saved_count = 0

        if selected_ids:
            options = QgsVectorFileWriter.SaveVectorOptions()
            options.driverName = "ESRI Shapefile"
            options.fileEncoding = "UTF-8"

            for layer_id in selected_ids:
                layer = project.mapLayer(layer_id)
                if not layer:
                    continue

                if layer.isEditable():
                    layer.commitChanges(stopEditing=False)

                safe_layer_name = self.sanitize_name(layer.name())
                layer_folder = os.path.join(shapes_backup_dir, safe_layer_name)
                os.makedirs(layer_folder, exist_ok=True)

                shp_filename = f"{safe_layer_name}_{timestamp}.shp"
                shp_filepath = os.path.join(layer_folder, shp_filename)

                error = QgsVectorFileWriter.writeAsVectorFormatV3(
                    layer,
                    shp_filepath,
                    QgsCoordinateTransformContext(),
                    options
                )

                if error[0] == QgsVectorFileWriter.NoError:
                    saved_count += 1
                    self.cleanup_old_backups(layer_folder, safe_layer_name, ".shp", max_backups)

        self.iface.messageBar().pushMessage(
            "Auto Save Backup",
            f"Backup concluído às {datetime.now().strftime('%H:%M:%S')} ({saved_count} camada(s) salva(s) em {backup_dir}).",
            level=Qgis.Success,
            duration=4
        )