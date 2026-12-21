from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal, Qt, QDir, QSortFilterProxyModel, QSettings
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel,
    QListWidget, QMainWindow, QMessageBox, QProgressBar, QPushButton,
    QStackedWidget, QVBoxLayout, QWidget, QFileSystemModel, QTreeView,
    QTabWidget, QLineEdit
)

from ..backup import run_backup
from ..paths import validate_sources, validate_destination
from ..scanner import available_sources, scan_sources
from ..usb_detector import detect_external_volumes


class ScanWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, sources, excluded_paths):
        super().__init__()
        self.sources = sources
        self.excluded_paths = excluded_paths

    def run(self):
        try:
            self.finished.emit(scan_sources(self.sources, self.excluded_paths))
        except Exception as exc:
            self.failed.emit(str(exc))


class BackupWorker(QObject):
    progress = Signal(int, int, str, str)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, sources, destination, total, excluded_paths):
        super().__init__()
        self.sources, self.destination, self.total = sources, destination, total
        self.excluded_paths = excluded_paths

    def run(self):
        try:
            def report(current, total, path, status):
                self.progress.emit(current, total, path.name, status)
            result = run_backup(
                self.sources, self.destination,
                progress_callback=report, total_files=self.total,
                excluded_paths=self.excluded_paths
            )
            self.finished.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))


class HeistWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("USB Backup Heist — NoderCode")
        self.resize(1120, 720)
        self.settings = QSettings("NoderCode", "USBBackupHeist")
        self.sources = [Path(item) for item in self.settings.value("sources", [], type=list)]
        self.scan_result = None
        saved_destination = self.settings.value("destination", "", type=str)
        self.destination = Path(saved_destination) if saved_destination else None
        self.excluded_paths = {
            Path(item) for item in self.settings.value("excluded_paths", [], type=list)
        }
        self._threads = []
        self._backup_running = False
        self._build()
        self._refresh_drives()
        self._restore_window_state()

    def _build(self):
        root = QWidget()
        outer = QHBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(225)
        side = QVBoxLayout(sidebar)
        logo = QLabel()
        logo.setAlignment(Qt.AlignCenter)
        logo_path = Path(__file__).parent / "assets" / "nodercode_logo.webp.b64"
        if logo_path.exists():
            import base64
            pix = QPixmap()
            pix.loadFromData(base64.b64decode(logo_path.read_text().strip()))
            logo.setPixmap(pix.scaled(104, 104, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        side.addWidget(logo)
        brand = QLabel("USB BACKUP HEIST")
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignCenter)
        side.addWidget(brand)
        side.addWidget(QLabel("Powered by NoderCode"), alignment=Qt.AlignCenter)
        side.addSpacing(28)
        self.nav = QComboBox()
        self.nav.addItems(["Inicio", "Origen", "Explorador", "Destino", "Respaldo", "Informes", "Configuración"])
        side.addWidget(self.nav)
        side.addStretch()
        footer = QLabel("AUTHORIZED ACCESS ONLY")
        footer.setObjectName("muted")
        footer.setAlignment(Qt.AlignCenter)
        side.addWidget(footer)

        self.pages = QStackedWidget()
        self.pages.addWidget(self._home_page())
        self.pages.addWidget(self._source_page())
        self.pages.addWidget(self._explorer_page())
        self.pages.addWidget(self._destination_page())
        self.pages.addWidget(self._backup_page())
        self.pages.addWidget(self._reports_page())
        self.pages.addWidget(self._settings_page())
        self.nav.currentIndexChanged.connect(self.pages.setCurrentIndex)

        outer.addWidget(sidebar)
        outer.addWidget(self.pages, 1)
        self.setCentralWidget(root)
        self.setStyleSheet("""
            QWidget { background:#101411; color:#edf4ef; font:14px 'Segoe UI'; }
            #sidebar { background:#090d0b; border-right:1px solid #26372d; }
            #brand { color:#a4ff65; font-size:19px; font-weight:800; letter-spacing:1px; }
            #muted { color:#8a9a90; font-size:10px; }
            QLabel#headline { font-size:30px; font-weight:700; color:#f2fff5; }
            QLabel#accent { color:#a4ff65; font-size:17px; font-weight:600; }
            QFrame#panel { background:#19221c; border:1px solid #2d4033; border-radius:14px; }
            QPushButton { background:#a4ff65; color:#101810; border:0; border-radius:8px; padding:12px 18px; font-weight:700; }
            QPushButton:hover { background:#c0ff91; }
            QPushButton:disabled { background:#3a493e; color:#89958b; }
            QListWidget, QComboBox, QProgressBar { background:#151d18; border:1px solid #34483a; border-radius:7px; padding:8px; }
            QProgressBar { text-align:center; }
            QProgressBar::chunk { background:#8ee653; border-radius:6px; }
        """)

    def _page(self, title, subtitle):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(36, 32, 36, 32)
        layout.setSpacing(16)
        heading = QLabel(title)
        heading.setObjectName("headline")
        layout.addWidget(heading)
        note = QLabel(subtitle)
        note.setWordWrap(True)
        note.setStyleSheet("color:#a6b6aa")
        layout.addWidget(note)
        return page, layout

    def _home_page(self):
        page, layout = self._page("El gran respaldo comienza aquí", "Un respaldo local, visible y verificado. El ladrón solo se lleva los archivos que tú autorizas.")
        card = QFrame()
        card.setObjectName("panel")
        box = QVBoxLayout(card)
        title = QLabel("THE BACKUP HEIST")
        title.setObjectName("accent")
        box.addWidget(title)
        box.addWidget(QLabel("Selecciona tus carpetas, revisa el destino y confirma antes de copiar."))
        self.home_status = QLabel("Estado: esperando selección de origen.")
        box.addWidget(self.home_status)
        layout.addWidget(card)
        self.drive_status = QLabel("Unidades externas: buscando...")
        layout.addWidget(self.drive_status)
        start = QPushButton("Comenzar configuración del respaldo")
        start.clicked.connect(lambda: self.nav.setCurrentIndex(1))
        layout.addWidget(start)
        layout.addStretch()
        return page

    def _source_page(self):
        page, layout = self._page("01 · Origen", "Elige explícitamente las carpetas personales que deseas respaldar.")
        self.source_list = QListWidget()
        initial_sources = self.sources or available_sources()
        for folder in initial_sources:
            self.source_list.addItem(str(folder))
        self.sources = [Path(self.source_list.item(i).text()) for i in range(self.source_list.count())]
        layout.addWidget(self.source_list, 1)
        row = QHBoxLayout()
        add = QPushButton("Agregar carpeta")
        add.clicked.connect(self._add_source)
        remove = QPushButton("Quitar seleccionada")
        remove.clicked.connect(self._remove_source)
        scan = QPushButton("Analizar selección")
        scan.clicked.connect(self._scan)
        row.addWidget(add); row.addWidget(remove); row.addWidget(scan)
        layout.addLayout(row)
        self.scan_label = QLabel("Aún no se ha analizado ninguna carpeta.")
        layout.addWidget(self.scan_label)
        return page

    def _explorer_page(self):
        page, layout = self._page(
            "Explorador de archivos",
            "Inspecciona el contenido de cada carpeta de origen antes de crear el respaldo."
        )
        self.explorer_filter = QLineEdit()
        self.explorer_filter.setPlaceholderText("Buscar por nombre de archivo o carpeta…")
        self.explorer_filter.textChanged.connect(self._filter_explorer)
        layout.addWidget(self.explorer_filter)
        notice = QLabel(
            "Selecciona archivos o carpetas y usa «Excluir elemento seleccionado» para "
            "retirarlos del análisis y del respaldo. La búsqueda solo filtra la vista."
        )
        notice.setWordWrap(True)
        notice.setStyleSheet(
            "color:#d8e9ce; background:#202c23; border:1px solid #40563f; "
            "border-radius:8px; padding:10px;"
        )
        layout.addWidget(notice)
        self.explorer_tabs = QTabWidget()
        layout.addWidget(self.explorer_tabs, 1)
        controls = QHBoxLayout()
        exclude = QPushButton("Excluir elemento seleccionado")
        exclude.clicked.connect(self._exclude_explorer_selection)
        include = QPushButton("Quitar exclusión")
        include.clicked.connect(self._include_selected_exclusion)
        controls.addWidget(exclude)
        controls.addWidget(include)
        layout.addLayout(controls)
        self.exclusion_list = QListWidget()
        self.exclusion_list.setMaximumHeight(110)
        layout.addWidget(QLabel("Exclusiones activas"))
        layout.addWidget(self.exclusion_list)
        self._refresh_explorer()
        return page

    def _filter_explorer(self, text):
        for proxy in getattr(self, "_explorer_proxies", []):
            proxy.setFilterFixedString(text)

    def _refresh_exclusion_list(self):
        if not hasattr(self, "exclusion_list"):
            return
        self.exclusion_list.clear()
        for path in sorted(self.excluded_paths, key=lambda item: str(item).casefold()):
            self.exclusion_list.addItem(str(path))

    def _exclude_explorer_selection(self):
        view = self.explorer_tabs.currentWidget()
        if not isinstance(view, QTreeView) or not view.currentIndex().isValid():
            QMessageBox.information(self, "Explorador", "Selecciona primero un archivo o carpeta.")
            return
        proxy = view.model()
        source_index = proxy.mapToSource(view.currentIndex())
        path = Path(view.model().sourceModel().filePath(source_index)).resolve()
        if not any(path == root or root in path.parents for root in self.sources):
            QMessageBox.warning(self, "Exclusión no válida", "Solo puedes excluir elementos dentro de las carpetas de origen.")
            return
        self.excluded_paths.add(path)
        self._refresh_exclusion_list()
        self._save_settings()
        self._invalidate_analysis("Las exclusiones cambiaron. Vuelve a analizar el plan.")

    def _include_selected_exclusion(self):
        item = self.exclusion_list.currentItem()
        if item is None:
            return
        self.excluded_paths.discard(Path(item.text()))
        self._refresh_exclusion_list()
        self._save_settings()
        self._invalidate_analysis("Las exclusiones cambiaron. Vuelve a analizar el plan.")

    def _invalidate_analysis(self, message):
        self.scan_result = None
        if hasattr(self, "scan_label"):
            self.scan_label.setText(message)
        if hasattr(self, "home_status"):
            self.home_status.setText("Estado: análisis pendiente.")
    def _refresh_explorer(self):
        if not hasattr(self, "explorer_tabs"):
            return
        self.explorer_tabs.clear()
        self._explorer_proxies = []
        sources = list(self.sources)
        if not sources:
            empty = QLabel("Agrega una carpeta en Origen para explorar su contenido.")
            empty.setAlignment(Qt.AlignCenter)
            self.explorer_tabs.addTab(empty, "Sin carpetas")
            return

        for source in sources:
            if not source.is_dir():
                continue
            view = QTreeView()
            model = QFileSystemModel(view)
            model.setFilter(QDir.AllEntries | QDir.NoDotAndDotDot)
            model.setRootPath(str(source))
            proxy = QSortFilterProxyModel(view)
            proxy.setSourceModel(model)
            proxy.setFilterCaseSensitivity(Qt.CaseInsensitive)
            proxy.setFilterKeyColumn(0)
            proxy.setRecursiveFilteringEnabled(True)
            view.setModel(proxy)
            source_index = model.index(str(source))
            view.setRootIndex(proxy.mapFromSource(source_index))
            view.setSortingEnabled(True)
            view.setAlternatingRowColors(True)
            view.setColumnWidth(0, 340)
            view.setColumnWidth(1, 105)
            view.setColumnWidth(2, 130)
            view.setColumnWidth(3, 155)
            self._explorer_proxies.append(proxy)
            self.explorer_tabs.addTab(view, source.name or str(source))

        if self.explorer_tabs.count() == 0:
            empty = QLabel("No hay carpetas de origen accesibles para explorar.")
            empty.setAlignment(Qt.AlignCenter)
            self.explorer_tabs.addTab(empty, "Sin acceso")

    def _destination_page(self):
        page, layout = self._page("02 · Destino", "Selecciona manualmente la carpeta de destino. Comprueba que corresponde a tu USB.")
        self.drive_combo = QComboBox()
        self.drive_combo.currentIndexChanged.connect(self._destination_combo_changed)
        layout.addWidget(self.drive_combo)
        choose = QPushButton("Elegir otra carpeta…")
        choose.clicked.connect(self._choose_destination)
        layout.addWidget(choose)
        self.destination_label = QLabel("Destino no seleccionado.")
        layout.addWidget(self.destination_label)
        layout.addStretch()
        return page

    def _backup_page(self):
        page, layout = self._page("03 · Respaldo", "Revisa el plan. La copia no comienza hasta que confirmes expresamente.")
        self.plan_label = QLabel("Origen: —\nDestino: —\nArchivos: —")
        self.plan_label.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(self.plan_label)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        layout.addWidget(self.progress)
        self.activity = QLabel("Esperando confirmación.")
        layout.addWidget(self.activity)
        self.start_button = QPushButton("Confirmar y comenzar respaldo")
        self.start_button.clicked.connect(self._start_backup)
        layout.addWidget(self.start_button)
        layout.addStretch()
        return page

    def _reports_page(self):
        page, layout = self._page("04 · Informes", "Los informes se guardan localmente en el destino del respaldo.")
        self.report_label = QLabel("Todavía no hay informes en esta sesión.")
        self.report_label.setWordWrap(True)
        layout.addWidget(self.report_label)
        layout.addStretch()
        return page

    def _settings_page(self):
        page, layout = self._page(
            "Configuración",
            "Tus preferencias se guardan localmente en el perfil del sistema. No se envían a ningún servidor."
        )
        layout.addWidget(QLabel("Política activa: no sobrescribir · SHA-256 · enlaces simbólicos omitidos"))
        self.settings_status = QLabel("Preferencias locales listas.")
        layout.addWidget(self.settings_status)
        save = QPushButton("Guardar preferencias ahora")
        save.clicked.connect(self._save_settings)
        reset = QPushButton("Restablecer preferencias")
        reset.clicked.connect(self._reset_settings)
        layout.addWidget(save)
        layout.addWidget(reset)
        layout.addWidget(QLabel(
            "Se guardan las carpetas de origen, el destino, las exclusiones y el tamaño/posición de la ventana."
        ))
        layout.addStretch()
        return page

    def _save_settings(self):
        if hasattr(self, "source_list"):
            sources = [self.source_list.item(i).text() for i in range(self.source_list.count())]
        else:
            sources = [str(item) for item in self.sources]
        self.settings.setValue("sources", sources)
        self.settings.setValue("destination", str(self.destination) if self.destination else "")
        self.settings.setValue("excluded_paths", [str(item) for item in sorted(self.excluded_paths, key=str)])
        self.settings.sync()
        if hasattr(self, "settings_status"):
            self.settings_status.setText("Preferencias guardadas localmente.")

    def _reset_settings(self):
        answer = QMessageBox.question(
            self, "Restablecer preferencias",
            "Se borrarán las preferencias guardadas. No se eliminarán archivos ni respaldos. ¿Continuar?"
        )
        if answer != QMessageBox.Yes:
            return
        self.settings.clear()
        self.settings.sync()
        self.sources = available_sources()
        self.destination = None
        self.drive_combo.setCurrentIndex(-1)
        self.excluded_paths.clear()
        self.source_list.clear()
        for folder in self.sources:
            self.source_list.addItem(str(folder))
        self.destination_label.setText("Destino no seleccionado.")
        self._refresh_exclusion_list()
        self._refresh_explorer()
        self._invalidate_analysis("Preferencias restablecidas. Analiza nuevamente las carpetas.")
        self.settings_status.setText("Preferencias restablecidas.")

    def _restore_window_state(self):
        roots = []
        for index in range(self.source_list.count()):
            try:
                roots.append(Path(self.source_list.item(index).text()).resolve())
            except OSError:
                continue
        valid_exclusions = set()
        for item in self.excluded_paths:
            try:
                resolved = item.resolve()
                if any(resolved == root or root in resolved.parents for root in roots):
                    valid_exclusions.add(resolved)
            except OSError:
                continue
        self.excluded_paths = valid_exclusions
        geometry = self.settings.value("window_geometry")
        if geometry:
            self.restoreGeometry(geometry)
        state = self.settings.value("window_state")
        if state:
            self.restoreState(state)
        if self.destination and hasattr(self, "destination_label"):
            self.destination_label.setText(str(self.destination))
            if self.drive_combo.findText(str(self.destination)) < 0:
                self.drive_combo.addItem(str(self.destination), str(self.destination))
            self.drive_combo.setCurrentText(str(self.destination))
        self._refresh_exclusion_list()

    def closeEvent(self, event):
        if self._backup_running:
            QMessageBox.warning(
                self, "Respaldo en curso",
                "No cierres la aplicación mientras se está copiando. "
                "Espera a que termine o se interrumpa el proceso."
            )
            event.ignore()
            return
        self._save_settings()
        self.settings.setValue("window_geometry", self.saveGeometry())
        self.settings.setValue("window_state", self.saveState())
        self.settings.sync()
        super().closeEvent(event)

    def _navigate(self, index):
        if hasattr(self, "pages"):
            self.pages.setCurrentIndex(index)

    def _selection_changed(self):
        self.sources = [Path(self.source_list.item(i).text()) for i in range(self.source_list.count())]
        self.scan_result = None
        self.scan_label.setText("La selección cambió. Vuelve a analizar las carpetas.")
        self.home_status.setText("Estado: selección pendiente de análisis.")
        self.excluded_paths = {
            item for item in self.excluded_paths
            if any(item == root or root in item.parents for root in self.sources)
        }
        self._refresh_exclusion_list()
        self._refresh_explorer()
        self._save_settings()

    def _remove_source(self):
        row = self.source_list.currentRow()
        if row >= 0:
            self.source_list.takeItem(row)
            self._selection_changed()

    def _add_source(self):
        path = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de origen", str(Path.home()))
        if path:
            existing = {self.source_list.item(i).text() for i in range(self.source_list.count())}
            if path not in existing:
                self.source_list.addItem(path)
                self._selection_changed()

    def _scan(self):
        self.sources = [Path(self.source_list.item(i).text()) for i in range(self.source_list.count())]
        try:
            self.sources = validate_sources(self.sources)
        except ValueError as exc:
            QMessageBox.warning(self, "Origen no válido", str(exc))
            return
        self.scan_label.setText("Analizando carpetas…")
        thread = QThread()
        worker = ScanWorker(self.sources, list(self.excluded_paths))
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.finished.connect(self._scan_finished)
        worker.failed.connect(self._scan_failed)
        worker.finished.connect(thread.quit)
        worker.failed.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        worker.failed.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        self._threads.append((thread, worker))
        thread.start()

    def _scan_failed(self, message):
        self.scan_result = None
        self.scan_label.setText("No se pudo completar el análisis. Corrige el acceso a las carpetas e inténtalo de nuevo.")
        self.home_status.setText("Estado: error durante el análisis.")
        QMessageBox.critical(self, "Error de análisis", message)

    def _scan_finished(self, result):
        self.scan_result = result
        self.scan_label.setText(f"{result.file_count} archivos incluidos · {result.total_bytes / (1024**2):.2f} MiB · {len(result.errors)} advertencias")
        self.plan_label.setText(
            "Origen: " + ", ".join(str(p) for p in self.sources)
            + f"\\nDestino: {self.destination or '—'}"
            + f"\\nArchivos incluidos: {result.file_count}"
            + f"\\nExclusiones: {len(self.excluded_paths)}"
        )
        self.home_status.setText(f"Origen analizado: {result.file_count} archivos encontrados.")
        if result.errors:
            QMessageBox.warning(self, "Análisis con advertencias", "\\n".join(result.errors[:8]))

    def _refresh_drives(self):
        self.drive_combo.blockSignals(True)
        self.drive_combo.clear()
        drives = detect_external_volumes()
        for drive in drives:
            self.drive_combo.addItem(str(drive), str(drive))
        self.drive_combo.setCurrentIndex(-1)
        self.drive_combo.blockSignals(False)
        self.drive_status.setText(f"Unidades o volúmenes candidatos: {len(drives)}. Verifica siempre el dispositivo.")

    def _destination_combo_changed(self, index):
        value = self.drive_combo.itemData(index)
        if not value:
            return
        self.destination = Path(value)
        if hasattr(self, "destination_label"):
            self.destination_label.setText(str(self.destination))
        self._save_settings()

    def _choose_destination(self):
        path = QFileDialog.getExistingDirectory(self, "Seleccionar destino", str(Path.home()))
        if path:
            self.destination = Path(path)
            self.destination_label.setText(str(self.destination))
            self._save_settings()
            if self.drive_combo.findText(path) < 0:
                self.drive_combo.addItem(path, path)
            self.drive_combo.setCurrentText(path)

    def _start_backup(self):
        self.sources = [Path(self.source_list.item(i).text()) for i in range(self.source_list.count())]
        selected = self.drive_combo.currentData()
        if selected:
            self.destination = Path(selected)
        if not self.scan_result:
            QMessageBox.warning(self, "Falta analizar", "Analiza las carpetas de origen antes de iniciar.")
            return
        if not self.destination:
            QMessageBox.warning(self, "Falta destino", "Selecciona una carpeta de destino.")
            return
        try:
            self.sources = validate_sources(self.sources)
            self.destination = validate_destination(self.destination, self.sources)
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, "Plan no válido", str(exc))
            return
        summary = f"ORIGEN:\n" + "\n".join(str(p) for p in self.sources) + f"\n\nDESTINO:\n{self.destination}\n\nARCHIVOS: {self.scan_result.file_count}"
        confirm = QMessageBox.question(self, "Confirmar respaldo", summary + "\n\n¿Confirmas que este es el destino correcto?")
        if confirm != QMessageBox.Yes:
            return
        self._backup_running = True
        self.start_button.setEnabled(False)
        self.progress.setValue(0)
        self.activity.setText("Respaldo en curso…")
        thread = QThread()
        worker = BackupWorker(
            self.sources, self.destination, self.scan_result.file_count,
            list(self.excluded_paths)
        )
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.progress.connect(self._backup_progress)
        worker.finished.connect(self._backup_finished)
        worker.failed.connect(self._backup_failed)
        worker.finished.connect(thread.quit)
        worker.failed.connect(thread.quit)
        worker.finished.connect(worker.deleteLater)
        worker.failed.connect(worker.deleteLater)
        thread.finished.connect(thread.deleteLater)
        self._threads.append((thread, worker))
        thread.start()

    def _backup_progress(self, current, total, filename, status):
        percent = int(current / total * 100) if total else 100
        self.progress.setValue(percent)
        self.activity.setText(f"{status.upper()} · {filename} · {current}/{total}")

    def _backup_finished(self, result):
        self._backup_running = False
        self.start_button.setEnabled(True)
        if getattr(result, "destination_lost", False):
            self.activity.setText("Interrumpido: destino desconectado. Reconecta el dispositivo e inspecciona la copia parcial antes de repetir el respaldo.")
        elif result.errors:
            self.activity.setText("Finalizado con errores. Revisa el informe antes de retirar el dispositivo.")
        else:
            self.activity.setText("Respaldo finalizado y verificado.")
        self.report_label.setText(
            f"Copiados y verificados: {result.copied}\nOmitidos: {result.skipped}\nErrores: {result.errors}\nInforme: {result.report_path or 'No disponible'}"
        )
        QMessageBox.information(self, "Respaldo finalizado", self.report_label.text())

    def _backup_failed(self, message):
        self._backup_running = False
        self.start_button.setEnabled(True)
        self.activity.setText("El proceso terminó con un error.")
        QMessageBox.critical(self, "Error de respaldo", message)


def main():
    from .splash import WelcomeSplash

    app = QApplication(sys.argv)
    app.setApplicationName("USB Backup Heist")
    window = HeistWindow()
    splash = WelcomeSplash()
    splash.completed.connect(window.show)
    splash.completed.connect(splash.close)
    splash.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
