"""
配置对话框
用于设置程序配置和中英文对照表
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json

class ConfigDialog:
    """配置对话框"""
    
    def __init__(self, parent, config_manager):
        self.config_manager = config_manager
        self.result = False
        
        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("设置")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        x = parent_x + (parent_width - 600) // 2
        y = parent_y + (parent_height - 500) // 2
        self.dialog.geometry(f"600x500+{x}+{y}")
        
        # 创建界面
        self.create_widgets()
        self.load_config()
        
        # 等待对话框关闭
        self.dialog.wait_window()
    
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建选项卡
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 显示名称选项卡
        self.create_display_names_tab()
        
        # 界面设置选项卡
        self.create_ui_settings_tab()
        
        # 编辑器设置选项卡
        self.create_editor_settings_tab()
        
        # 数据设置选项卡
        self.create_data_settings_tab()
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # 左侧按钮
        left_buttons = ttk.Frame(button_frame)
        left_buttons.pack(side=tk.LEFT)
        
        ttk.Button(left_buttons, text="导入配置", command=self.import_config).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(left_buttons, text="导出配置", command=self.export_config).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(left_buttons, text="重置", command=self.reset_config).pack(side=tk.LEFT)
        
        # 右侧按钮
        right_buttons = ttk.Frame(button_frame)
        right_buttons.pack(side=tk.RIGHT)
        
        ttk.Button(right_buttons, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(right_buttons, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
    
    def create_display_names_tab(self):
        """创建显示名称选项卡"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="属性大类显示名称")
        
        # 说明标签
        info_label = ttk.Label(tab_frame, 
            text="设置属性大类的中文显示名称，用于界面显示", 
            font=("Microsoft YaHei", 9))
        info_label.pack(pady=(10, 15))
        
        # 创建表格
        self.create_display_names_table(tab_frame)
        
        # 操作按钮
        btn_frame = ttk.Frame(tab_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 10))
        
        ttk.Button(btn_frame, text="添加", command=self.add_display_name).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="删除选中", command=self.delete_display_name).pack(side=tk.LEFT)
    
    def create_display_names_table(self, parent):
        """创建显示名称表格"""
        # 表格框架
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10)
        
        # 创建Treeview
        columns = ("english", "chinese")
        self.display_names_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        self.display_names_tree.heading("english", text="英文名（文件名）")
        self.display_names_tree.heading("chinese", text="中文显示名")
        
        self.display_names_tree.column("english", width=200, minwidth=150)
        self.display_names_tree.column("chinese", width=200, minwidth=150)
        
        # 滚动条
        names_scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.display_names_tree.yview)
        self.display_names_tree.configure(yscrollcommand=names_scrollbar.set)
        
        self.display_names_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        names_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击编辑事件
        self.display_names_tree.bind("<Double-1>", self.edit_display_name)
    
    def create_ui_settings_tab(self):
        """创建界面设置选项卡"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="界面设置")
        
        # 创建设置项
        settings_frame = ttk.Frame(tab_frame, padding=20)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # 窗口大小
        size_frame = ttk.LabelFrame(settings_frame, text="窗口大小", padding=10)
        size_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(size_frame, text="宽度:").grid(row=0, column=0, sticky="e", padx=(0, 10))
        self.window_width_var = tk.StringVar()
        ttk.Entry(size_frame, textvariable=self.window_width_var, width=10).grid(row=0, column=1, sticky="w")
        
        ttk.Label(size_frame, text="高度:").grid(row=0, column=2, sticky="e", padx=(20, 10))
        self.window_height_var = tk.StringVar()
        ttk.Entry(size_frame, textvariable=self.window_height_var, width=10).grid(row=0, column=3, sticky="w")
        
        # 字体设置
        font_frame = ttk.LabelFrame(settings_frame, text="字体设置", padding=10)
        font_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(font_frame, text="字体:").grid(row=0, column=0, sticky="e", padx=(0, 10))
        self.font_family_var = tk.StringVar()
        font_combo = ttk.Combobox(font_frame, textvariable=self.font_family_var, width=20)
        font_combo['values'] = ("Microsoft YaHei", "SimSun", "SimHei", "Arial", "Helvetica")
        font_combo.grid(row=0, column=1, sticky="w")
        
        ttk.Label(font_frame, text="大小:").grid(row=0, column=2, sticky="e", padx=(20, 10))
        self.font_size_var = tk.StringVar()
        ttk.Entry(font_frame, textvariable=self.font_size_var, width=10).grid(row=0, column=3, sticky="w")
    
    def create_editor_settings_tab(self):
        """创建编辑器设置选项卡"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="编辑器设置")
        
        settings_frame = ttk.Frame(tab_frame, padding=20)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # 显示选项
        display_frame = ttk.LabelFrame(settings_frame, text="显示选项", padding=10)
        display_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.show_id_var = tk.BooleanVar()
        ttk.Checkbutton(display_frame, text="显示ID列", variable=self.show_id_var).pack(anchor="w")
        
        self.show_comment_var = tk.BooleanVar()
        ttk.Checkbutton(display_frame, text="显示注释列", variable=self.show_comment_var).pack(anchor="w")
        
        # 安全选项
        safety_frame = ttk.LabelFrame(settings_frame, text="安全选项", padding=10)
        safety_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.confirm_delete_var = tk.BooleanVar()
        ttk.Checkbutton(safety_frame, text="删除前确认", variable=self.confirm_delete_var).pack(anchor="w")
        
        self.batch_warning_var = tk.BooleanVar()
        ttk.Checkbutton(safety_frame, text="批量操作警告", variable=self.batch_warning_var).pack(anchor="w")
    
    def create_data_settings_tab(self):
        """创建数据设置选项卡"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="数据设置")
        
        settings_frame = ttk.Frame(tab_frame, padding=20)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # 备份选项
        backup_frame = ttk.LabelFrame(settings_frame, text="备份设置", padding=10)
        backup_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.auto_backup_var = tk.BooleanVar()
        ttk.Checkbutton(backup_frame, text="自动备份", variable=self.auto_backup_var).pack(anchor="w")
        
        backup_count_frame = ttk.Frame(backup_frame)
        backup_count_frame.pack(fill=tk.X, pady=(5, 0))
        
        ttk.Label(backup_count_frame, text="备份文件数量:").pack(side=tk.LEFT)
        self.backup_count_var = tk.StringVar()
        ttk.Entry(backup_count_frame, textvariable=self.backup_count_var, width=10).pack(side=tk.LEFT, padx=(10, 0))
        
        # 编码设置
        encoding_frame = ttk.LabelFrame(settings_frame, text="文件编码", padding=10)
        encoding_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(encoding_frame, text="默认编码:").pack(side=tk.LEFT)
        self.encoding_var = tk.StringVar()
        encoding_combo = ttk.Combobox(encoding_frame, textvariable=self.encoding_var, width=15)
        encoding_combo['values'] = ("utf-8", "gbk", "utf-16", "shift_jis")
        encoding_combo.pack(side=tk.LEFT, padx=(10, 0))
        
        # 自动保存
        self.auto_save_var = tk.BooleanVar()
        ttk.Checkbutton(settings_frame, text="自动保存修改", variable=self.auto_save_var).pack(anchor="w")
    
    def load_config(self):
        """加载配置到界面"""
        config = self.config_manager.get_all_settings()
        
        # 加载显示名称
        self.load_display_names()
        
        # 加载界面设置
        ui_settings = config["ui_settings"]
        self.window_width_var.set(str(ui_settings["window_width"]))
        self.window_height_var.set(str(ui_settings["window_height"]))
        self.font_family_var.set(ui_settings["font_family"])
        self.font_size_var.set(str(ui_settings["font_size"]))
        
        # 加载编辑器设置
        editor_settings = config["editor_settings"]
        self.show_id_var.set(editor_settings["show_id_column"])
        self.show_comment_var.set(editor_settings["show_comment_column"])
        self.confirm_delete_var.set(editor_settings["confirm_delete"])
        self.batch_warning_var.set(editor_settings["batch_operation_warning"])
        
        # 加载数据设置
        data_settings = config["data_settings"]
        self.auto_backup_var.set(data_settings["auto_backup"])
        self.backup_count_var.set(str(data_settings["backup_count"]))
        self.encoding_var.set(data_settings["encoding"])
        self.auto_save_var.set(data_settings["auto_save"])
    
    def load_display_names(self):
        """加载显示名称到表格"""
        # 清空表格
        for item in self.display_names_tree.get_children():
            self.display_names_tree.delete(item)
        
        # 加载数据
        display_names = self.config_manager.get_display_names()
        for english, chinese in display_names.items():
            self.display_names_tree.insert("", "end", values=(english, chinese))
    
    def add_display_name(self):
        """添加显示名称"""
        dialog = DisplayNameDialog(self.dialog, "添加显示名称", "", "")
        if dialog.result:
            english, chinese = dialog.result
            
            # 检查是否已存在
            for item in self.display_names_tree.get_children():
                if self.display_names_tree.item(item)["values"][0] == english:
                    messagebox.showerror("错误", "该英文名已存在")
                    return
            
            # 添加到表格
            self.display_names_tree.insert("", "end", values=(english, chinese))
    
    def edit_display_name(self, event):
        """编辑显示名称"""
        selection = self.display_names_tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = self.display_names_tree.item(item)["values"]
        english, chinese = values
        
        dialog = DisplayNameDialog(self.dialog, "编辑显示名称", english, chinese)
        if dialog.result:
            new_english, new_chinese = dialog.result
            self.display_names_tree.item(item, values=(new_english, new_chinese))
    
    def delete_display_name(self):
        """删除显示名称"""
        selection = self.display_names_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请选择要删除的项目")
            return
        
        if messagebox.askyesno("确认删除", "确定要删除选中的显示名称吗？"):
            for item in selection:
                self.display_names_tree.delete(item)
    
    def save_config(self):
        """保存配置"""
        try:
            # 保存显示名称
            display_names = {}
            for item in self.display_names_tree.get_children():
                values = self.display_names_tree.item(item)["values"]
                display_names[values[0]] = values[1]
            self.config_manager.update_display_names(display_names)
            
            # 保存界面设置
            self.config_manager.set_ui_setting("window_width", int(self.window_width_var.get()))
            self.config_manager.set_ui_setting("window_height", int(self.window_height_var.get()))
            self.config_manager.set_ui_setting("font_family", self.font_family_var.get())
            self.config_manager.set_ui_setting("font_size", int(self.font_size_var.get()))
            
            # 保存编辑器设置
            self.config_manager.set_editor_setting("show_id_column", self.show_id_var.get())
            self.config_manager.set_editor_setting("show_comment_column", self.show_comment_var.get())
            self.config_manager.set_editor_setting("confirm_delete", self.confirm_delete_var.get())
            self.config_manager.set_editor_setting("batch_operation_warning", self.batch_warning_var.get())
            
            # 保存数据设置
            self.config_manager.set_data_setting("auto_backup", self.auto_backup_var.get())
            self.config_manager.set_data_setting("backup_count", int(self.backup_count_var.get()))
            self.config_manager.set_data_setting("encoding", self.encoding_var.get())
            self.config_manager.set_data_setting("auto_save", self.auto_save_var.get())
            
            return True
        except ValueError as e:
            messagebox.showerror("错误", f"配置值无效：{str(e)}")
            return False
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败：{str(e)}")
            return False
    
    def import_config(self):
        """导入配置"""
        file_path = filedialog.askopenfilename(
            title="选择配置文件",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            if self.config_manager.import_config(file_path):
                messagebox.showinfo("成功", "配置导入成功")
                self.load_config()
            else:
                messagebox.showerror("错误", "配置导入失败")
    
    def export_config(self):
        """导出配置"""
        file_path = filedialog.asksaveasfilename(
            title="保存配置文件",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            if self.config_manager.export_config(file_path):
                messagebox.showinfo("成功", "配置导出成功")
            else:
                messagebox.showerror("错误", "配置导出失败")
    
    def reset_config(self):
        """重置配置"""
        if messagebox.askyesno("确认重置", "确定要重置为默认配置吗？\n这将丢失所有自定义设置！"):
            self.config_manager.reset_to_default()
            self.load_config()
            messagebox.showinfo("成功", "配置已重置为默认值")
    
    def ok_clicked(self):
        """确定按钮点击"""
        if self.save_config():
            self.result = True
            self.dialog.destroy()
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()

class DisplayNameDialog:
    """显示名称编辑对话框"""
    
    def __init__(self, parent, title, english="", chinese=""):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("350x150")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建输入框
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 英文名输入
        ttk.Label(main_frame, text="英文名:").grid(row=0, column=0, sticky="e", padx=(0, 10), pady=5)
        self.english_var = tk.StringVar(value=english)
        ttk.Entry(main_frame, textvariable=self.english_var, width=25).grid(row=0, column=1, sticky="ew", pady=5)
        
        # 中文名输入
        ttk.Label(main_frame, text="中文名:").grid(row=1, column=0, sticky="e", padx=(0, 10), pady=5)
        self.chinese_var = tk.StringVar(value=chinese)
        ttk.Entry(main_frame, textvariable=self.chinese_var, width=25).grid(row=1, column=1, sticky="ew", pady=5)
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=(15, 0))
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
        
        # 设置列权重
        main_frame.grid_columnconfigure(1, weight=1)
        
        # 绑定回车键
        self.dialog.bind("<Return>", lambda e: self.ok_clicked())
        self.dialog.bind("<Escape>", lambda e: self.cancel_clicked())
        
        # 等待对话框关闭
        self.dialog.wait_window()
    
    def ok_clicked(self):
        """确定按钮点击"""
        english = self.english_var.get().strip()
        chinese = self.chinese_var.get().strip()
        
        if not english or not chinese:
            messagebox.showerror("错误", "英文名和中文名都不能为空")
            return
        
        self.result = (english, chinese)
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()