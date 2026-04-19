import pystray
from PIL import Image
import threading
import time


class TrayIconManager:
    def __init__(self, note_manager, action_queue):
        self.note_manager = note_manager
        self.action_queue = action_queue
        self.icon = None
        self.preview_window = None
        self.menu_builder = None
        self.thread = None

    def set_preview_window(self, preview_window):
        self.preview_window = preview_window

    def set_menu_builder(self, menu_builder):
        self.menu_builder = menu_builder

    def create_icon(self):
        from menu_builder import MenuBuilder, create_default_icon
        
        if not self.menu_builder:
            self.menu_builder = MenuBuilder(
                self.note_manager,
                self,
                self.preview_window,
                self.queue_edit_action,
                self.queue_dialog_action
            )
        
        image = create_default_icon()
        
        menu = self.menu_builder.build_menu()
        
        self.icon = pystray.Icon(
            "TrayNote",
            image,
            "TrayNote - 托盘笔记",
            menu
        )
        
        return self.icon

    def queue_edit_action(self, category_id):
        self.action_queue.put(("edit", category_id))

    def queue_dialog_action(self, action_type, category_id=None):
        self.action_queue.put(("dialog", action_type, category_id))

    def refresh_menu(self):
        if self.icon and self.menu_builder:
            self.icon.menu = self.menu_builder.build_menu()

    def stop(self):
        if self.icon:
            self.icon.stop()
