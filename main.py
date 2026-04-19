import sys
import time
import queue
import tkinter as tk
from tkinter import messagebox, simpledialog
from note_manager import NoteManager
from tray_icon import TrayIconManager
from preview_window import PreviewWindow
from editor_window import EditorWindow


class TrayNoteApp:
    def __init__(self):
        self.note_manager = NoteManager()
        self.action_queue = queue.Queue()
        self.tray_manager = None
        self.running = True
        self.main_root = None

    def start(self):
        print("正在初始化...")
        
        self.main_root = tk.Tk()
        self.main_root.withdraw()
        
        self.tray_manager = TrayIconManager(self.note_manager, self.action_queue)
        icon = self.tray_manager.create_icon()
        
        print("TrayNote 已启动！")
        print("右键托盘图标查看菜单")
        
        import threading
        tray_thread = threading.Thread(target=icon.run)
        tray_thread.daemon = True
        tray_thread.start()
        
        try:
            while self.running:
                self.process_queue()
                self.main_root.update()
                time.sleep(0.01)
        except KeyboardInterrupt:
            self.shutdown()

    def process_queue(self):
        try:
            action = self.action_queue.get_nowait()
            if action[0] == "edit":
                category_id = action[1]
                self.open_editor(category_id)
            elif action[0] == "dialog":
                action_type, category_id = action[1], action[2]
                self.process_dialog_action(action_type, category_id)
        except queue.Empty:
            pass

    def process_dialog_action(self, action_type, category_id):
        if action_type == "add_category":
            self.show_add_category_dialog()
        elif action_type == "rename_category":
            self.show_rename_category_dialog(category_id)
        elif action_type == "delete_category":
            self.show_delete_category_dialog(category_id)

    def open_editor(self, category_id):
        editor = EditorWindow(self.note_manager, category_id, self.refresh_menu)
        editor.create()

    def show_add_category_dialog(self):
        category_name = simpledialog.askstring("添加分类", "请输入分类名称:")
        if category_name and category_name.strip():
            self.note_manager.create_category(category_name.strip())
            self.refresh_menu()

    def show_rename_category_dialog(self, category_id):
        category = self.note_manager.get_category(category_id)
        if category:
            new_name = simpledialog.askstring("重命名分类", "请输入新名称:", initialvalue=category["name"])
            if new_name and new_name.strip():
                self.note_manager.update_category(category_id, name=new_name.strip())
                self.refresh_menu()

    def show_delete_category_dialog(self, category_id):
        if category_id == "default":
            messagebox.showinfo("提示", "默认分类不能删除！")
            return
        
        category = self.note_manager.get_category(category_id)
        if category:
            if messagebox.askyesno("确认删除", f"确定要删除分类「{category['name']}」吗？\n删除后将无法恢复！"):
                self.note_manager.delete_category(category_id)
                self.refresh_menu()

    def refresh_menu(self):
        if self.tray_manager:
            self.tray_manager.refresh_menu()

    def shutdown(self):
        print("\n正在退出...")
        self.running = False
        try:
            if self.tray_manager:
                self.tray_manager.stop()
        except:
            pass


if __name__ == "__main__":
    app = TrayNoteApp()
    app.start()
