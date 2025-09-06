"""
主窗口界面
包含选项卡式布局：属性编辑和角色编辑
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
from .attribute_editor_gui import AttributeEditorGUI
from .character_editor_gui import CharacterEditorGUI
from .config_dialog import ConfigDialog

class MainWindow:
    """主窗口类"""
    
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.data_manager = None
        
        # 创建界面
        self.create_widgets()
        self.create_menu()
        
    def create_widgets(self):
        """创建主界面组件"""
        # 创建主框架
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建选项卡
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        # 创建状态栏
        self.create_statusbar()
        
        # 初始状态显示欢迎页面
        self.show_welcome_page()
    
    def create_toolbar(self):
        """创建工具栏"""
        self.toolbar = ttk.Frame(self.main_frame)
        self.toolbar.pack(fill=tk.X, pady=(0, 5))
        
        # 文件操作按钮
        ttk.Button(self.toolbar, text="打开目录", command=self.open_directory).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(self.toolbar, text="保存全部", command=self.save_all).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(self.toolbar, text="重新加载", command=self.reload_data).pack(side=tk.LEFT, padx=(0, 5))
        
        # 分隔符
        ttk.Separator(self.toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 配置按钮
        ttk.Button(self.toolbar, text="设置", command=self.open_settings).pack(side=tk.LEFT, padx=(0, 5))
        
        # 右侧信息
        self.info_label = ttk.Label(self.toolbar, text="请选择CSV目录")
        self.info_label.pack(side=tk.RIGHT)
    
    def create_menu(self):
        """创建菜单栏"""
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        
        # 文件菜单
        file_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开目录...", command=self.open_directory, accelerator="Ctrl+O")
        file_menu.add_separator()
        file_menu.add_command(label="保存全部", command=self.save_all, accelerator="Ctrl+S")
        file_menu.add_command(label="重新加载", command=self.reload_data, accelerator="F5")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit, accelerator="Ctrl+Q")
        
        # 编辑菜单
        edit_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="编辑", menu=edit_menu)
        edit_menu.add_command(label="设置...", command=self.open_settings)
        
        # 帮助菜单
        help_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self.show_about)
        
        # 绑定快捷键
        self.root.bind("<Control-o>", lambda e: self.open_directory())
        self.root.bind("<Control-s>", lambda e: self.save_all())
        self.root.bind("<F5>", lambda e: self.reload_data())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
    
    def create_statusbar(self):
        """创建状态栏"""
        self.statusbar = ttk.Frame(self.main_frame)
        self.statusbar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.statusbar, text="就绪")
        self.status_label.pack(side=tk.LEFT)
        
        # 进度条（隐藏状态）
        self.progress = ttk.Progressbar(self.statusbar, mode='indeterminate')
        
    def show_welcome_page(self):
        """显示欢迎页面"""
        welcome_frame = ttk.Frame(self.notebook)
        self.notebook.add(welcome_frame, text="欢迎")
        
        # 欢迎内容
        welcome_label = ttk.Label(welcome_frame, 
            text="欢迎使用ERA CSV编辑器\n\n请点击'打开目录'选择CSV文件夹\n或将包含CSV文件的文件夹拖拽到此处",
            font=("Microsoft YaHei", 12),
            anchor=tk.CENTER)
        welcome_label.pack(expand=True, fill=tk.BOTH)
        
        # 打开按钮
        ttk.Button(welcome_frame, text="选择CSV目录", 
                  command=self.open_directory,
                  style="Accent.TButton").pack(pady=20)
    
    def show_path_selection(self):
        """显示路径选择对话框"""
        self.open_directory()
    
    def open_directory(self):
        """打开目录选择对话框"""
        directory = filedialog.askdirectory(
            title="选择CSV文件夹",
            initialdir=os.getcwd()
        )
        
        if directory:
            self.app.load_data(directory)
    
    def data_loaded(self, data_manager):
        """数据加载完成后的回调"""
        self.data_manager = data_manager
        
        # 清除欢迎页面
        for tab_id in self.notebook.tabs():
            self.notebook.forget(tab_id)
        
        # 创建编辑器选项卡
        self.create_editor_tabs()
        
        # 更新界面状态
        self.update_ui_state()
    
    def create_editor_tabs(self):
        """创建编辑器选项卡"""
        # 属性编辑选项卡
        self.attribute_editor = AttributeEditorGUI(self.notebook, self.data_manager, self.app)
        self.notebook.add(self.attribute_editor.frame, text="属性编辑")
        
        # 角色编辑选项卡
        self.character_editor = CharacterEditorGUI(self.notebook, self.data_manager, self.app)
        self.notebook.add(self.character_editor.frame, text="角色编辑")
        
        # 默认选择属性编辑
        self.notebook.select(0)
    
    def update_ui_state(self):
        """更新界面状态"""
        if self.data_manager:
            category_count = len(self.data_manager.attribute_categories)
            character_count = len(self.data_manager.characters)
            self.info_label.config(text=f"属性大类: {category_count}, 角色: {character_count}")
            self.status_label.config(text=f"数据已加载 - 路径: {self.data_manager.csv_root_path}")
        else:
            self.info_label.config(text="未加载数据")
            self.status_label.config(text="请选择CSV目录")
    
    def save_all(self):
        """保存所有修改"""
        if not self.data_manager:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        try:
            self.progress.pack(side=tk.RIGHT, padx=(5, 0))
            self.progress.start()
            self.status_label.config(text="正在保存...")
            self.root.update()
            
            success_count, total_count = self.data_manager.save_all()
            
            self.progress.stop()
            self.progress.pack_forget()
            
            if success_count == total_count:
                self.status_label.config(text=f"保存成功 - {success_count}/{total_count} 个文件")
                messagebox.showinfo("成功", f"所有文件保存成功！\n共保存 {success_count} 个文件")
            else:
                self.status_label.config(text=f"部分保存失败 - {success_count}/{total_count} 个文件")
                messagebox.showwarning("警告", f"部分文件保存失败！\n成功: {success_count}, 总计: {total_count}")
        
        except Exception as e:
            self.progress.stop()
            self.progress.pack_forget()
            self.status_label.config(text="保存失败")
            messagebox.showerror("错误", f"保存时出现错误：{str(e)}")
    
    def reload_data(self):
        """重新加载数据"""
        if not self.data_manager:
            messagebox.showwarning("警告", "请先加载数据")
            return
        
        if messagebox.askyesno("确认", "重新加载将丢失未保存的修改，是否继续？"):
            try:
                csv_path = str(self.data_manager.csv_root_path)
                self.app.load_data(csv_path)
            except Exception as e:
                messagebox.showerror("错误", f"重新加载失败：{str(e)}")
    
    def open_settings(self):
        """打开设置对话框"""
        dialog = ConfigDialog(self.root, self.app.config_manager)
        if dialog.result:
            # 配置已更新，刷新界面
            self.update_ui_state()
    
    def show_about(self):
        """显示关于对话框"""
        about_text = """ERA CSV编辑器 v1.0

一个用于编辑ERA游戏CSV数据文件的可视化工具

功能特性：
• 属性大类编辑（查看、修改、添加属性）
• 角色数据编辑（单个和批量编辑）
• 支持分号注释格式
• 中英文属性名称对照
• 自动备份和数据验证

开发者：Assistant
版本：1.0.0"""
        
        messagebox.showinfo("关于", about_text)
    
    def on_closing(self):
        """窗口关闭事件"""
        if self.data_manager:
            if messagebox.askyesno("确认", "是否保存修改后再退出？"):
                self.save_all()
        self.root.destroy()