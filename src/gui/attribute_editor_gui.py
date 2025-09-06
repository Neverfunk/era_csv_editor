"""
属性编辑界面
用于编辑属性大类和具体属性
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

class AttributeEditorGUI:
    """属性编辑器GUI"""
    
    def __init__(self, parent, data_manager, app):
        self.parent = parent
        self.data_manager = data_manager
        self.app = app
        self.current_category = None
        
        # 创建主框架
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        self.refresh_category_list()
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建水平分割的主布局
        self.paned_window = ttk.PanedWindow(self.frame, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)
        
        # 左侧：属性大类列表
        self.create_category_panel()
        
        # 右侧：属性编辑区域
        self.create_attribute_panel()
    
    def create_category_panel(self):
        """创建属性大类面板"""
        # 左侧框架
        left_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(left_frame, weight=1)
        
        # 标题
        ttk.Label(left_frame, text="属性大类", font=("Microsoft YaHei", 12, "bold")).pack(pady=(0, 10))
        
        # 搜索框
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.on_search_changed)
        ttk.Entry(search_frame, textvariable=self.search_var, width=15).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # 属性大类列表
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建Treeview用于显示大类
        self.category_tree = ttk.Treeview(list_frame, columns=("english", "chinese"), show="tree headings", height=15)
        self.category_tree.heading("#0", text="序号")
        self.category_tree.heading("english", text="英文名")
        self.category_tree.heading("chinese", text="中文名")
        
        self.category_tree.column("#0", width=50, minwidth=50)
        self.category_tree.column("english", width=100, minwidth=80)
        self.category_tree.column("chinese", width=100, minwidth=80)
        
        # 添加分隔线样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Separator", background="gray")
        
        # 滚动条
        category_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.category_tree.yview)
        self.category_tree.configure(yscrollcommand=category_scrollbar.set)
        
        self.category_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        category_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.category_tree.bind("<<TreeviewSelect>>", self.on_category_selected)
        
        # 底部按钮
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="刷新", command=self.refresh_category_list).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="配置显示名", command=self.configure_display_names).pack(side=tk.LEFT)
    
    def create_attribute_panel(self):
        """创建属性编辑面板"""
        # 右侧框架
        right_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(right_frame, weight=2)
        
        # 标题框架
        title_frame = ttk.Frame(right_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.attribute_title = ttk.Label(title_frame, text="选择一个属性大类", font=("Microsoft YaHei", 12, "bold"))
        self.attribute_title.pack(side=tk.LEFT)
        
        # 操作按钮
        btn_frame = ttk.Frame(title_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(btn_frame, text="添加属性", command=self.add_attribute).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="删除属性", command=self.delete_attribute).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="保存", command=self.save_current_category).pack(side=tk.LEFT)
        
        # 属性列表
        self.create_attribute_tree()
        
        # 编辑框架
        self.create_edit_frame()
    
    def create_attribute_tree(self):
        """创建属性树形列表"""
        tree_frame = ttk.Frame(self.frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建Treeview
        columns = ("id", "name", "comment")
        self.attribute_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # 设置列标题
        self.attribute_tree.heading("id", text="ID")
        self.attribute_tree.heading("name", text="属性名")
        self.attribute_tree.heading("comment", text="注释")
        
        # 设置列宽
        self.attribute_tree.column("id", width=80, minwidth=60)
        self.attribute_tree.column("name", width=150, minwidth=100)
        self.attribute_tree.column("comment", width=200, minwidth=150)
        
        # 添加分隔线样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Separator", background="gray")
        
        # 滚动条
        attr_scrollbar_y = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.attribute_tree.yview)
        attr_scrollbar_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.attribute_tree.xview)
        self.attribute_tree.configure(yscrollcommand=attr_scrollbar_y.set, xscrollcommand=attr_scrollbar_x.set)
        
        # 布局
        self.attribute_tree.grid(row=0, column=0, sticky="nsew")
        attr_scrollbar_y.grid(row=0, column=1, sticky="ns")
        attr_scrollbar_x.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # 绑定双击编辑事件
        self.attribute_tree.bind("<Double-1>", self.on_attribute_double_click)
        
        # 当前没有选择任何大类时，放在右侧框架的正确位置
        right_frame = list(self.paned_window.panes())[1]
        tree_frame.master = self.paned_window.nametowidget(right_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
    
    def create_edit_frame(self):
        """创建编辑框架"""
        right_frame = self.paned_window.nametowidget(list(self.paned_window.panes())[1])
        
        edit_frame = ttk.LabelFrame(right_frame, text="快速编辑", padding=10)
        edit_frame.pack(fill=tk.X, pady=(0, 10))
        
        # ID输入
        ttk.Label(edit_frame, text="ID:").grid(row=0, column=0, sticky="e", padx=(0, 5))
        self.edit_id_var = tk.StringVar()
        self.edit_id_entry = ttk.Entry(edit_frame, textvariable=self.edit_id_var, width=10)
        self.edit_id_entry.grid(row=0, column=1, sticky="w", padx=(0, 20))
        
        # 名称输入
        ttk.Label(edit_frame, text="名称:").grid(row=0, column=2, sticky="e", padx=(0, 5))
        self.edit_name_var = tk.StringVar()
        self.edit_name_entry = ttk.Entry(edit_frame, textvariable=self.edit_name_var, width=20)
        self.edit_name_entry.grid(row=0, column=3, sticky="ew", padx=(0, 20))
        
        # 注释输入
        ttk.Label(edit_frame, text="注释:").grid(row=1, column=0, sticky="e", padx=(0, 5), pady=(5, 0))
        self.edit_comment_var = tk.StringVar()
        self.edit_comment_entry = ttk.Entry(edit_frame, textvariable=self.edit_comment_var, width=40)
        self.edit_comment_entry.grid(row=1, column=1, columnspan=3, sticky="ew", pady=(5, 0))
        
        # 按钮
        button_frame = ttk.Frame(edit_frame)
        button_frame.grid(row=2, column=0, columnspan=4, pady=(10, 0))
        
        ttk.Button(button_frame, text="更新", command=self.update_attribute).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="清空", command=self.clear_edit_fields).pack(side=tk.LEFT)
        
        # 设置列权重
        edit_frame.grid_columnconfigure(3, weight=1)
    
    def refresh_category_list(self):
        """刷新属性大类列表"""
        # 清空列表
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        # 添加属性大类
        if self.data_manager:
            for i, (category_name, category) in enumerate(self.data_manager.attribute_categories.items(), 1):
                display_name = category.display_name
                item_id = self.category_tree.insert("", "end", text=str(i), 
                                                   values=(category_name, display_name), 
                                                   tags=(category_name,))
    
    def on_search_changed(self, *args):
        """搜索框内容变化"""
        search_text = self.search_var.get().lower()
        
        # 清空并重新填充
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        if self.data_manager:
            i = 1
            for category_name, category in self.data_manager.attribute_categories.items():
                if (search_text in category_name.lower() or 
                    search_text in category.display_name.lower()):
                    self.category_tree.insert("", "end", text=str(i), 
                                            values=(category_name, category.display_name), 
                                            tags=(category_name,))
                    i += 1
    
    def on_category_selected(self, event):
        """属性大类选择事件"""
        selection = self.category_tree.selection()
        if selection:
            item = selection[0]
            category_name = self.category_tree.item(item)["values"][0]
            self.load_category_attributes(category_name)
    
    def load_category_attributes(self, category_name: str):
        """加载属性大类的属性列表"""
        self.current_category = category_name
        category = self.data_manager.attribute_categories.get(category_name)
        
        if not category:
            return
        
        # 更新标题
        self.attribute_title.config(text=f"{category.display_name} ({category_name})")
        
        # 清空属性列表
        for item in self.attribute_tree.get_children():
            self.attribute_tree.delete(item)
        
        # 加载属性
        for attr_id in sorted(category.attributes.keys()):
            attr = category.attributes[attr_id]
            self.attribute_tree.insert("", "end", values=(attr_id, attr.name, attr.comment))
        
        # 清空编辑字段
        self.clear_edit_fields()
    
    def on_attribute_double_click(self, event):
        """属性双击编辑事件"""
        selection = self.attribute_tree.selection()
        if selection:
            item = selection[0]
            values = self.attribute_tree.item(item)["values"]
            
            # 填充编辑字段
            self.edit_id_var.set(values[0])
            self.edit_name_var.set(values[1])
            self.edit_comment_var.set(values[2] if len(values) > 2 else "")
    
    def add_attribute(self):
        """添加新属性"""
        if not self.current_category:
            messagebox.showwarning("警告", "请先选择一个属性大类")
            return
        
        # 简单的添加对话框
        dialog = AttributeDialog(self.frame, "添加属性", "", "", "")
        if dialog.result:
            attr_id, attr_name, attr_comment = dialog.result
            
            category = self.data_manager.attribute_categories[self.current_category]
            
            # 检查ID是否已存在
            if attr_id in category.attributes:
                messagebox.showerror("错误", f"ID {attr_id} 已存在")
                return
            
            # 添加属性
            category.add_attribute(attr_id, attr_name, attr_comment)
            
            # 刷新列表
            self.load_category_attributes(self.current_category)
            
            messagebox.showinfo("成功", "属性添加成功")
    
    def delete_attribute(self):
        """删除选中的属性"""
        if not self.current_category:
            messagebox.showwarning("警告", "请先选择一个属性大类")
            return
        
        selection = self.attribute_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请选择要删除的属性")
            return
        
        item = selection[0]
        attr_id = int(self.attribute_tree.item(item)["values"][0])
        attr_name = self.attribute_tree.item(item)["values"][1]
        
        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除属性 '{attr_name}' (ID: {attr_id}) 吗？\n\n注意：这可能会影响使用此属性的角色！"):
            category = self.data_manager.attribute_categories[self.current_category]
            category.remove_attribute(attr_id)
            
            # 刷新列表
            self.load_category_attributes(self.current_category)
            
            messagebox.showinfo("成功", "属性删除成功")
    
    def update_attribute(self):
        """更新属性"""
        if not self.current_category:
            messagebox.showwarning("警告", "请先选择一个属性大类")
            return
        
        try:
            attr_id = int(self.edit_id_var.get())
            attr_name = self.edit_name_var.get().strip()
            attr_comment = self.edit_comment_var.get().strip()
            
            if not attr_name:
                messagebox.showerror("错误", "属性名不能为空")
                return
            
            category = self.data_manager.attribute_categories[self.current_category]
            category.add_attribute(attr_id, attr_name, attr_comment)
            
            # 刷新列表
            self.load_category_attributes(self.current_category)
            
            # 清空编辑字段
            self.clear_edit_fields()
            
            messagebox.showinfo("成功", "属性更新成功")
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字ID")
    
    def clear_edit_fields(self):
        """清空编辑字段"""
        self.edit_id_var.set("")
        self.edit_name_var.set("")
        self.edit_comment_var.set("")
    
    def save_current_category(self):
        """保存当前属性大类"""
        if not self.current_category:
            messagebox.showwarning("警告", "请先选择一个属性大类")
            return
        
        if self.data_manager.save_attribute_category(self.current_category):
            messagebox.showinfo("成功", f"属性大类 '{self.current_category}' 保存成功")
        else:
            messagebox.showerror("错误", "保存失败")
    
    def configure_display_names(self):
        """配置显示名称"""
        from .config_dialog import ConfigDialog
        dialog = ConfigDialog(self.frame, self.app.config_manager)
        if dialog.result:
            # 刷新大类列表
            self.refresh_category_list()

class AttributeDialog:
    """属性编辑对话框"""
    
    def __init__(self, parent, title, attr_id="", attr_name="", attr_comment=""):
        self.result = None
        
        # 创建对话框
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 创建输入框
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # ID输入
        ttk.Label(main_frame, text="ID:").grid(row=0, column=0, sticky="e", padx=(0, 10), pady=5)
        self.id_var = tk.StringVar(value=str(attr_id) if attr_id else "")
        ttk.Entry(main_frame, textvariable=self.id_var, width=10).grid(row=0, column=1, sticky="w", pady=5)
        
        # 名称输入
        ttk.Label(main_frame, text="名称:").grid(row=1, column=0, sticky="e", padx=(0, 10), pady=5)
        self.name_var = tk.StringVar(value=attr_name)
        ttk.Entry(main_frame, textvariable=self.name_var, width=30).grid(row=1, column=1, sticky="ew", pady=5)
        
        # 注释输入
        ttk.Label(main_frame, text="注释:").grid(row=2, column=0, sticky="e", padx=(0, 10), pady=5)
        self.comment_var = tk.StringVar(value=attr_comment)
        ttk.Entry(main_frame, textvariable=self.comment_var, width=30).grid(row=2, column=1, sticky="ew", pady=5)
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=(20, 0))
        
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
        try:
            attr_id = int(self.id_var.get())
            attr_name = self.name_var.get().strip()
            attr_comment = self.comment_var.get().strip()
            
            if not attr_name:
                messagebox.showerror("错误", "属性名不能为空")
                return
            
            self.result = (attr_id, attr_name, attr_comment)
            self.dialog.destroy()
            
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字ID")
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()