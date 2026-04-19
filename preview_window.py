import tkinter as tk
from tkinter import ttk
import threading


class PreviewWindow:
    def __init__(self, note_manager, edit_callback, refresh_callback):
        self.note_manager = note_manager
        self.edit_callback = edit_callback
        self.refresh_callback = refresh_callback
        self.root = None
        self.category_id = None
        self.content_text = None

    def create(self, category_id):
        self.category_id = category_id
        
        category = self.note_manager.get_category(category_id)
        category_name = category["name"] if category else "未知分类"
        
        self.root = tk.Toplevel()
        self.root.title(f"笔记 - {category_name}")
        self.root.geometry("600x400")
        
        self._setup_ui()
        self._load_content()

    def _setup_ui(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # 内容区域
        self.content_text = tk.Text(
            main_frame,
            wrap=tk.WORD,
            font=("微软雅黑", 11),
            selectbackground="#c4e3f6",  # 选中颜色
            selectforeground="#000000"
        )
        self.content_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=self.content_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.content_text.config(yscrollcommand=scrollbar.set)
        
        # 按钮区域
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        ttk.Button(button_frame, text="✏️ 编辑", command=self._on_edit).pack(side=tk.LEFT)
        ttk.Button(button_frame, text="关闭", command=self.root.destroy).pack(side=tk.RIGHT)

    def _load_content(self):
        category = self.note_manager.get_category(self.category_id)
        if category:
            content = category.get("content", "")
            self.content_text.delete("1.0", tk.END)
            self.content_text.insert("1.0", content)
            # 设置为只读，但可以选择
            self.content_text.config(state=tk.DISABLED)

    def _on_edit(self):
        self.root.destroy()
        self.edit_callback(self.category_id)
