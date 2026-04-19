import tkinter as tk
from tkinter import ttk, messagebox


class EditorWindow:
    def __init__(self, note_manager, category_id, refresh_callback):
        self.note_manager = note_manager
        self.category_id = category_id
        self.refresh_callback = refresh_callback
        self.root = None
        self.content_text = None
        self.window_state = "normal"
        self._drag_data = None
        
        self.category = self.note_manager.get_category(category_id)
        self.category_name = self.category["name"] if self.category else "未知分类"
        self.original_content = self.category.get("content", "") if self.category else ""

    def create(self):
        self.root = tk.Toplevel()
        self.root.title(self.category_name)
        self.root.geometry("580x520")
        self.root.minsize(480, 460)
        self.root.configure(bg='#1F1F1F')
        
        self._setup_ui()
        self._load_content()
        self._center_window()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _setup_ui(self):
        # 主容器
        container = tk.Frame(self.root, bg='#1F1F1F')
        container.pack(fill=tk.BOTH, expand=True)
        
        # 顶部自定义标题栏
        title_bar = tk.Frame(container, bg='#1A1A1A', height=50)
        title_bar.pack(fill=tk.X)
        title_bar.bind("<Button-1>", self._start_drag)
        title_bar.bind("<B1-Motion>", self._on_drag)
        
        # 标题
        title_label = tk.Label(
            title_bar,
            text=self.category_name,
            font=('Microsoft YaHei', 14, 'normal'),
            bg='#1A1A1A',
            fg='#D0D0D0',
            padx=20
        )
        title_label.pack(side=tk.LEFT, pady=10, anchor=tk.W)
        title_label.bind("<Button-1>", self._start_drag)
        title_label.bind("<B1-Motion>", self._on_drag)
        
        # 保存按钮
        save_btn = tk.Button(
            title_bar,
            text="保存",
            command=self.save_content,
            font=('Microsoft YaHei', 12),
            bg='#1A1A1A',
            fg='#D0D0D0',
            activebackground='#252525',
            activeforeground='#D0D0D0',
            relief=tk.FLAT,
            bd=0,
            padx=15,
            cursor='hand2'
        )
        save_btn.pack(side=tk.RIGHT, pady=10, padx=10)
        
        # 内容区
        content_frame = tk.Frame(container, bg='#1F1F1F', padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        self.content_text = tk.Text(
            content_frame,
            wrap=tk.WORD,
            font=('Microsoft YaHei', 13),
            undo=True,
            maxundo=100,
            padx=5,
            pady=5,
            borderwidth=0,
            highlightthickness=0,
            bg='#1F1F1F',
            fg='#D0D0D0',
            insertbackground='#60A5FA',
            insertwidth=2,
            relief=tk.FLAT
        )
        self.content_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(
            content_frame,
            orient=tk.VERTICAL,
            command=self.content_text.yview,
            bg='#2A2A2A',
            activebackground='#333333',
            troughcolor='#1F1F1F',
            highlightthickness=0,
            width=6,
            relief=tk.FLAT
        )
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.content_text.config(yscrollcommand=scrollbar.set)
        
        # 底部控制栏 - 确保能看到！
        bottom_bar = tk.Frame(container, bg='#1A1A1A', height=60)
        bottom_bar.pack(fill=tk.X, side=tk.BOTTOM)
        bottom_bar.pack_propagate(False)  # 防止内容改变高度
        
        # 控制按钮
        btn_frame = tk.Frame(bottom_bar, bg='#1A1A1A')
        btn_frame.pack(side=tk.RIGHT, padx=15, pady=10)
        
        # 最小化
        minimize_btn = tk.Button(
            btn_frame,
            text="—",
            command=self.minimize_window,
            font=('Arial', 16),
            bg='#1A1A1A',
            fg='#D0D0D0',
            activebackground='#252525',
            activeforeground='#D0D0D0',
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        minimize_btn.pack(side=tk.LEFT, padx=5)
        
        # 最大化
        maximize_btn = tk.Button(
            btn_frame,
            text="□",
            command=self.toggle_maximize,
            font=('Arial', 14),
            bg='#1A1A1A',
            fg='#D0D0D0',
            activebackground='#252525',
            activeforeground='#D0D0D0',
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        maximize_btn.pack(side=tk.LEFT, padx=5)
        
        # 关闭
        close_btn = tk.Button(
            btn_frame,
            text="×",
            command=self.on_close,
            font=('Arial', 18),
            bg='#1A1A1A',
            fg='#D0D0D0',
            activebackground='#E53E3E',
            activeforeground='#FFFFFF',
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=8,
            cursor='hand2'
        )
        close_btn.pack(side=tk.LEFT, padx=5)
        
        # 快捷键
        self.content_text.bind("<Control-s>", lambda e: self.save_content())
        self.root.bind("<Escape>", lambda e: self.on_close())

    def _load_content(self):
        self.content_text.delete("1.0", tk.END)
        self.content_text.insert("1.0", self.original_content)

    def minimize_window(self):
        self.root.iconify()

    def toggle_maximize(self):
        if self.window_state == "normal":
            self.root.state('zoomed')
            self.window_state = "maximized"
        else:
            self.root.state('normal')
            self.window_state = "normal"

    def save_content(self):
        content = self.content_text.get("1.0", tk.END).rstrip("\n")
        
        self.note_manager.update_category(self.category_id, content=content)
        self.original_content = content
        
        if self.refresh_callback:
            self.refresh_callback()

    def on_close(self):
        current_content = self.content_text.get("1.0", tk.END).rstrip("\n")
        if current_content != self.original_content:
            result = messagebox.askyesnocancel(
                "未保存",
                f"「{self.category_name}」内容已修改，是否保存？",
                icon='question'
            )
            if result is None:
                return
            elif result:
                self.save_content()
        self.root.destroy()

    def _start_drag(self, event):
        self._drag_data = {'x': event.x, 'y': event.y}

    def _on_drag(self, event):
        if self._drag_data is None:
            return
        x = self.root.winfo_x() + (event.x - self._drag_data['x'])
        y = self.root.winfo_y() + (event.y - self._drag_data['y'])
        self.root.geometry(f"+{x}+{y}")

    def _center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (w // 2)
        y = (self.root.winfo_screenheight() // 2) - (h // 2)
        self.root.geometry(f"{w}x{h}+{x}+{y}")
