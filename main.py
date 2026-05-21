import sys
import storage
from hotkey_manager import HotkeyManager
from ui import MainWindow
from PyQt6.QtWidgets import QApplication

def main():
    # It's important to keep a reference to the app instance
    app = QApplication(sys.argv)
    
    # Do not quit the app when the main window is closed (since we want it in the system tray)
    app.setQuitOnLastWindowClosed(False)

    hotkey_manager = HotkeyManager()
    
    # Pass storage module and hotkey_manager to the main window
    window = MainWindow(storage, hotkey_manager)
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
