# -*- coding: utf-8 -*-
import os
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QSpinBox, QCheckBox, QPushButton, QGroupBox,
    QLineEdit, QFileDialog
)
from qgis.core import QgsProject, QgsMapLayerType


class AutoSaveBackupDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Auto Save Backup - Configurações")
        self.resize(450, 520)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        # --- 1. Seleção de Camadas ---
        group_layers = QGroupBox("1. Selecione as camadas para backup")
        layers_layout = QVBoxLayout()

        self.list_layers = QListWidget()
        layers_layout.addWidget(self.list_layers)

        btn_select_layout = QHBoxLayout()
        self.btn_select_all = QPushButton("Selecionar Todas")
        self.btn_deselect_all = QPushButton("Desmarcar Todas")
        self.btn_refresh = QPushButton("Atualizar Lista")
        btn_select_layout.addWidget(self.btn_select_all)
        btn_select_layout.addWidget(self.btn_deselect_all)
        btn_select_layout.addWidget(self.btn_refresh)
        layers_layout.addLayout(btn_select_layout)

        group_layers.setLayout(layers_layout)
        layout.addWidget(group_layers)

        # --- 2. Diretório de Destino ---
        group_dir = QGroupBox("2. Diretório de Backup")
        dir_layout = QVBoxLayout()

        dir_input_layout = QHBoxLayout()
        self.txt_backup_dir = QLineEdit()
        self.txt_backup_dir.setPlaceholderText("Padrão: pasta do projeto atual")
        self.txt_backup_dir.setReadOnly(True)

        self.btn_browse_dir = QPushButton("Procurar...")

        dir_input_layout.addWidget(self.txt_backup_dir)
        dir_input_layout.addWidget(self.btn_browse_dir)
        dir_layout.addLayout(dir_input_layout)

        lbl_info_dir = QLabel("Uma subpasta '_backup' será criada dentro do diretório definido.")
        lbl_info_dir.setStyleSheet("color: #555; font-size: 11px;")
        dir_layout.addWidget(lbl_info_dir)

        group_dir.setLayout(dir_layout)
        layout.addWidget(group_dir)

        # --- 3. Parâmetros de Tempo e Quantidade ---
        group_config = QGroupBox("3. Parâmetros de Backup")
        config_layout = QVBoxLayout()

        self.chk_save_project = QCheckBox("Incluir arquivo de projeto (.qgz/.qgs) no backup")
        self.chk_save_project.setChecked(True)
        config_layout.addWidget(self.chk_save_project)

        interval_layout = QHBoxLayout()
        interval_layout.addWidget(QLabel("Intervalo entre backups (minutos):"))
        self.spin_interval = QSpinBox()
        self.spin_interval.setRange(1, 1440)
        self.spin_interval.setValue(10)
        interval_layout.addWidget(self.spin_interval)
        config_layout.addLayout(interval_layout)

        qty_layout = QHBoxLayout()
        qty_layout.addWidget(QLabel("Quantidade máxima de backups mantidos:"))
        self.spin_max_backups = QSpinBox()
        self.spin_max_backups.setRange(1, 100)
        self.spin_max_backups.setValue(5)
        qty_layout.addWidget(self.spin_max_backups)
        config_layout.addLayout(qty_layout)

        group_config.setLayout(config_layout)
        layout.addWidget(group_config)

        # --- Status e Ações ---
        self.lbl_status = QLabel("Status: Parado")
        self.lbl_status.setStyleSheet("font-weight: bold; color: #b71c1c;")
        layout.addWidget(self.lbl_status)

        action_layout = QHBoxLayout()
        self.btn_start = QPushButton("Iniciar Backup Automático")
        self.btn_stop = QPushButton("Parar")
        self.btn_backup_now = QPushButton("Executar Agora")
        self.btn_stop.setEnabled(False)

        action_layout.addWidget(self.btn_start)
        action_layout.addWidget(self.btn_stop)
        action_layout.addWidget(self.btn_backup_now)
        layout.addLayout(action_layout)

        self.setLayout(layout)

        # Conexões
        self.btn_select_all.clicked.connect(lambda: self.toggle_all(True))
        self.btn_deselect_all.clicked.connect(lambda: self.toggle_all(False))
        self.btn_refresh.clicked.connect(self.populate_layers)
        self.btn_browse_dir.clicked.connect(self.select_directory)

    def select_directory(self):
        start_dir = self.txt_backup_dir.text()
        if not start_dir:
            project_path = QgsProject.instance().fileName()
            start_dir = os.path.dirname(project_path) if project_path else os.path.expanduser("~")

        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecione a pasta raiz para os backups",
            start_dir
        )
        if folder:
            self.txt_backup_dir.setText(folder)

    def get_custom_backup_dir(self):
        return self.txt_backup_dir.text().strip()

    def populate_layers(self, checked_ids=None):
        if checked_ids is None:
            checked_ids = self.get_selected_layer_ids()

        self.list_layers.clear()
        layers = QgsProject.instance().mapLayers().values()

        for layer in layers:
            if layer.type() == QgsMapLayerType.VectorLayer:
                item = QListWidgetItem(layer.name())
                item.setData(Qt.UserRole, layer.id())
                item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
                if layer.id() in checked_ids:
                    item.setCheckState(Qt.Checked)
                else:
                    item.setCheckState(Qt.Unchecked)
                self.list_layers.addItem(item)

    def toggle_all(self, check=True):
        state = Qt.Checked if check else Qt.Unchecked
        for i in range(self.list_layers.count()):
            self.list_layers.item(i).setCheckState(state)

    def get_selected_layer_ids(self):
        selected = []
        for i in range(self.list_layers.count()):
            item = self.list_layers.item(i)
            if item.checkState() == Qt.Checked:
                selected.append(item.data(Qt.UserRole))
        return selected