"""
ERA CSV编辑器 - 主程序入口
支持属性编辑和角色编辑的可视化界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import sys
from pathlib import Path

# 导入自定义模块
from src.data_models import *
from src.csv_parser import CSVParser
from src.config_manager import ConfigManager
from src.attribute_editor import AttributeEditor
from src.character_editor import CharacterEditor
from src.gui.main_window import MainWindow

class ERACSVEditor:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ERA CSV编辑器")
        self.root.geometry("1200x800")
        
        # 设置程序图标（如果有）
        try:
            self.root.iconbitmap("icon.ico")
        except:
            pass
        
        # 初始化组件
        self.config_manager = ConfigManager()
        self.csv_parser = CSVParser()
        self.data_manager = None
        
        # 创建主界面
        self.main_window = MainWindow(self.root, self)
        
        # 检查默认路径
        self.check_default_path()
    
    def check_default_path(self):
        """检查默认的CSV路径是否存在"""
        default_path = "example/CSV"
        if os.path.exists(default_path):
            self.load_data(default_path)
        else:
            self.main_window.show_path_selection()
    
    def load_data(self, csv_path):
        """加载CSV数据"""
        try:
            self.data_manager = DataManager(csv_path, self.csv_parser, self.config_manager)
            self.main_window.data_loaded(self.data_manager)
            messagebox.showinfo("成功", f"数据加载成功！\n路径: {csv_path}")
        except Exception as e:
            messagebox.showerror("错误", f"加载数据失败：{str(e)}")
    
    def run(self):
        """启动程序"""
        self.root.mainloop()

if __name__ == "__main__":
    # 确保src目录存在
    if not os.path.exists("src"):
        os.makedirs("src")
    if not os.path.exists("src/gui"):
        os.makedirs("src/gui")
    
    app = ERACSVEditor()
    app.run()