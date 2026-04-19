import pystray
from PIL import Image, ImageDraw
import tkinter as tk
from tkinter import messagebox
import uuid


def create_default_icon():
    import os
    icon_path = os.path.join(os.path.dirname(__file__), 'icon.png')
    
    if os.path.exists(icon_path):
        try:
            image = Image.open(icon_path)
            # 确保是64x64像素
            if image.size != (64, 64):
                image = image.resize((64, 64), Image.Resampling.LANCZOS)
            return image
        except:
            pass
    
    # 如果没有图片文件，或者加载失败，用默认的
    width, height = 64, 64
    image = Image.new('RGB', (width, height), color='#1E1E1E')
    dc = ImageDraw.Draw(image)
    
    dc.rectangle([10, 10, 54, 54], outline='#60A5FA', width=2)
    dc.line([32, 10, 32, 54], fill='#60A5FA', width=2)
    
    return image


class MenuBuilder:
    def __init__(self, note_manager, tray_icon, preview_window, edit_callback, dialog_callback):
        self.note_manager = note_manager
        self.tray_icon = tray_icon
        self.preview_window = preview_window
        self.edit_callback = edit_callback
        self.dialog_callback = dialog_callback
        self.icon = None

    def set_icon(self, icon):
        self.icon = icon

    def build_menu(self):
        category_tree = self.note_manager.get_category_tree()
        menu_items = []
        
        for category in category_tree:
            menu_items.extend(self._build_category_menu(category))
        
        if menu_items:
            menu_items.append(pystray.Menu.SEPARATOR)
        
        menu_items.extend([
            pystray.MenuItem("✏️ 编辑默认分类", lambda icon: self.edit_callback("default")),
            pystray.MenuItem("➕ 添加分类", lambda icon: self.dialog_callback("add_category", None)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("❌ 退出", self.on_quit)
        ])
        
        return pystray.Menu(*menu_items)

    def _build_category_menu(self, category, level=0):
        items = []
        category_id = category["id"]
        category_name = category["name"]
        
        items.append(pystray.MenuItem(f"📁 {category_name}", lambda icon: self.edit_callback(category_id)))
        
        sub_items = [
            pystray.MenuItem("✏️ 编辑", lambda icon: self.edit_callback(category_id)),
            pystray.MenuItem("📝 重命名", lambda icon: self.dialog_callback("rename_category", category_id)),
        ]
        if category_id != "default":
            sub_items.append(pystray.MenuItem("🗑️ 删除", lambda icon: self.dialog_callback("delete_category", category_id)))
        
        items.append(pystray.MenuItem(f"    ...", pystray.Menu(*sub_items)))
        
        return items

    def on_quit(self, icon=None, item=None):
        if icon:
            icon.stop()

    def refresh_menu(self):
        pass
