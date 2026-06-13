"""
图形界面模块 - iOS 26 Liquid Glass 风格
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import List, Optional, Dict, Any
import threading
import queue
import logging

logger = logging.getLogger(__name__)

# 高DPI支持
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass


# ─── iOS 26 Liquid Glass 样式常量 ─────────────────────────────────
class LG:
    """Liquid Glass 设计系统"""
    BG = '#F2F5FA'
    CARD = '#FFFFFF'
    CARD_HOVER = '#FAFBFF'
    ACCENT = '#007AFF'
    ACCENT_LIGHT = '#E3F2FF'
    ACCENT_DARK = '#0055CC'
    TEXT = '#1C1C1E'
    TEXT_SEC = '#8E8E93'
    TEXT_TERTIARY = '#C7C7CC'
    BORDER = '#E8ECF0'
    BORDER_FOCUS = '#007AFF'
    SUCCESS = '#34C759'
    WARNING = '#FF9500'
    ERROR = '#FF3B30'
    WHITE = '#FFFFFF'
    SHADOW = '#E0E4EA'
    FONT = ('Segoe UI', 10)
    FONT_SM = ('Segoe UI', 9)
    FONT_TITLE = ('Segoe UI', 11, 'bold')
    FONT_MONO = ('Cascadia Code', 10) or ('Consolas', 10)
    PAD = {'padx': 16, 'pady': 12}
    PAD_SM = {'padx': 8, 'pady': 6}
    RADIUS = 10


def _apply_liquid_glass(root, style):
    """全局应用 Liquid Glass 样式"""
    style.theme_use('clam')

    # 基础配置
    style.configure('.',
                    font=LG.FONT,
                    background=LG.BG,
                    foreground=LG.TEXT,
                    fieldbackground=LG.WHITE,
                    troughcolor=LG.BORDER,
                    selectbackground=LG.ACCENT_LIGHT,
                    selectforeground=LG.TEXT,
                    arrowcolor=LG.TEXT_SEC)

    # 窗口背景
    root.configure(bg=LG.BG)
    try:
        root.attributes('-alpha', 0.94)
    except Exception:
        pass

    # ── LabelFrame（卡片容器） ──
    style.configure('Card.TLabelframe',
                    background=LG.CARD,
                    foreground=LG.TEXT,
                    relief='flat',
                    borderwidth=0)
    style.configure('Card.TLabelframe.Label',
                    background=LG.CARD,
                    foreground=LG.TEXT,
                    font=LG.FONT_TITLE,
                    padding=(4, 0, 0, 4))

    # ── Frame ──
    style.configure('Card.TFrame', background=LG.CARD)
    style.configure('Transparent.TFrame', background=LG.BG)
    style.configure('Glass.TFrame', background='#F8FAFE')

    # ── 按钮 ──
    style.configure('Accent.TButton',
                    background=LG.ACCENT,
                    foreground=LG.WHITE,
                    font=LG.FONT,
                    borderwidth=0,
                    focuscolor='none',
                    lightcolor=LG.ACCENT,
                    darkcolor=LG.ACCENT_DARK,
                    padding=(20, 8))
    style.map('Accent.TButton',
              background=[('active', '#0066DD'), ('disabled', '#B0B8C4')],
              foreground=[('disabled', '#FFFFFF')])

    style.configure('Secondary.TButton',
                    background=LG.CARD,
                    foreground=LG.ACCENT,
                    font=LG.FONT,
                    borderwidth=1,
                    focuscolor='none',
                    padding=(16, 7))
    style.map('Secondary.TButton',
              background=[('active', LG.ACCENT_LIGHT), ('disabled', '#F0F2F5')],
              foreground=[('disabled', LG.TEXT_TERTIARY)])

    style.configure('Danger.TButton',
                    background=LG.ERROR,
                    foreground=LG.WHITE,
                    font=LG.FONT,
                    borderwidth=0,
                    focuscolor='none',
                    padding=(16, 7))
    style.map('Danger.TButton',
              background=[('active', '#CC2F26'), ('disabled', '#B0B8C4')],
              foreground=[('disabled', '#FFFFFF')])

    # ── 标签 ──
    style.configure('Header.TLabel',
                    background=LG.BG,
                    foreground=LG.TEXT,
                    font=LG.FONT_TITLE)
    style.configure('CardLabel.TLabel',
                    background=LG.CARD,
                    foreground=LG.TEXT,
                    font=LG.FONT)
    style.configure('Accent.TLabel',
                    background=LG.CARD,
                    foreground=LG.ACCENT,
                    font=LG.FONT_SM)
    style.configure('Status.TLabel',
                    background=LG.BG,
                    foreground=LG.TEXT_SEC,
                    font=LG.FONT_SM)
    style.configure('Success.TLabel',
                    background=LG.BG,
                    foreground=LG.SUCCESS,
                    font=LG.FONT_SM)
    style.configure('Error.TLabel',
                    background=LG.BG,
                    foreground=LG.ERROR,
                    font=LG.FONT_SM)

    # ── Combobox ──
    style.configure('LG.TCombobox',
                    fieldbackground=LG.WHITE,
                    background=LG.WHITE,
                    foreground=LG.TEXT,
                    arrowcolor=LG.TEXT_SEC,
                    borderwidth=1,
                    arrowborderwidth=1,
                    padding=(8, 4))
    style.map('LG.TCombobox',
              fieldbackground=[('readonly', LG.WHITE)],
              bordercolor=[('focus', LG.BORDER_FOCUS)])

    # ── Scale（滑块） ──
    style.configure('LG.Horizontal.TScale',
                    background=LG.BG,
                    troughcolor=LG.BORDER,
                    sliderlength=18,
                    sliderthickness=18,
                    borderwidth=0)

    # ── Radiobutton ──
    style.configure('LG.TRadiobutton',
                    background=LG.BG,
                    foreground=LG.TEXT,
                    font=LG.FONT,
                    indicatorcolor=LG.BORDER)
    style.map('LG.TRadiobutton',
              indicatorcolor=[('selected', LG.ACCENT), ('active', LG.BORDER_FOCUS)])

    # ── Progressbar ──
    style.configure('LG.Horizontal.TProgressbar',
                    background=LG.ACCENT,
                    troughcolor=LG.BORDER,
                    borderwidth=0,
                    thickness=6)

    # ── LabelFrame（普通） ──
    style.configure('TLabelframe',
                    background=LG.BG,
                    foreground=LG.TEXT,
                    font=LG.FONT_TITLE,
                    relief='flat',
                    borderwidth=0)
    style.configure('TLabelframe.Label',
                    background=LG.BG,
                    foreground=LG.TEXT,
                    font=LG.FONT_TITLE)


# ─── 分隔线 ────────────────────────────────────────────────────
class Separator(ttk.Frame):
    """薄灰线分隔符"""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, height=1, style='Transparent.TFrame', **kwargs)
        line = tk.Frame(self, height=1, bg=LG.BORDER)
        line.pack(fill=tk.X, padx=0)
        # 让容器高度 = 1px
        self.pack_propagate(False)


# ─── 自定义组件 ─────────────────────────────────────────────────
class CardFrame(ttk.Frame):
    """Liquid Glass 卡片容器"""
    def __init__(self, parent, title=None, **kwargs):
        super().__init__(parent, style='Card.TFrame', **kwargs)
        self._title = title
        self._build()

    def _build(self):
        # 白色背景卡片
        inner = tk.Frame(self, bg=LG.CARD, highlightbackground=LG.BORDER,
                         highlightthickness=1, highlightcolor=LG.BORDER)
        inner.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        if self._title:
            title_lbl = tk.Label(inner, text=self._title,
                                 font=LG.FONT_TITLE,
                                 bg=LG.CARD, fg=LG.TEXT,
                                 anchor='w')
            title_lbl.pack(fill=tk.X, padx=16, pady=(14, 2))

        # 内容区域引用
        self.content = inner


class ColumnMappingCard(ttk.Frame):
    """列映射卡片（源/目标文件设置）"""
    def __init__(self, parent, title: str, **kwargs):
        super().__init__(parent, style='Card.TFrame', **kwargs)
        self._title = title
        self.columns = []
        self._build()

    def _build(self):
        inner = tk.Frame(self, bg=LG.CARD, highlightbackground=LG.BORDER,
                         highlightthickness=1, highlightcolor=LG.BORDER)
        inner.pack(fill=tk.BOTH, expand=True)

        # 标题
        tk.Label(inner, text=self._title,
                 font=LG.FONT_TITLE, bg=LG.CARD, fg=LG.TEXT,
                 anchor='w').pack(fill=tk.X, padx=14, pady=(12, 6))

        self.match_col_var = tk.StringVar(value="A")
        self.data_col_var = tk.StringVar(value="")

        # 匹配列
        row1 = tk.Frame(inner, bg=LG.CARD)
        row1.pack(fill=tk.X, padx=14, pady=(4, 2))
        tk.Label(row1, text="匹配列", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_SEC, width=8, anchor='w').pack(side=tk.LEFT)
        self.match_col_combo = ttk.Combobox(row1, textvariable=self.match_col_var,
                                            state="readonly", width=12, style='LG.TCombobox')
        self.match_col_combo.pack(side=tk.LEFT)

        # 数据列
        row2 = tk.Frame(inner, bg=LG.CARD)
        row2.pack(fill=tk.X, padx=14, pady=(2, 10))
        tk.Label(row2, text="数据列", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_SEC, width=8, anchor='w').pack(side=tk.LEFT)
        self.data_col_combo = ttk.Combobox(row2, textvariable=self.data_col_var,
                                           state="readonly", width=12, style='LG.TCombobox')
        self.data_col_combo.pack(side=tk.LEFT)

    def update_columns(self, headers: List[str], has_col_letters: bool = True):
        if has_col_letters:
            col_items = []
            for i, h in enumerate(headers):
                col_letter = chr(65 + i) if i < 26 else f"列{i+1}"
                label = h if h else col_letter
                col_items.append(f"{col_letter} - {label}")
            self.columns = col_items
        else:
            self.columns = [f"列{i+1} - {h}" if h else f"列{i+1}" for i, h in enumerate(headers)]

        self.match_col_combo['values'] = self.columns
        self.data_col_combo['values'] = self.columns

        if self.columns:
            self.match_col_combo.current(0)
            if len(self.columns) > 1:
                self.data_col_combo.current(1)

    def get_match_col_index(self) -> int:
        val = self.match_col_var.get()
        for i, col in enumerate(self.columns):
            if col == val:
                return i
        return 0

    def get_data_col_index(self) -> int:
        val = self.data_col_var.get()
        for i, col in enumerate(self.columns):
            if col == val:
                return i
        return 0


class FileSelectCard(ttk.Frame):
    """文件选择卡片"""
    def __init__(self, parent, title: str, multi_select: bool = False, **kwargs):
        super().__init__(parent, style='Card.TFrame', **kwargs)
        self._title = title
        self.multi_select = multi_select
        self.file_paths: List[str] = []
        self._build()

    def _build(self):
        inner = tk.Frame(self, bg=LG.CARD, highlightbackground=LG.BORDER,
                         highlightthickness=1, highlightcolor=LG.BORDER)
        inner.pack(fill=tk.BOTH, expand=True)

        # 标题行
        header = tk.Frame(inner, bg=LG.CARD)
        header.pack(fill=tk.X, padx=14, pady=(12, 6))
        tk.Label(header, text=self._title, font=LG.FONT_TITLE,
                 bg=LG.CARD, fg=LG.TEXT).pack(side=tk.LEFT)
        tk.Label(header, text="支持 .xlsx .docx .pptx",
                 font=LG.FONT_SM, bg=LG.CARD, fg=LG.TEXT_TERTIARY).pack(side=tk.LEFT, padx=(8, 0))

        # 按钮行
        row = tk.Frame(inner, bg=LG.CARD)
        row.pack(fill=tk.X, padx=14, pady=(2, 8))

        self.btn = tk.Button(row, text="选择文件...",
                             font=LG.FONT, bg=LG.CARD, fg=LG.ACCENT,
                             relief='flat', bd=1,
                             highlightbackground=LG.BORDER,
                             activebackground=LG.ACCENT_LIGHT,
                             activeforeground=LG.ACCENT_DARK,
                             padx=12, pady=3,
                             cursor='hand2',
                             command=self._select_files)
        self.btn.pack(side=tk.LEFT)

        self.label = tk.Label(row, text="未选择文件", font=LG.FONT,
                              bg=LG.CARD, fg=LG.TEXT_TERTIARY)
        self.label.pack(side=tk.LEFT, padx=(10, 0))

        # 文件列表
        if self.multi_select:
            list_container = tk.Frame(inner, bg=LG.CARD)
            list_container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 10))

            scrollbar = tk.Scrollbar(list_container, width=10, bd=0,
                                      troughcolor=LG.BORDER, bg=LG.BORDER,
                                      activebackground=LG.TEXT_TERTIARY)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

            self.file_listbox = tk.Listbox(list_container, height=3,
                                            font=LG.FONT_SM,
                                            bg=LG.CARD, fg=LG.TEXT,
                                            relief='flat', bd=0,
                                            highlightthickness=0,
                                            selectbackground=LG.ACCENT_LIGHT,
                                            selectforeground=LG.TEXT,
                                            yscrollcommand=scrollbar.set)
            self.file_listbox.pack(fill=tk.BOTH, expand=True)
            scrollbar.config(command=self.file_listbox.yview)

    def _select_files(self):
        filetypes = [
            ("WPS Office 文件", "*.xlsx;*.docx;*.pptx"),
            ("所有文件", "*.*"),
        ]
        if self.multi_select:
            files = filedialog.askopenfilenames(title="选择源文件", filetypes=filetypes)
            if files:
                self.file_paths = list(files)
                self.label.config(text=f"已选择 {len(files)} 个文件", fg=LG.TEXT)
                self.file_listbox.delete(0, tk.END)
                for f in files:
                    self.file_listbox.insert(tk.END, os.path.basename(f))
        else:
            file = filedialog.askopenfilename(title="选择目标文件", filetypes=filetypes)
            if file:
                self.file_paths = [file]
                self.label.config(text=os.path.basename(file), fg=LG.TEXT)

    def get_files(self) -> List[str]:
        return self.file_paths


# ─── 主窗口 ─────────────────────────────────────────────────────
class WPSMatcherGUI:
    """主 GUI 类 - iOS 26 Liquid Glass 风格"""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("WPS 数据匹配填充工具 v2.0")
        self.root.geometry("780x720")
        self.root.minsize(700, 620)

        # 样式
        self.style = ttk.Style()
        _apply_liquid_glass(self.root, self.style)

        self._running = False
        self._preview_data: Dict = {}
        self._msg_queue = queue.Queue()

        self._build_ui()
        self._center_window()
        self._poll_queue()
        self._log("⌾ WPS 数据匹配填充工具 v2.0")
        self._log("选择源文件和目标文件，配置参数后开始匹配。")

    def _center_window(self):
        self.root.update_idletasks()
        w = self.root.winfo_width()
        h = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def _build_ui(self):
        # 外层滚动画布
        canvas = tk.Canvas(self.root, bg=LG.BG, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(self.root, orient='vertical', command=canvas.yview)
        scroll_frame = ttk.Frame(canvas, style='Transparent.TFrame')

        scroll_frame.bind('<Configure>',
                          lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=scroll_frame, anchor='nw', width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)

        # 自适应宽度
        def _resize_canvas(event):
            canvas_width = event.width
            canvas.itemconfig(1, width=canvas_width - 4)  # 1 = create_window ID
        canvas.bind('<Configure>', _resize_canvas)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # 标题头
        header = tk.Frame(scroll_frame, bg=LG.BG)
        header.pack(fill=tk.X, padx=20, pady=(20, 6))

        tk.Label(header, text="WPS 数据匹配填充工具",
                 font=('Segoe UI', 18, 'bold'), bg=LG.BG, fg=LG.TEXT).pack(anchor='w')
        tk.Label(header, text="在 WPS Office 文件之间进行智能数据匹配和填充",
                 font=LG.FONT, bg=LG.BG, fg=LG.TEXT_SEC).pack(anchor='w', pady=(2, 0))

        # ─── 文件选择 ───
        self.source_card = FileSelectCard(scroll_frame, "源文件", multi_select=True)
        self.source_card.pack(fill=tk.X, padx=20, pady=(10, 4))

        self.target_card = FileSelectCard(scroll_frame, "目标文件")
        self.target_card.pack(fill=tk.X, padx=20, pady=(4, 8))

        Separator(scroll_frame).pack(fill=tk.X, padx=20, pady=2)

        # ─── Sheet 选择 ───
        sheet_card = tk.Frame(scroll_frame, bg=LG.CARD, highlightbackground=LG.BORDER,
                              highlightthickness=1)
        sheet_card.pack(fill=tk.X, padx=20, pady=(6, 6))

        tk.Label(sheet_card, text="工作表选择", font=LG.FONT_TITLE,
                 bg=LG.CARD, fg=LG.TEXT).pack(anchor='w', padx=14, pady=(10, 6))

        sheet_row = tk.Frame(sheet_card, bg=LG.CARD)
        sheet_row.pack(fill=tk.X, padx=14, pady=(0, 10))

        tk.Label(sheet_row, text="源文件工作表", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_SEC).grid(row=0, column=0, sticky='w', padx=(0, 8))
        self.source_sheet_var = tk.StringVar()
        self.source_sheet_combo = ttk.Combobox(sheet_row, textvariable=self.source_sheet_var,
                                               state="readonly", width=22, style='LG.TCombobox')
        self.source_sheet_combo.grid(row=0, column=1, padx=(0, 24))
        self.source_sheet_combo.bind('<<ComboboxSelected>>', self._on_source_sheet_change)

        tk.Label(sheet_row, text="目标文件工作表", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_SEC).grid(row=0, column=2, sticky='w', padx=(0, 8))
        self.target_sheet_var = tk.StringVar()
        self.target_sheet_combo = ttk.Combobox(sheet_row, textvariable=self.target_sheet_var,
                                               state="readonly", width=22, style='LG.TCombobox')
        self.target_sheet_combo.grid(row=0, column=3, padx=(0, 0))
        self.target_sheet_combo.bind('<<ComboboxSelected>>', self._on_target_sheet_change)

        sheet_row.grid_columnconfigure(1, weight=0)
        sheet_row.grid_columnconfigure(3, weight=0)

        # ─── 列映射 ───
        mapping_row = tk.Frame(scroll_frame, bg=LG.BG)
        mapping_row.pack(fill=tk.X, padx=20, pady=(4, 8))

        self.source_cfg = ColumnMappingCard(mapping_row, "源文件列设置")
        self.source_cfg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        self.target_cfg = ColumnMappingCard(mapping_row, "目标文件列设置")
        self.target_cfg.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(6, 0))

        Separator(scroll_frame).pack(fill=tk.X, padx=20, pady=2)

        # ─── 匹配选项 ───
        option_card = tk.Frame(scroll_frame, bg=LG.CARD, highlightbackground=LG.BORDER,
                               highlightthickness=1)
        option_card.pack(fill=tk.X, padx=20, pady=(6, 6))

        tk.Label(option_card, text="匹配选项", font=LG.FONT_TITLE,
                 bg=LG.CARD, fg=LG.TEXT).pack(anchor='w', padx=14, pady=(10, 4))

        # 匹配类型
        type_frame = tk.Frame(option_card, bg=LG.CARD)
        type_frame.pack(fill=tk.X, padx=14, pady=(2, 2))

        self.match_type_var = tk.StringVar(value="智能匹配")
        exact_rb = ttk.Radiobutton(type_frame, text="精确匹配",
                                    variable=self.match_type_var, value="精确匹配",
                                    command=self._on_match_type_change, style='LG.TRadiobutton')
        exact_rb.pack(side=tk.LEFT, padx=(0, 16))
        tk.Label(type_frame, text="完全相同才匹配", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_TERTIARY).pack(side=tk.LEFT, padx=(0, 24))

        smart_rb = ttk.Radiobutton(type_frame, text="智能匹配",
                                    variable=self.match_type_var, value="智能匹配",
                                    command=self._on_match_type_change, style='LG.TRadiobutton')
        smart_rb.pack(side=tk.LEFT, padx=(0, 8))
        tk.Label(type_frame, text="智能剥离后缀+前缀惩罚", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_TERTIARY).pack(side=tk.LEFT)

        # 阈值
        thresh_frame = tk.Frame(option_card, bg=LG.CARD)
        thresh_frame.pack(fill=tk.X, padx=14, pady=(4, 10))

        tk.Label(thresh_frame, text="匹配阈值", font=LG.FONT_SM,
                 bg=LG.CARD, fg=LG.TEXT_SEC).pack(side=tk.LEFT)
        self.threshold_var = tk.DoubleVar(value=0.5)
        self.threshold_scale = ttk.Scale(thresh_frame, from_=0.1, to=1.0,
                                          variable=self.threshold_var,
                                          orient=tk.HORIZONTAL, length=180,
                                          style='LG.Horizontal.TScale')
        self.threshold_scale.pack(side=tk.LEFT, padx=(10, 8))
        self.threshold_label = tk.Label(thresh_frame, text="0.50",
                                         font=LG.FONT_MONO,
                                         bg=LG.CARD, fg=LG.ACCENT)
        self.threshold_label.pack(side=tk.LEFT)

        def update_threshold_label(*args):
            self.threshold_label.config(text=f"{self.threshold_var.get():.2f}")
        self.threshold_var.trace_add('write', update_threshold_label)

        Separator(scroll_frame).pack(fill=tk.X, padx=20, pady=2)

        # ─── 操作按钮 ───
        btn_container = tk.Frame(scroll_frame, bg=LG.BG)
        btn_container.pack(fill=tk.X, padx=20, pady=(8, 4))

        self.preview_btn = tk.Button(btn_container, text="预览匹配",
                                      font=LG.FONT, bg=LG.CARD, fg=LG.ACCENT,
                                      relief='flat', bd=1,
                                      highlightbackground=LG.BORDER,
                                      activebackground=LG.ACCENT_LIGHT,
                                      padx=20, pady=6, cursor='hand2',
                                      command=self._preview_match)
        self.preview_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.run_btn = tk.Button(btn_container, text="开始匹配",
                                  font=LG.FONT, bg=LG.ACCENT, fg=LG.WHITE,
                                  relief='flat', bd=0,
                                  activebackground=LG.ACCENT_DARK,
                                  activeforeground=LG.WHITE,
                                  padx=24, pady=7, cursor='hand2',
                                  command=self._run_match)
        self.run_btn.pack(side=tk.LEFT, padx=(0, 8))

        self.stop_btn = tk.Button(btn_container, text="停止",
                                   font=LG.FONT, bg=LG.ERROR, fg=LG.WHITE,
                                   relief='flat', bd=0,
                                   activebackground='#CC2F26',
                                   padx=20, pady=7, cursor='hand2',
                                   state=tk.DISABLED,
                                   command=self._stop_match)
        self.stop_btn.pack(side=tk.LEFT)

        # ─── 进度 ───
        progress_container = tk.Frame(scroll_frame, bg=LG.BG)
        progress_container.pack(fill=tk.X, padx=20, pady=(4, 2))

        self.progress_var = tk.DoubleVar(value=0.0)
        self.progress_bar = ttk.Progressbar(progress_container, variable=self.progress_var,
                                            maximum=1.0, mode='determinate',
                                            style='LG.Horizontal.TProgressbar')
        self.progress_bar.pack(fill=tk.X, pady=(4, 2))

        self.status_label = tk.Label(progress_container, text="就绪 · 选择文件并配置参数",
                                      font=LG.FONT_SM,
                                      bg=LG.BG, fg=LG.TEXT_SEC)
        self.status_label.pack()

        # ─── 结果区域 ───
        result_card = tk.Frame(scroll_frame, bg=LG.CARD, highlightbackground=LG.BORDER,
                               highlightthickness=1)
        result_card.pack(fill=tk.BOTH, expand=True, padx=20, pady=(4, 20))

        tk.Label(result_card, text="匹配结果", font=LG.FONT_TITLE,
                 bg=LG.CARD, fg=LG.TEXT).pack(anchor='w', padx=14, pady=(10, 4))

        text_container = tk.Frame(result_card, bg=LG.CARD)
        text_container.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 10))

        scrollbar_text = tk.Scrollbar(text_container, width=10, bd=0,
                                       troughcolor=LG.BORDER, bg=LG.BORDER,
                                       activebackground=LG.TEXT_TERTIARY)
        scrollbar_text.pack(side=tk.RIGHT, fill=tk.Y)

        self.result_text = tk.Text(text_container, height=8,
                                    font=LG.FONT_MONO,
                                    bg='#FAFBFC', fg=LG.TEXT,
                                    relief='flat', bd=0,
                                    highlightthickness=0,
                                    padx=10, pady=8,
                                    wrap=tk.WORD,
                                    yscrollcommand=scrollbar_text.set)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        scrollbar_text.config(command=self.result_text.yview)

        # 调整 Canvas 宽度
        self.root.update_idletasks()
        canvas.itemconfig(1, width=self.root.winfo_width() - scrollbar.winfo_width())

    # ─── 方法 ─────────────────────────────────────────────────

    def _select_source_files(self):
        filetypes = [("WPS Office 文件", "*.xlsx *.docx *.pptx"), ("所有文件", "*.*")]
        files = filedialog.askopenfilenames(title="选择源文件", filetypes=filetypes)
        if files:
            self.source_card.file_paths = list(files)
            self.source_card.label.config(text=f"已选择 {len(files)} 个文件", fg=LG.TEXT)
            self.source_card.file_listbox.delete(0, tk.END)
            for f in files:
                self.source_card.file_listbox.insert(tk.END, os.path.basename(f))
            self._update_sheet_options()

    def _select_target_file(self):
        filetypes = [("Excel 文件", "*.xlsx"), ("所有文件", "*.*")]
        file = filedialog.askopenfilename(title="选择目标文件", filetypes=filetypes)
        if file:
            self.target_card.file_paths = [file]
            self.target_card.label.config(text=os.path.basename(file), fg=LG.TEXT)
            self._update_sheet_options()

    def _update_sheet_options(self):
        from file_handler import FileHandler
        source_files = self.source_card.get_files()
        if source_files:
            try:
                xlsx_files = [f for f in source_files if f.lower().endswith('.xlsx')]
                if xlsx_files:
                    sheets = FileHandler.get_xlsx_sheets(xlsx_files[0])
                    self.source_sheet_combo['values'] = sheets
                    if sheets:
                        self.source_sheet_combo.current(0)
                        self._load_source_headers(xlsx_files[0], sheets[0])
            except Exception as e:
                self._log(f"读取源文件失败: {e}")

        target_files = self.target_card.get_files()
        if target_files:
            try:
                sheets = FileHandler.get_xlsx_sheets(target_files[0])
                self.target_sheet_combo['values'] = sheets
                if sheets:
                    self.target_sheet_combo.current(0)
                    self._load_target_headers(target_files[0], sheets[0])
            except Exception as e:
                self._log(f"读取目标文件失败: {e}")

    def _load_source_headers(self, file_path, sheet_name):
        from file_handler import FileHandler
        try:
            headers = FileHandler.get_xlsx_headers(file_path, sheet_name)
            self.source_cfg.update_columns(headers)
        except Exception as e:
            self._log(f"读取源文件列头失败: {e}")

    def _load_target_headers(self, file_path, sheet_name):
        from file_handler import FileHandler
        try:
            headers = FileHandler.get_xlsx_headers(file_path, sheet_name)
            self.target_cfg.update_columns(headers)
        except Exception as e:
            self._log(f"读取目标文件列头失败: {e}")

    def _on_source_sheet_change(self, event=None):
        source_files = self.source_card.get_files()
        xlsx_files = [f for f in source_files if f.lower().endswith('.xlsx')]
        if xlsx_files:
            sheet = self.source_sheet_var.get()
            if sheet:
                self._load_source_headers(xlsx_files[0], sheet)

    def _on_target_sheet_change(self, event=None):
        target_files = self.target_card.get_files()
        if target_files:
            sheet = self.target_sheet_var.get()
            if sheet:
                self._load_target_headers(target_files[0], sheet)

    def _on_match_type_change(self):
        is_smart = self.match_type_var.get() == "智能匹配"
        state = tk.NORMAL if is_smart else tk.DISABLED
        self.threshold_scale.config(state=state)

    def _validate_inputs(self) -> bool:
        source_files = self.source_card.get_files()
        target_files = self.target_card.get_files()
        if not source_files:
            messagebox.showwarning("提示", "请选择至少一个源文件。")
            return False
        if not target_files:
            messagebox.showwarning("提示", "请选择目标文件。")
            return False
        if not self.source_sheet_var.get():
            messagebox.showwarning("提示", "请选择源文件工作表。")
            return False
        if not self.target_sheet_var.get():
            messagebox.showwarning("提示", "请选择目标文件工作表。")
            return False
        return True

    def _log(self, message: str):
        self._msg_queue.put(('log', message))

    def _set_progress(self, value: float):
        self._msg_queue.put(('progress', value))

    def _set_status(self, text: str, color: str = '#8E8E93'):
        self._msg_queue.put(('status', text, color))

    def _poll_queue(self):
        try:
            while True:
                msg = self._msg_queue.get_nowait()
                if msg[0] == 'log':
                    self._do_log(msg[1])
                elif msg[0] == 'progress':
                    self.progress_var.set(msg[1])
                elif msg[0] == 'status':
                    self.status_label.config(text=msg[1], fg=msg[2])
                elif msg[0] == 'messagebox':
                    getattr(messagebox, msg[1])(msg[2], msg[3])
                elif msg[0] == 'set_running':
                    self._do_set_running(msg[1])
        except queue.Empty:
            pass
        self.root.after(100, self._poll_queue)

    def _do_log(self, message: str):
        self.result_text.insert(tk.END, message + "\n")
        self.result_text.see(tk.END)

    def _set_running(self, running: bool):
        self._running = running
        if threading.current_thread() is threading.main_thread():
            self._do_set_running(running)
        else:
            self._msg_queue.put(('set_running', running))

    def _do_set_running(self, running: bool):
        state = tk.DISABLED if running else tk.NORMAL
        self.run_btn.config(state=state, bg=LG.TEXT_TERTIARY if running else LG.ACCENT)
        self.preview_btn.config(state=state)
        self.stop_btn.config(state=tk.NORMAL if running else tk.DISABLED)
        self.source_card.btn.config(state=state)
        self.target_card.btn.config(state=state)

    def _run_match(self):
        if self._running:
            return
        if not self._validate_inputs():
            return
        self._set_running(True)
        self._preview_data = {}
        thread = threading.Thread(target=self._do_match, daemon=True)
        thread.start()

    def _do_match(self):
        from matcher import Matcher
        from file_handler import FileHandler
        try:
            self._set_progress(0.0)
            self._set_status("正在读取文件...")

            source_files = self.source_card.get_files()
            target_file = self.target_card.get_files()[0]
            source_sheet = self.source_sheet_var.get()
            target_sheet = self.target_sheet_var.get()
            source_match_col = self.source_cfg.get_match_col_index()
            target_match_col = self.target_cfg.get_match_col_index()
            source_data_col = self.source_cfg.get_data_col_index()
            target_data_col = self.target_cfg.get_data_col_index()
            match_type = self.match_type_var.get()
            threshold = self.threshold_var.get()

            self._log("─" * 50)
            self._log(f"匹配类型: {match_type}")
            self._log(f"源文件: {len(source_files)} 个 | 目标: {os.path.basename(target_file)}")

            target_data = FileHandler.read_file(target_file)
            if target_sheet not in target_data['sheets']:
                self._log(f"✗ 工作表 '{target_sheet}' 不存在")
                self._set_status("工作表不存在", LG.ERROR)
                return

            target_rows = target_data['sheets'][target_sheet]['rows']
            self._log(f"目标文件数据行数: {len(target_rows)}")

            total_matched = 0
            total_unmatched = 0
            total_processed = 0
            matcher_obj = Matcher(match_type=match_type, threshold=threshold)

            for file_idx, source_file in enumerate(source_files):
                if not self._running:
                    self._log("操作已停止")
                    break

                base_name = os.path.basename(source_file)
                self._set_status(f"正在处理: {base_name}")
                self._log(f"\n[{file_idx + 1}/{len(source_files)}] {base_name}")

                source_data = FileHandler.read_file(source_file)
                if source_sheet not in source_data.get('sheets', {}):
                    self._log(f"  ✗ 工作表 '{source_sheet}' 不可用")
                    continue

                source_rows = source_data['sheets'][source_sheet]['rows']
                self._log(f"  源数据: {len(source_rows)} 行")

                if not source_rows:
                    continue

                updates = matcher_obj.match_and_update(
                    source_rows, target_rows,
                    source_match_col, target_match_col,
                    [source_data_col], [target_data_col],
                    has_header=True
                )

                if updates and self._running:
                    self._set_status(f"正在写入: {base_name}")
                    seen = {}
                    for row, col, val in updates:
                        seen[(row, col)] = val
                    deduped = [(r, c, v) for (r, c), v in seen.items()]
                    FileHandler.update_xlsx_cells(target_file, target_sheet, deduped)

                stats = matcher_obj.stats
                total_matched += stats['matched']
                total_unmatched += stats['unmatched']
                total_processed += stats['total']
                self._log(f"  ✓ 匹配: {stats['matched']} | 未匹配: {stats['unmatched']}")

                self._set_progress((file_idx + 1) / len(source_files))

            self._log("─" * 50)
            self._log(f"完成! 匹配: {total_matched} | 未匹配: {total_unmatched} | 总计: {total_processed}")
            self._set_status(f"完成 ✓ 匹配: {total_matched} | 未匹配: {total_unmatched}",
                            LG.SUCCESS if total_matched > 0 else LG.WARNING)

            if total_matched == 0:
                self._msg_queue.put(('messagebox', 'info', '匹配结果',
                                    "未找到匹配项。\n尝试使用模糊匹配或调整阈值。"))

        except Exception as e:
            logger.exception("匹配出错")
            self._log(f"\n✗ 错误: {e}")
            self._set_status("处理出错", LG.ERROR)
            self._msg_queue.put(('messagebox', 'error', '错误', f"{e}"))
        finally:
            self._set_running(False)
            self._set_progress(1.0)

    def _preview_match(self):
        if not self._validate_inputs():
            return
        from matcher import Matcher
        from file_handler import FileHandler
        try:
            source_files = self.source_card.get_files()
            target_file = self.target_card.get_files()[0]
            source_sheet = self.source_sheet_var.get()
            target_sheet = self.target_sheet_var.get()
            source_match_col = self.source_cfg.get_match_col_index()
            target_match_col = self.target_cfg.get_match_col_index()
            match_type = self.match_type_var.get()
            threshold = self.threshold_var.get()

            self.result_text.delete(1.0, tk.END)
            self._log("─" * 50)
            self._log("匹配预览")

            target_data = FileHandler.read_file(target_file)
            target_rows = target_data['sheets'][target_sheet]['rows']

            source_data = FileHandler.read_file(source_files[0])
            source_rows = source_data['sheets'][source_sheet]['rows']

            self._log(f"源: {len(source_rows)} 行 → 目标: {len(target_rows)} 行\n")

            matcher = Matcher(match_type=match_type, threshold=threshold)
            preview_count = min(10, len(source_rows))
            self._log(f"前 {preview_count} 条匹配:")

            target_match_values = []
            for row in target_rows:
                val = str(row[target_match_col]) if row and len(row) > target_match_col and row[target_match_col] is not None else ''
                target_match_values.append(val)

            found = False
            for i in range(preview_count):
                if i >= len(source_rows):
                    break
                row = source_rows[i]
                if not row or len(row) <= source_match_col:
                    continue
                src_val = str(row[source_match_col]) if row[source_match_col] is not None else ''
                if not src_val.strip():
                    continue

                match_val, score, idx = matcher.find_match(src_val, target_match_values)
                if match_val:
                    found = True
                    self._log(f"  {src_val:<22} → {str(match_val):<22}  [{score:.2f}]")
                else:
                    self._log(f"  {src_val:<22} → {'<无匹配>':<22}  [---]")

            if not found:
                self._log("\n  未找到匹配，请调整匹配类型或阈值。")

            self._log("─" * 50)
        except Exception as e:
            self._log(f"预览出错: {e}")

    def _stop_match(self):
        self._running = False
        self._set_status("正在停止...", LG.WARNING)
        self._log("正在停止操作...")

    def run(self):
        self.root.mainloop()


def launch_gui():
    app = WPSMatcherGUI()
    app.run()
