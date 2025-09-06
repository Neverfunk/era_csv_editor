"""
数据模型定义
定义属性大类、角色、数据管理器等核心数据结构
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import os
from pathlib import Path

@dataclass
class Attribute:
    """单个属性定义"""
    id: int
    name: str
    comment: str = ""
    
    def __str__(self):
        return f"{self.id}: {self.name}"

@dataclass
class AttributeCategory:
    """属性大类"""
    name: str  # 文件名，如 "Talent"
    display_name: str  # 显示名，如 "素質"
    file_path: str  # 文件路径
    attributes: Dict[int, Attribute] = field(default_factory=dict)
    
    def add_attribute(self, attr_id: int, name: str, comment: str = ""):
        """添加属性"""
        self.attributes[attr_id] = Attribute(attr_id, name, comment)
    
    def remove_attribute(self, attr_id: int):
        """删除属性"""
        if attr_id in self.attributes:
            del self.attributes[attr_id]
    
    def get_attribute_name(self, attr_id: int) -> str:
        """根据ID获取属性名"""
        return self.attributes.get(attr_id, Attribute(attr_id, f"未知属性{attr_id}")).name
    
    def get_next_id(self) -> int:
        """获取下一个可用的ID"""
        if not self.attributes:
            return 0
        return max(self.attributes.keys()) + 1

@dataclass
class CharacterAttribute:
    """角色的单个属性值"""
    category: str  # 属性大类名
    attr_id_or_name: str  # 属性ID或名称
    value: Any  # 属性值
    original_line: str = ""  # 原始行内容，用于保持格式

@dataclass
class Character:
    """角色定义"""
    id: int
    name: str
    nickname: str
    file_path: str
    attributes: List[CharacterAttribute] = field(default_factory=list)
    
    def get_attribute_value(self, category: str, attr_id_or_name: str) -> Optional[Any]:
        """获取指定属性的值"""
        for attr in self.attributes:
            if attr.category == category and str(attr.attr_id_or_name) == str(attr_id_or_name):
                return attr.value
        return None
    
    def set_attribute_value(self, category: str, attr_id_or_name: str, value: Any):
        """设置属性值"""
        # 查找现有属性
        for attr in self.attributes:
            if attr.category == category and str(attr.attr_id_or_name) == str(attr_id_or_name):
                attr.value = value
                return
        
        # 如果不存在，添加新属性
        self.attributes.append(CharacterAttribute(category, attr_id_or_name, value))
    
    def remove_attribute(self, category: str, attr_id_or_name: str):
        """删除属性"""
        self.attributes = [attr for attr in self.attributes 
                          if not (attr.category == category and str(attr.attr_id_or_name) == str(attr_id_or_name))]

class DataManager:
    """数据管理器 - 统一管理所有CSV数据"""
    
    def __init__(self, csv_root_path: str, csv_parser, config_manager):
        self.csv_root_path = Path(csv_root_path)
        self.csv_parser = csv_parser
        self.config_manager = config_manager
        
        # 数据存储
        self.attribute_categories: Dict[str, AttributeCategory] = {}
        self.characters: Dict[int, Character] = {}
        
        # 加载数据
        self.load_all_data()
    
    def load_all_data(self):
        """加载所有数据"""
        self.load_attribute_categories()
        self.load_characters()
    
    def load_attribute_categories(self):
        """加载所有属性大类"""
        # 获取所有CSV文件（排除Chara目录）
        csv_files = []
        for file_path in self.csv_root_path.glob("*.csv"):
            if file_path.name not in ["_Rename.csv", "_Replace.csv"]:
                csv_files.append(file_path)
        
        for file_path in csv_files:
            category_name = file_path.stem
            display_name = self.config_manager.get_display_name(category_name)
            
            category = AttributeCategory(
                name=category_name,
                display_name=display_name,
                file_path=str(file_path)
            )
            
            # 解析CSV文件
            try:
                attributes_data = self.csv_parser.parse_attribute_file(str(file_path))
                for attr_data in attributes_data:
                    if len(attr_data) >= 2 and attr_data[0].isdigit():
                        attr_id = int(attr_data[0])
                        attr_name = attr_data[1]
                        comment = attr_data[2] if len(attr_data) > 2 else ""
                        category.add_attribute(attr_id, attr_name, comment)
            except Exception as e:
                print(f"加载属性文件 {file_path} 失败: {e}")
            
            self.attribute_categories[category_name] = category
    
    def load_characters(self):
        """加载所有角色"""
        chara_dir = self.csv_root_path / "Chara"
        if not chara_dir.exists():
            return
        
        for file_path in chara_dir.glob("*.csv"):
            try:
                char_data = self.csv_parser.parse_character_file(str(file_path))
                if char_data:
                    character = Character(
                        id=char_data['id'],
                        name=char_data['name'],
                        nickname=char_data['nickname'],
                        file_path=str(file_path)
                    )
                    
                    # 添加属性
                    for attr_data in char_data['attributes']:
                        character.attributes.append(CharacterAttribute(
                            category=attr_data['category'],
                            attr_id_or_name=attr_data['attr_id_or_name'],
                            value=attr_data['value'],
                            original_line=attr_data.get('original_line', '')
                        ))
                    
                    self.characters[character.id] = character
            except Exception as e:
                print(f"加载角色文件 {file_path} 失败: {e}")
    
    def save_attribute_category(self, category_name: str):
        """保存属性大类到文件"""
        if category_name not in self.attribute_categories:
            return False
        
        category = self.attribute_categories[category_name]
        return self.csv_parser.save_attribute_file(category.file_path, category)
    
    def save_character(self, character_id: int):
        """保存角色到文件"""
        if character_id not in self.characters:
            return False
        
        character = self.characters[character_id]
        return self.csv_parser.save_character_file(character.file_path, character)
    
    def save_all(self):
        """保存所有修改"""
        success_count = 0
        total_count = len(self.attribute_categories) + len(self.characters)
        
        # 保存属性大类
        for category_name in self.attribute_categories:
            if self.save_attribute_category(category_name):
                success_count += 1
        
        # 保存角色
        for character_id in self.characters:
            if self.save_character(character_id):
                success_count += 1
        
        return success_count, total_count
    
    def get_category_list(self) -> List[str]:
        """获取属性大类列表"""
        return list(self.attribute_categories.keys())
    
    def get_character_list(self) -> List[int]:
        """获取角色ID列表"""
        return list(self.characters.keys())
    
    def search_characters_by_name(self, name: str) -> List[Character]:
        """根据名称搜索角色"""
        results = []
        for character in self.characters.values():
            if name.lower() in character.name.lower() or name.lower() in character.nickname.lower():
                results.append(character)
        return results