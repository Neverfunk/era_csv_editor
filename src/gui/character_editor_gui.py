"""
角色编辑界面
用于编辑单个角色和批量操作
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List, Dict, Any

class CharacterEditorGUI:
    """角色编辑器GUI"""
    
    def __init__(self, parent, data_manager, app):
        self.parent = parent
        self.data_manager = data_manager
        self.app = app
        self.current_character_id = -1
        
        # 创建主框架
        self.frame = ttk.Frame(parent)
        self.create_widgets()
        self.refresh_character_list()
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建水平分割的主布局
        self.paned_window = ttk.PanedWindow(self.frame, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)
        
        # 左侧：角色列表
        self.create_character_panel()
        
        # 右侧：角色编辑区域
        self.create_edit_panel()
    
    def create_character_panel(self):
        """创建角色列表面板"""
        # 左侧框架
        left_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(left_frame, weight=1)
        
        # 标题和搜索
        title_frame = ttk.Frame(left_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(title_frame, text="角色列表", font=("Microsoft YaHei", 12, "bold")).pack(side=tk.LEFT)
        
        # 搜索框
        search_frame = ttk.Frame(left_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="搜索:").pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.on_search_changed)
        ttk.Entry(search_frame, textvariable=self.search_var, width=15).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        # 角色列表
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建Treeview用于显示角色
        self.character_tree = ttk.Treeview(list_frame, columns=("id", "name", "nickname"), show="headings", height=20)
        self.character_tree.heading("id", text="ID")
        self.character_tree.heading("name", text="名前")
        self.character_tree.heading("nickname", text="呼び名")
        
        self.character_tree.column("id", width=50, minwidth=40)
        self.character_tree.column("name", width=100, minwidth=80)
        self.character_tree.column("nickname", width=100, minwidth=80)
        
        # 添加分隔线样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Separator", background="gray")
        
        # 滚动条
        char_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.character_tree.yview)
        self.character_tree.configure(yscrollcommand=char_scrollbar.set)
        
        self.character_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        char_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.character_tree.bind("<<TreeviewSelect>>", self.on_character_selected)
        
        # 底部按钮
        button_frame = ttk.Frame(left_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="刷新", command=self.refresh_character_list).pack(fill=tk.X, pady=(0, 5))
        ttk.Button(button_frame, text="批量编辑", command=self.open_batch_editor).pack(fill=tk.X)
    
    def create_edit_panel(self):
        """创建编辑面板"""
        # 右侧框架
        right_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(right_frame, weight=2)
        
        # 标题框架
        title_frame = ttk.Frame(right_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.character_title = ttk.Label(title_frame, text="选择一个角色", font=("Microsoft YaHei", 12, "bold"))
        self.character_title.pack(side=tk.LEFT)
        
        # 操作按钮
        btn_frame = ttk.Frame(title_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        ttk.Button(btn_frame, text="保存角色", command=self.save_current_character).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_frame, text="重置", command=self.reload_current_character).pack(side=tk.LEFT)
        
        # 创建选项卡用于不同类型的属性
        self.edit_notebook = ttk.Notebook(right_frame)
        self.edit_notebook.pack(fill=tk.BOTH, expand=True)
        
        # 基本信息选项卡
        self.create_basic_info_tab()
        
        # 属性编辑选项卡
        self.create_attribute_tabs()
    
    def create_basic_info_tab(self):
        """创建基本信息选项卡"""
        basic_frame = ttk.Frame(self.edit_notebook)
        self.edit_notebook.add(basic_frame, text="基本信息")
        
        # 基本信息编辑
        info_frame = ttk.LabelFrame(basic_frame, text="角色基本信息", padding=10)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        # ID
        ttk.Label(info_frame, text="角色ID:").grid(row=0, column=0, sticky="e", padx=(0, 10), pady=5)
        self.char_id_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.char_id_var, width=10, state="readonly").grid(row=0, column=1, sticky="w", pady=5)
        
        # 名前
        ttk.Label(info_frame, text="名前:").grid(row=1, column=0, sticky="e", padx=(0, 10), pady=5)
        self.char_name_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.char_name_var, width=30).grid(row=1, column=1, sticky="ew", pady=5)
        
        # 呼び名
        ttk.Label(info_frame, text="呼び名:").grid(row=2, column=0, sticky="e", padx=(0, 10), pady=5)
        self.char_nickname_var = tk.StringVar()
        ttk.Entry(info_frame, textvariable=self.char_nickname_var, width=30).grid(row=2, column=1, sticky="ew", pady=5)
        
        info_frame.grid_columnconfigure(1, weight=1)
        
        # 文件信息
        file_frame = ttk.LabelFrame(basic_frame, text="文件信息", padding=10)
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.file_path_label = ttk.Label(file_frame, text="文件路径: 未选择角色")
        self.file_path_label.pack(anchor="w")
        
        # 角色详细信息
        details_frame = ttk.LabelFrame(basic_frame, text="角色详细信息", padding=10)
        details_frame.pack(fill=tk.BOTH, expand=True)
        
        self.details_text = tk.Text(details_frame, height=15, state="disabled", font=("Consolas", 9))
        details_scrollbar = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_attribute_tabs(self):
        """创建属性编辑选项卡"""
        # 为每个主要的属性大类创建选项卡
        self.attribute_frames = {}
        self.attribute_trees = {}
        
        # 预定义的属性大类顺序（使用英文键名）
        priority_categories = ["Base", "Talent", "Abl"]
        
        # 首先创建优先级高的选项卡
        for category_name in priority_categories:
            if category_name in self.data_manager.attribute_categories:
                self.create_category_tab(category_name)
        
        # 创建专门的Relation选项卡
        self.create_relation_tab()
        
        # 然后创建其他选项卡
        for category_name in self.data_manager.attribute_categories:
            if category_name not in priority_categories and category_name != "CSTR":
                self.create_category_tab(category_name)
    
    def create_category_tab(self, category_name: str):
        """为特定属性大类创建选项卡"""
        category = self.data_manager.attribute_categories[category_name]
        
        # 创建选项卡框架
        tab_frame = ttk.Frame(self.edit_notebook)
        self.edit_notebook.add(tab_frame, text=category.display_name)
        self.attribute_frames[category_name] = tab_frame
        
        # 创建属性编辑区域
        # 普通属性编辑
        self.create_normal_attribute_editor(tab_frame, category_name)
    
    def create_normal_attribute_editor(self, parent, category_name: str):
        """创建普通属性编辑器"""
        # 工具栏
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(toolbar, text="添加属性", 
                  command=lambda: self.add_character_attribute(category_name)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="删除选中", 
                  command=lambda: self.delete_character_attribute(category_name)).pack(side=tk.LEFT)
        
        # 属性列表
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建Treeview
        columns = ("attr_name", "value", "attr_id")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        tree.heading("attr_name", text="属性名")
        tree.heading("value", text="值")
        tree.heading("attr_id", text="属性ID")
        
        tree.column("attr_name", width=150, minwidth=100)
        tree.column("value", width=100, minwidth=80)
        tree.column("attr_id", width=80, minwidth=60)
        
        # 添加分隔线样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Separator", background="gray")
        
        # 滚动条
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=tree_scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击编辑事件
        tree.bind("<Double-1>", lambda e: self.edit_attribute_value(category_name))
        
        # 初始显示提示信息
        tree.insert("", "end", values=("请先在左侧选择一个角色", "", ""))
        
        self.attribute_trees[category_name] = tree
    
    def create_relation_tab(self):
        """创建专门的Relation选项卡"""
        # 创建选项卡框架
        tab_frame = ttk.Frame(self.edit_notebook)
        self.edit_notebook.add(tab_frame, text="Relation")
        self.attribute_frames["相性"] = tab_frame
        
        # 创建相性编辑器
        self.create_relation_editor(tab_frame, "相性")
    
    def create_relation_editor(self, parent, category_name: str):
        """创建相性属性编辑器"""
        # 说明标签
        info_label = ttk.Label(parent, text="相性属性：第二列为目标角色ID，第三列为相性值", 
                              font=("Microsoft YaHei", 9))
        info_label.pack(pady=(0, 10))
        
        # 工具栏
        toolbar = ttk.Frame(parent)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(toolbar, text="添加相性", 
                  command=lambda: self.add_relation_attribute()).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(toolbar, text="删除选中", 
                  command=lambda: self.delete_character_attribute(category_name)).pack(side=tk.LEFT)
        
        # 相性列表
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ("target_char", "target_name", "relation_value")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        tree.heading("target_char", text="目标角色ID")
        tree.heading("target_name", text="目标角色名")
        tree.heading("relation_value", text="相性值")
        
        tree.column("target_char", width=80, minwidth=60)
        tree.column("target_name", width=150, minwidth=100)
        tree.column("relation_value", width=80, minwidth=60)
        
        # 添加分隔线样式
        style = ttk.Style()
        style.configure("Treeview", rowheight=25)
        style.configure("Treeview.Separator", background="gray")
        
        # 滚动条
        tree_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=tree_scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击编辑事件
        tree.bind("<Double-1>", lambda e: self.edit_relation_value())
        
        # 初始显示提示信息
        tree.insert("", "end", values=("请先在左侧选择一个角色", "", ""))
        
        self.attribute_trees[category_name] = tree
    
    def refresh_character_list(self):
        """刷新角色列表"""
        # 保存当前选择
        current_selection = None
        if self.current_character_id != -1:
            current_selection = self.current_character_id
        
        # 清空列表
        for item in self.character_tree.get_children():
            self.character_tree.delete(item)
        
        # 添加角色（按ID数字顺序排序）
        if self.data_manager:
            # 按角色ID数字顺序排序
            sorted_characters = sorted(self.data_manager.characters.values(), key=lambda x: x.id)
            first_item_id = None
            
            for character in sorted_characters:
                item_id = self.character_tree.insert("", "end", 
                                         values=(character.id, character.name, character.nickname))
                # 记录第一个角色项ID
                if first_item_id is None:
                    first_item_id = item_id
                
                # 如果这是当前选择的角色，重新选择它
                if current_selection is not None and character.id == current_selection:
                    self.character_tree.selection_set(item_id)
                    # 确保选择事件被触发
                    self.character_tree.see(item_id)
                    # 手动触发选择事件以确保状态同步
                    self.frame.after_idle(lambda: self.on_character_selected(None))
            
            # 如果没有当前选择且有角色数据，自动选择第一个角色
            if current_selection is None and first_item_id is not None and self.current_character_id == -1:
                self.character_tree.selection_set(first_item_id)
                self.character_tree.see(first_item_id)
                # 手动触发选择事件
                self.frame.after_idle(lambda: self.on_character_selected(None))
    
    def on_search_changed(self, *args):
        """搜索框内容变化"""
        search_text = self.search_var.get().lower()
        
        # 保存当前选择
        current_selection = None
        if self.current_character_id != -1:
            current_selection = self.current_character_id
        
        # 清空并重新填充
        for item in self.character_tree.get_children():
            self.character_tree.delete(item)
        
        if self.data_manager:
            # 按角色ID数字顺序排序
            sorted_characters = sorted(self.data_manager.characters.values(), key=lambda x: x.id)
            for character in sorted_characters:
                if (search_text in character.name.lower() or 
                    search_text in character.nickname.lower() or
                    search_text in str(character.id)):
                    item_id = self.character_tree.insert("", "end", 
                                             values=(character.id, character.name, character.nickname))
                    # 如果这是当前选择的角色，重新选择它
                    if current_selection is not None and character.id == current_selection:
                        self.character_tree.selection_set(item_id)
                        # 确保选择事件被触发
                        self.character_tree.see(item_id)
                        # 手动触发选择事件以确保状态同步
                        self.frame.after_idle(lambda: self.on_character_selected(None))
    
    def on_character_selected(self, event):
        """角色选择事件"""
        try:
            selection = self.character_tree.selection()
            if selection:
                item = selection[0]
                values = self.character_tree.item(item)["values"]
                if values and len(values) > 0:
                    character_id = int(values[0])
                    self.load_character(character_id)
        except (ValueError, IndexError) as e:
            # 如果选择事件处理出错，重置当前选择
            self.current_character_id = -1
            print(f"角色选择事件处理出错: {e}")
    
    def load_character(self, character_id: int):
        """加载角色数据"""
        # 确保角色ID有效
        if character_id is None or character_id == -1:
            return
            
        self.current_character_id = character_id
        character = self.data_manager.characters.get(character_id)
        
        if not character:
            # 如果角色不存在，重置当前选择
            self.current_character_id = -1
            return
        
        # 更新基本信息
        self.character_title.config(text=f"{character.name} ({character.nickname})")
        self.char_id_var.set(str(character.id))
        self.char_name_var.set(character.name)
        self.char_nickname_var.set(character.nickname)
        self.file_path_label.config(text=f"文件路径: {character.file_path}")
        
        # 更新角色详细信息
        self.update_character_details(character)
        
        # 加载各个属性选项卡
        self.load_character_attributes(character)
    
    def load_character_attributes(self, character):
        """加载角色属性到各个选项卡"""
        # 按属性大类分组
        attributes_by_category = {}
        for attr in character.attributes:
            if attr.category not in attributes_by_category:
                attributes_by_category[attr.category] = []
            attributes_by_category[attr.category].append(attr)
        
        # 更新各个属性树
        for category_name, tree in self.attribute_trees.items():
            # 清空树
            for item in tree.get_children():
                tree.delete(item)
            
            # 查找对应的中文类别名
            chinese_category_name = self.get_chinese_category_name(category_name)
            
            # 添加属性
            if chinese_category_name in attributes_by_category and attributes_by_category[chinese_category_name]:
                for attr in attributes_by_category[chinese_category_name]:
                    if category_name == "相性":
                        # 相性属性特殊处理
                        target_char_id = attr.attr_id_or_name
                        target_char = self.data_manager.characters.get(int(target_char_id), None)
                        target_name = target_char.name if target_char else f"未知角色({target_char_id})"
                        tree.insert("", "end", values=(target_char_id, target_name, attr.value))
                    else:
                        # 普通属性
                        attr_name = self.get_attribute_display_name(category_name, attr.attr_id_or_name)
                        tree.insert("", "end", values=(attr_name, attr.value, attr.attr_id_or_name))
            else:
                # 如果该类别没有属性，显示提示信息（更清晰的提示）
                if category_name == "相性":
                    tree.insert("", "end", values=("暂无相性属性", "点击'添加相性'按钮添加", ""))
                else:
                    tree.insert("", "end", values=("暂无此类属性", "点击'添加属性'按钮添加", ""))
    
    def get_chinese_category_name(self, english_category_name: str) -> str:
        """获取英文属性大类名对应的中文名"""
        # 从配置管理器获取显示名称映射
        display_names = self.app.config_manager.get_display_names()
        return display_names.get(english_category_name, english_category_name)
    
    def get_attribute_display_name(self, category_name: str, attr_id_or_name: str) -> str:
        """获取属性显示名称"""
        category = self.data_manager.attribute_categories.get(category_name)
        if category and str(attr_id_or_name).isdigit():
            attr_id = int(attr_id_or_name)
            return category.get_attribute_name(attr_id)
        return str(attr_id_or_name)
    
    def update_character_details(self, character):
        """更新角色详细信息显示"""
        self.details_text.config(state="normal")
        self.details_text.delete(1.0, tk.END)
        
        # 显示基本信息
        self.details_text.insert(tk.END, f"番号,{character.id}\n")
        self.details_text.insert(tk.END, f"名前,{character.name}\n")
        self.details_text.insert(tk.END, f"呼び名,{character.nickname}\n")
        self.details_text.insert(tk.END, "\n")
        
        # 按属性大类分组
        attributes_by_category = {}
        for attr in character.attributes:
            if attr.category not in attributes_by_category:
                attributes_by_category[attr.category] = []
            attributes_by_category[attr.category].append(attr)
        
        # 按预定义顺序显示属性
        category_order = ["CSTR", "基礎", "素質", "能力", "相性"]
        
        for category_name in category_order:
            if category_name in attributes_by_category:
                attrs = attributes_by_category[category_name]
                for attr in attrs:
                    value_str = str(attr.value) if attr.value != "" else ""
                    self.details_text.insert(tk.END, f"{attr.category},{attr.attr_id_or_name},{value_str}\n")
                self.details_text.insert(tk.END, "\n")
        
        # 显示其他属性大类
        for category_name in sorted(attributes_by_category.keys()):
            if category_name not in category_order:
                attrs = attributes_by_category[category_name]
                for attr in attrs:
                    value_str = str(attr.value) if attr.value != "" else ""
                    self.details_text.insert(tk.END, f"{attr.category},{attr.attr_id_or_name},{value_str}\n")
                self.details_text.insert(tk.END, "\n")
        
        self.details_text.config(state="disabled")
    
    def edit_attribute_value(self, category_name: str):
        """编辑属性值"""
        tree = self.attribute_trees[category_name]
        selection = tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = tree.item(item)["values"]
        attr_name = values[0]
        current_value = values[1]
        attr_id = values[2]
        
        # 创建编辑对话框
        dialog = AttributeValueDialog(self.frame, f"编辑 {attr_name}", current_value)
        if dialog.result is not None:
            new_value = dialog.result
            
            # 更新角色属性
            character = self.data_manager.characters[self.current_character_id]
            chinese_category_name = self.get_chinese_category_name(category_name)
            # 确保使用正确的属性标识符
            character.set_attribute_value(chinese_category_name, str(attr_id), new_value)
            
            # 刷新显示
            tree.item(item, values=(attr_name, new_value, attr_id))
            
            # 刷新角色详细信息显示
            self.update_character_details(character)
    
    def edit_relation_value(self):
        """编辑相性值"""
        tree = self.attribute_trees["相性"]
        selection = tree.selection()
        if not selection:
            return
        
        item = selection[0]
        values = tree.item(item)["values"]
        target_char_id = values[0]
        target_name = values[1]
        current_value = values[2]
        
        # 创建编辑对话框
        dialog = AttributeValueDialog(self.frame, f"编辑与 {target_name} 的相性", current_value)
        if dialog.result is not None:
            new_value = dialog.result
            
            # 更新角色相性属性
            character = self.data_manager.characters[self.current_character_id]
            character.set_attribute_value("相性", target_char_id, new_value)
            
            # 刷新显示
            tree.item(item, values=(target_char_id, target_name, new_value))
            
            # 刷新角色详细信息显示
            self.update_character_details(character)
    
    def add_character_attribute(self, category_name: str):
        """为角色添加属性"""
        if self.current_character_id == -1:
            messagebox.showwarning("警告", "请先在左侧角色列表中选择一个角色")
            return
        
        # 显示属性选择对话框
        dialog = AttributeSelectionDialog(self.frame, self.data_manager, category_name)
        if dialog.result:
            attr_id, attr_name, value = dialog.result
            
            # 添加到角色（使用中文类别名）
            character = self.data_manager.characters[self.current_character_id]
            chinese_category_name = self.get_chinese_category_name(category_name)
            character.set_attribute_value(chinese_category_name, attr_id, value)
            
            # 刷新显示
            self.load_character_attributes(character)
    
    def add_relation_attribute(self):
        """添加相性属性"""
        if self.current_character_id == -1:
            messagebox.showwarning("警告", "请先在左侧角色列表中选择一个角色")
            return
        
        # 显示角色选择对话框
        dialog = RelationSelectionDialog(self.frame, self.data_manager, self.current_character_id)
        if dialog.result:
            target_char_id, value = dialog.result
            
            # 添加相性属性
            character = self.data_manager.characters[self.current_character_id]
            character.set_attribute_value("相性", target_char_id, value)
            
            # 刷新显示
            self.load_character_attributes(character)
    
    def delete_character_attribute(self, category_name: str):
        """删除角色属性"""
        if self.current_character_id == -1:
            messagebox.showwarning("警告", "请先在左侧角色列表中选择一个角色")
            return
        
        tree = self.attribute_trees[category_name]
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请选择要删除的属性")
            return
        
        item = selection[0]
        values = tree.item(item)["values"]
        
        if category_name == "相性":
            attr_name = f"与角色{values[0]}的相性"
            attr_id = values[0]
            chinese_category_name = "相性"
        else:
            attr_name = values[0]
            attr_id = values[2]
            chinese_category_name = self.get_chinese_category_name(category_name)
        
        # 确认删除
        if messagebox.askyesno("确认删除", f"确定要删除属性 '{attr_name}' 吗？"):
            character = self.data_manager.characters[self.current_character_id]
            character.remove_attribute(chinese_category_name, attr_id)
            
            # 刷新显示
            self.load_character_attributes(character)
    
    def save_current_character(self):
        """保存当前角色"""
        if self.current_character_id == -1:
            messagebox.showwarning("警告", "请先在左侧角色列表中选择一个角色")
            return
        
        # 更新基本信息
        character = self.data_manager.characters[self.current_character_id]
        character.name = self.char_name_var.get()
        character.nickname = self.char_nickname_var.get()
        
        # 保存到文件
        if self.data_manager.save_character(self.current_character_id):
            messagebox.showinfo("成功", f"角色 '{character.name}' 保存成功")
            # 刷新角色列表
            self.refresh_character_list()
        else:
            messagebox.showerror("错误", "保存失败")
    
    def reload_current_character(self):
        """重新加载当前角色"""
        if self.current_character_id == -1:
            return
        
        if messagebox.askyesno("确认", "重新加载将丢失未保存的修改，是否继续？"):
            # 重新加载角色数据
            character = self.data_manager.characters[self.current_character_id]
            try:
                char_data = self.data_manager.csv_parser.parse_character_file(character.file_path)
                if char_data:
                    # 更新角色数据
                    character.name = char_data['name']
                    character.nickname = char_data['nickname']
                    character.attributes.clear()
                    
                    for attr_data in char_data['attributes']:
                        from ..data_models import CharacterAttribute
                        character.attributes.append(CharacterAttribute(
                            category=attr_data['category'],
                            attr_id_or_name=attr_data['attr_id_or_name'],
                            value=attr_data['value'],
                            original_line=attr_data.get('original_line', '')
                        ))
                    
                    # 刷新界面
                    self.load_character(self.current_character_id)
                    messagebox.showinfo("成功", "角色数据重新加载成功")
            except Exception as e:
                messagebox.showerror("错误", f"重新加载失败：{str(e)}")
    
    def open_batch_editor(self):
        """打开批量编辑对话框"""
        dialog = BatchEditDialog(self.frame, self.data_manager)
        if dialog.result:
            # 刷新当前角色显示
            if self.current_character_id != -1:
                self.load_character(self.current_character_id)
                # 刷新角色详细信息
                self.update_character_details(self.data_manager.characters[self.current_character_id])
                # 刷新所有属性选项卡
                self.load_character_attributes(self.data_manager.characters[self.current_character_id])

# 辅助对话框类

class AttributeValueDialog:
    """属性值编辑对话框"""
    
    def __init__(self, parent, title, current_value):
        self.result = None
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("300x150")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 居中显示
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(main_frame, text="新值:").pack(anchor="w")
        self.value_var = tk.StringVar(value=str(current_value))
        value_entry = ttk.Entry(main_frame, textvariable=self.value_var, width=30)
        value_entry.pack(fill=tk.X, pady=(5, 15))
        value_entry.select_range(0, tk.END)
        value_entry.focus()
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
        
        self.dialog.bind("<Return>", lambda e: self.ok_clicked())
        self.dialog.bind("<Escape>", lambda e: self.cancel_clicked())
        
        self.dialog.wait_window()
    
    def ok_clicked(self):
        """确定按钮点击"""
        value_str = self.value_var.get().strip()
        
        # 尝试转换为适当的类型
        try:
            if '.' in value_str:
                self.result = float(value_str)
            elif value_str.isdigit() or (value_str.startswith('-') and value_str[1:].isdigit()):
                self.result = int(value_str)
            else:
                self.result = value_str
        except ValueError:
            self.result = value_str
        
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()

class AttributeSelectionDialog:
    """属性选择对话框"""
    
    def __init__(self, parent, data_manager, category_name):
        self.result = None
        self.data_manager = data_manager
        self.category_name = category_name
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"添加{data_manager.attribute_categories[category_name].display_name}属性")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        main_frame = ttk.Frame(self.dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 属性选择
        ttk.Label(main_frame, text="选择属性:").pack(anchor="w")
        
        # 属性列表
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        
        self.attr_listbox = tk.Listbox(list_frame)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.attr_listbox.yview)
        self.attr_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.attr_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 填充属性列表
        category = data_manager.attribute_categories[category_name]
        self.attr_data = []
        for attr_id in sorted(category.attributes.keys()):
            attr = category.attributes[attr_id]
            display_text = f"{attr_id}: {attr.name}"
            self.attr_listbox.insert(tk.END, display_text)
            self.attr_data.append((attr_id, attr.name))
        
        # 值输入
        ttk.Label(main_frame, text="属性值:").pack(anchor="w")
        self.value_var = tk.StringVar(value="0")
        ttk.Entry(main_frame, textvariable=self.value_var, width=30).pack(fill=tk.X, pady=(5, 15))
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
        
        self.dialog.wait_window()
    
    def ok_clicked(self):
        """确定按钮点击"""
        selection = self.attr_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请选择一个属性")
            return
        
        attr_id, attr_name = self.attr_data[selection[0]]
        value_str = self.value_var.get().strip()
        
        # 转换值类型
        try:
            if '.' in value_str:
                value = float(value_str)
            elif value_str.isdigit() or (value_str.startswith('-') and value_str[1:].isdigit()):
                value = int(value_str)
            else:
                value = value_str
        except ValueError:
            value = value_str
        
        self.result = (attr_id, attr_name, value)
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()

class RelationSelectionDialog:
    """相性选择对话框"""
    
    def __init__(self, parent, data_manager, current_char_id):
        self.result = None
        self.data_manager = data_manager
        self.current_char_id = current_char_id
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("添加相性属性")
        self.dialog.geometry("400x300")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        main_frame = ttk.Frame(self.dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 目标角色选择
        ttk.Label(main_frame, text="选择目标角色:").pack(anchor="w")
        
        # 角色列表
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        
        self.char_listbox = tk.Listbox(list_frame)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.char_listbox.yview)
        self.char_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.char_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 填充角色列表（排除当前角色）
        self.char_data = []
        for character in data_manager.characters.values():
            if character.id != current_char_id:
                display_text = f"{character.id}: {character.name} ({character.nickname})"
                self.char_listbox.insert(tk.END, display_text)
                self.char_data.append(character.id)
        
        # 相性值输入
        ttk.Label(main_frame, text="相性值:").pack(anchor="w")
        self.value_var = tk.StringVar(value="100")
        ttk.Entry(main_frame, textvariable=self.value_var, width=30).pack(fill=tk.X, pady=(5, 15))
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack()
        
        ttk.Button(button_frame, text="确定", command=self.ok_clicked).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
        
        self.dialog.wait_window()
    
    def ok_clicked(self):
        """确定按钮点击"""
        selection = self.char_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请选择一个目标角色")
            return
        
        target_char_id = self.char_data[selection[0]]
        value_str = self.value_var.get().strip()
        
        # 转换值类型
        try:
            value = int(value_str)
        except ValueError:
            try:
                value = float(value_str)
            except ValueError:
                value = value_str
        
        self.result = (target_char_id, value)
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()

class BatchEditDialog:
    """批量编辑对话框"""
    
    def __init__(self, parent, data_manager):
        self.result = None
        self.data_manager = data_manager
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("批量编辑角色")
        self.dialog.geometry("700x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 主框架
        main_frame = ttk.Frame(self.dialog, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 操作类型选择
        ttk.Label(main_frame, text="选择批量操作:", font=("Microsoft YaHei", 10, "bold")).pack(anchor="w", pady=(0, 10))
        
        self.operation_var = tk.StringVar(value="add_attribute")
        
        ttk.Radiobutton(main_frame, text="为所有角色添加属性", 
                       variable=self.operation_var, value="add_attribute").pack(anchor="w")
        ttk.Radiobutton(main_frame, text="批量修改属性值", 
                       variable=self.operation_var, value="modify_attribute").pack(anchor="w")
        ttk.Radiobutton(main_frame, text="批量删除属性", 
                       variable=self.operation_var, value="delete_attribute").pack(anchor="w")
        
        # 分隔符
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
        
        # 属性选择区域
        self.create_attribute_selection(main_frame)
        
        # 按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=(20, 0))
        
        ttk.Button(button_frame, text="执行", command=self.execute_operation).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="取消", command=self.cancel_clicked).pack(side=tk.LEFT)
        
        self.dialog.wait_window()
    
    def create_attribute_selection(self, parent):
        """创建属性选择区域"""
        # 属性大类选择
        category_frame = ttk.Frame(parent)
        category_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(category_frame, text="属性大类:").pack(side=tk.LEFT)
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(category_frame, textvariable=self.category_var, state="readonly")
        category_combo['values'] = [f"{name} ({cat.display_name})" 
                                   for name, cat in self.data_manager.attribute_categories.items()]
        category_combo.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        category_combo.bind("<<ComboboxSelected>>", self.on_category_changed)
        
        # 具体属性选择
        attr_frame = ttk.Frame(parent)
        attr_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        ttk.Label(attr_frame, text="选择属性:").pack(anchor="w")
        
        list_frame = ttk.Frame(attr_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        self.attr_listbox = tk.Listbox(list_frame)
        attr_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.attr_listbox.yview)
        self.attr_listbox.configure(yscrollcommand=attr_scrollbar.set)
        
        self.attr_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        attr_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 值输入
        value_frame = ttk.Frame(parent)
        value_frame.pack(fill=tk.X)
        
        ttk.Label(value_frame, text="属性值:").pack(side=tk.LEFT)
        self.value_var = tk.StringVar(value="0")
        ttk.Entry(value_frame, textvariable=self.value_var, width=20).pack(side=tk.LEFT, padx=(10, 0))
        
        self.attr_data = []
    
    def get_chinese_category_name(self, english_category_name: str) -> str:
        """将英文属性大类名称转换为中文名称"""
        # 从配置管理器获取显示名称映射
        display_names = self.data_manager.config_manager.get_display_names()
        return display_names.get(english_category_name, english_category_name)
    
    def on_category_changed(self, event):
        """属性大类改变事件"""
        selection = self.category_var.get()
        if not selection:
            return
        
        # 提取属性大类名称
        category_name = selection.split(" (")[0]
        
        # 清空并重新填充属性列表
        self.attr_listbox.delete(0, tk.END)
        self.attr_data.clear()
        
        category = self.data_manager.attribute_categories.get(category_name)
        if category:
            for attr_id in sorted(category.attributes.keys()):
                attr = category.attributes[attr_id]
                display_text = f"{attr_id}: {attr.name}"
                self.attr_listbox.insert(tk.END, display_text)
                self.attr_data.append((category_name, attr_id, attr.name))
    
    def execute_operation(self):
        """执行批量操作"""
        operation = self.operation_var.get()
        
        # 获取选中的属性
        selection = self.attr_listbox.curselection()
        if not selection:
            messagebox.showwarning("警告", "请选择一个属性")
            return
        
        category_name, attr_id, attr_name = self.attr_data[selection[0]]
        
        # 将英文属性大类名称转换为中文名称
        chinese_category_name = self.get_chinese_category_name(category_name)
        
        # 获取属性名称（用于在角色数据中查找）
        category = self.data_manager.attribute_categories.get(category_name)
        if category and attr_id in category.attributes:
            attr_name_for_search = category.attributes[attr_id].name
        else:
            attr_name_for_search = str(attr_id)
        
        # 确认操作
        char_count = len(self.data_manager.characters)
        if operation == "add_attribute":
            message = f"确定要为所有 {char_count} 个角色添加属性 '{attr_name}' 吗？\n\n注意：如果属性已存在，将跳过不修改；如果不存在，将添加新属性。"
        elif operation == "modify_attribute":
            message = f"确定要修改所有角色的属性 '{attr_name}' 的值吗？\n\n注意：只修改已存在的属性。"
        else:  # delete_attribute
            message = f"确定要删除所有角色的属性 '{attr_name}' 吗？"
        
        if not messagebox.askyesno("确认批量操作", message):
            return
        
        # 执行操作
        success_count = 0
        try:
            value_str = self.value_var.get().strip()
            
            # 转换值类型
            if operation != "delete_attribute":
                try:
                    if '.' in value_str:
                        value = float(value_str)
                    elif value_str.isdigit() or (value_str.startswith('-') and value_str[1:].isdigit()):
                        value = int(value_str)
                    else:
                        value = value_str
                except ValueError:
                    value = value_str
            
            for character in self.data_manager.characters.values():
                try:
                    if operation == "add_attribute":
                        # 添加属性：如果已存在则跳过，不存在则添加
                        old_value = character.get_attribute_value(chinese_category_name, attr_name_for_search)
                        if old_value is None:
                            # 属性不存在，添加新属性
                            character.set_attribute_value(chinese_category_name, attr_name_for_search, value)
                            success_count += 1
                        # 如果属性已存在，跳过不修改
                    elif operation == "modify_attribute":
                        # 只修改已存在的属性
                        if character.get_attribute_value(chinese_category_name, attr_name_for_search) is not None:
                            character.set_attribute_value(chinese_category_name, attr_name_for_search, value)
                            success_count += 1
                    else:  # delete_attribute
                        if character.get_attribute_value(chinese_category_name, attr_name_for_search) is not None:
                            character.remove_attribute(chinese_category_name, attr_name_for_search)
                            success_count += 1
                except Exception as e:
                    print(f"处理角色 {character.id} 时出错: {e}")
            
            self.result = True
            total_count = len(self.data_manager.characters)
            if operation == "add_attribute":
                messagebox.showinfo("操作完成", f"批量添加属性完成！\n成功添加 {success_count} 个角色，跳过 {total_count - success_count} 个已存在该属性的角色")
            else:
                messagebox.showinfo("操作完成", f"批量操作完成！\n成功处理 {success_count} 个角色")
            self.dialog.destroy()
            
        except Exception as e:
            messagebox.showerror("错误", f"批量操作失败：{str(e)}")
    
    def cancel_clicked(self):
        """取消按钮点击"""
        self.dialog.destroy()