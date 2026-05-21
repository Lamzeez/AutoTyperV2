import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QTableWidget, QTableWidgetItem, QHeaderView, QDialog, 
    QLabel, QLineEdit, QTextEdit, QMessageBox, QSystemTrayIcon, QMenu,
    QKeySequenceEdit
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon, QAction
import os

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class HotkeyDialog(QDialog):
    def __init__(self, parent=None, hotkey="", value=""):
        super().__init__(parent)
        self.setWindowTitle("Edit Hotkey")
        self.setFixedSize(400, 300)
        
        layout = QVBoxLayout()
        
        self.hotkey_label = QLabel("Click here and press your hotkey:")
        self.hotkey_input = QKeySequenceEdit(hotkey)
        layout.addWidget(self.hotkey_label)
        layout.addWidget(self.hotkey_input)
        
        self.value_label = QLabel("Value to paste:")
        self.value_input = QTextEdit()
        self.value_input.setPlainText(value)
        layout.addWidget(self.value_label)
        layout.addWidget(self.value_input)
        
        btn_layout = QHBoxLayout()
        self.save_btn = QPushButton("Save")
        self.save_btn.clicked.connect(self.accept)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def get_data(self):
        seq = self.hotkey_input.keySequence().toString().lower()
        seq = seq.replace("meta+", "windows+")
        return seq.strip(), self.value_input.toPlainText()


class MainWindow(QMainWindow):
    def __init__(self, storage, hotkey_manager):
        super().__init__()
        self.storage = storage
        self.hotkey_manager = hotkey_manager
        
        self.setWindowTitle("Auto Typer")
        self.setWindowIcon(QIcon(resource_path("logo.png")))
        self.resize(600, 400)
        
        self.init_ui()
        self.init_tray()
        
        # Load existing data
        self.load_data()
        
        # Start background listener
        self.hotkey_manager.start()
        
    def init_ui(self):
        central_widget = QWidget()
        layout = QVBoxLayout()
        
        # Table
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Hotkey", "Value"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        self.add_btn = QPushButton("Add")
        self.add_btn.clicked.connect(self.add_hotkey)
        
        self.edit_btn = QPushButton("Edit")
        self.edit_btn.clicked.connect(self.edit_hotkey)
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.clicked.connect(self.delete_hotkey)
        
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        
        layout.addLayout(btn_layout)
        central_widget.setLayout(layout)
        self.setCentralWidget(central_widget)

    def init_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon(resource_path("logo.png")))
        
        show_action = QAction("Show", self)
        quit_action = QAction("Exit", self)
        
        show_action.triggered.connect(self.show)
        quit_action.triggered.connect(self.quit_app)
        
        tray_menu = QMenu()
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self.tray_activated)
        self.tray_icon.show()

    def tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show()

    def closeEvent(self, event):
        # Minimize to tray
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "Auto Typer",
            "Application was minimized to Tray. Hotkeys are still active.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

    def quit_app(self):
        self.hotkey_manager.stop()
        self.tray_icon.hide()
        sys.exit()

    def load_data(self):
        hotkeys = self.storage.load_settings()
        self.hotkey_manager.update_hotkeys(hotkeys)
        self.refresh_table()

    def save_data(self):
        hotkeys = []
        for row in range(self.table.rowCount()):
            hotkey = self.table.item(row, 0).text()
            value = self.table.item(row, 1).text()
            hotkeys.append({'hotkey': hotkey, 'value': value})
        
        self.storage.save_settings(hotkeys)
        self.hotkey_manager.update_hotkeys(hotkeys)

    def refresh_table(self):
        self.table.setRowCount(0)
        for item in self.hotkey_manager.hotkeys:
            row_position = self.table.rowCount()
            self.table.insertRow(row_position)
            self.table.setItem(row_position, 0, QTableWidgetItem(item['hotkey']))
            # Replace newlines for display in table
            display_value = item['value'].replace('\n', ' \\n ')
            
            value_item = QTableWidgetItem(display_value)
            # Store original value in tooltip
            value_item.setToolTip(item['value'])
            
            self.table.setItem(row_position, 1, value_item)

    def add_hotkey(self):
        dialog = HotkeyDialog(self)
        if dialog.exec():
            hotkey, value = dialog.get_data()
            if hotkey and value:
                # Add to table
                row_position = self.table.rowCount()
                self.table.insertRow(row_position)
                self.table.setItem(row_position, 0, QTableWidgetItem(hotkey))
                self.table.setItem(row_position, 1, QTableWidgetItem(value))
                
                self.save_data()
            else:
                QMessageBox.warning(self, "Error", "Both hotkey and value are required.")

    def edit_hotkey(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Info", "Please select a hotkey to edit.")
            return
            
        row = selected_rows[0].row()
        hotkey = self.table.item(row, 0).text()
        
        # Get actual value from internal list instead of display value
        # Or we could just use self.hotkey_manager.hotkeys[row]['value']
        value = self.hotkey_manager.hotkeys[row]['value']
        
        dialog = HotkeyDialog(self, hotkey, value)
        if dialog.exec():
            new_hotkey, new_value = dialog.get_data()
            if new_hotkey and new_value:
                self.table.setItem(row, 0, QTableWidgetItem(new_hotkey))
                self.table.setItem(row, 1, QTableWidgetItem(new_value))
                self.save_data()
                self.refresh_table() # To update the display string
            else:
                QMessageBox.warning(self, "Error", "Both hotkey and value are required.")

    def delete_hotkey(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Info", "Please select a hotkey to delete.")
            return
            
        row = selected_rows[0].row()
        reply = QMessageBox.question(self, "Delete", "Are you sure you want to delete this hotkey?", 
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.table.removeRow(row)
            self.save_data()
