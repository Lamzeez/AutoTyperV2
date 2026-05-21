import keyboard
import pyperclip
import time

class HotkeyManager:
    def __init__(self):
        self.hotkeys = [] # list of dicts: {'hotkey': 'alt+k', 'value': 'text...'}
        self.running = False
        self.registered_hooks = []
    
    def update_hotkeys(self, new_hotkeys):
        self.hotkeys = new_hotkeys
        if self.running:
            self.restart()
            
    def start(self):
        if self.running:
            return
        
        self.running = True
        self.registered_hooks.clear()
        
        for item in self.hotkeys:
            hotkey = item.get('hotkey')
            value = item.get('value')
            if hotkey and value:
                try:
                    # Register the hotkey and pass the value to the callback
                    hook = keyboard.add_hotkey(hotkey, self._paste_text, args=[value], suppress=True)
                    self.registered_hooks.append(hook)
                except Exception as e:
                    print(f"Failed to register hotkey {hotkey}: {e}")

    def stop(self):
        if not self.running:
            return
        
        self.running = False
        keyboard.unhook_all_hotkeys()
        self.registered_hooks.clear()

    def restart(self):
        self.stop()
        self.start()

    def _paste_text(self, text):
        # We need to save current clipboard, set new text, simulate ctrl+v, and restore clipboard
        original_clipboard = pyperclip.paste()
        pyperclip.copy(text)
        
        # Give system a tiny moment to register the new clipboard content
        time.sleep(0.05)
        
        # Simulate Ctrl+V to paste
        keyboard.send('ctrl+v')
        
        # Give system a moment to complete the paste before restoring clipboard
        time.sleep(0.1)
        
        # Restore clipboard
        pyperclip.copy(original_clipboard)
