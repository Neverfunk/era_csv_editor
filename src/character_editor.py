"""
角色编辑器（非GUI）
提供角色编辑的业务逻辑
"""

from typing import Dict, List, Optional, Tuple, Any
from .data_models import Character, CharacterAttribute

class CharacterEditor:
    """角色编辑器业务逻辑类"""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def get_characters(self) -> Dict[int, Character]:
        """获取所有角色"""
        return self.data_manager.characters
    
    def get_character(self, character_id: int) -> Optional[Character]:
        """获取指定角色"""
        return self.data_manager.characters.get(character_id)
    
    def update_character_basic_info(self, character_id: int, name: str, nickname: str) -> bool:
        """更新角色基本信息"""
        character = self.get_character(character_id)
        if not character:
            return False
        
        character.name = name
        character.nickname = nickname
        return True
    
    def get_character_attributes_by_category(self, character_id: int) -> Dict[str, List[CharacterAttribute]]:
        """按属性大类分组获取角色属性"""
        character = self.get_character(character_id)
        if not character:
            return {}
        
        attributes_by_category = {}
        for attr in character.attributes:
            if attr.category not in attributes_by_category:
                attributes_by_category[attr.category] = []
            attributes_by_category[attr.category].append(attr)
        
        return attributes_by_category
    
    def add_character_attribute(self, character_id: int, category: str, attr_id_or_name: str, value: Any) -> bool:
        """为角色添加属性"""
        character = self.get_character(character_id)
        if not character:
            return False
        
        character.set_attribute_value(category, attr_id_or_name, value)
        return True
    
    def update_character_attribute(self, character_id: int, category: str, attr_id_or_name: str, value: Any) -> bool:
        """更新角色属性值"""
        character = self.get_character(character_id)
        if not character:
            return False
        
        character.set_attribute_value(category, attr_id_or_name, value)
        return True
    
    def remove_character_attribute(self, character_id: int, category: str, attr_id_or_name: str) -> bool:
        """删除角色属性"""
        character = self.get_character(character_id)
        if not character:
            return False
        
        character.remove_attribute(category, attr_id_or_name)
        return True
    
    def get_character_attribute_value(self, character_id: int, category: str, attr_id_or_name: str) -> Optional[Any]:
        """获取角色属性值"""
        character = self.get_character(character_id)
        if not character:
            return None
        
        return character.get_attribute_value(category, attr_id_or_name)
    
    def search_characters(self, search_term: str) -> List[Character]:
        """搜索角色"""
        if not search_term:
            return list(self.data_manager.characters.values())
        
        search_term = search_term.lower()
        results = []
        
        for character in self.data_manager.characters.values():
            if (search_term in character.name.lower() or
                search_term in character.nickname.lower() or
                search_term in str(character.id)):
                results.append(character)
        
        return results
    
    def get_character_statistics(self, character_id: int) -> Dict[str, Any]:
        """获取角色统计信息"""
        character = self.get_character(character_id)
        if not character:
            return {}
        
        # 按属性大类统计
        category_stats = {}
        for attr in character.attributes:
            if attr.category not in category_stats:
                category_stats[attr.category] = 0
            category_stats[attr.category] += 1
        
        return {
            "character_id": character.id,
            "name": character.name,
            "nickname": character.nickname,
            "total_attributes": len(character.attributes),
            "category_stats": category_stats,
            "file_path": character.file_path
        }
    
    def batch_add_attribute(self, category: str, attr_id_or_name: str, value: Any, 
                           character_ids: List[int] = None) -> Tuple[int, int]:
        """批量为角色添加属性"""
        if character_ids is None:
            character_ids = list(self.data_manager.characters.keys())
        
        success_count = 0
        total_count = len(character_ids)
        
        for char_id in character_ids:
            if self.add_character_attribute(char_id, category, attr_id_or_name, value):
                success_count += 1
        
        return success_count, total_count
    
    def batch_update_attribute(self, category: str, attr_id_or_name: str, value: Any,
                              character_ids: List[int] = None, only_existing: bool = True) -> Tuple[int, int]:
        """批量更新角色属性值"""
        if character_ids is None:
            character_ids = list(self.data_manager.characters.keys())
        
        success_count = 0
        total_count = 0
        
        for char_id in character_ids:
            character = self.get_character(char_id)
            if not character:
                continue
            
            # 如果只更新现有属性，检查属性是否存在
            if only_existing:
                if character.get_attribute_value(category, attr_id_or_name) is None:
                    continue
            
            total_count += 1
            if self.update_character_attribute(char_id, category, attr_id_or_name, value):
                success_count += 1
        
        return success_count, total_count
    
    def batch_remove_attribute(self, category: str, attr_id_or_name: str,
                              character_ids: List[int] = None) -> Tuple[int, int]:
        """批量删除角色属性"""
        if character_ids is None:
            character_ids = list(self.data_manager.characters.keys())
        
        success_count = 0
        total_count = 0
        
        for char_id in character_ids:
            character = self.get_character(char_id)
            if not character:
                continue
            
            # 检查属性是否存在
            if character.get_attribute_value(category, attr_id_or_name) is None:
                continue
            
            total_count += 1
            if self.remove_character_attribute(char_id, category, attr_id_or_name):
                success_count += 1
        
        return success_count, total_count
    
    def validate_character_data(self, character_id: int, name: str, nickname: str) -> List[str]:
        """验证角色数据，返回错误信息列表"""
        errors = []
        
        # 检查名称是否为空
        if not name or not name.strip():
            errors.append("角色名前不能为空")
        
        if not nickname or not nickname.strip():
            errors.append("角色呼び名不能为空")
        
        # 检查角色ID是否重复
        existing_char = self.get_character(character_id)
        for char_id, character in self.data_manager.characters.items():
            if char_id != character_id and character.name == name.strip():
                errors.append(f"角色名'{name}'已被ID {char_id}使用")
                break
        
        return errors
    
    def get_relation_attributes(self, character_id: int) -> List[Tuple[int, str, Any]]:
        """获取角色的相性属性"""
        character = self.get_character(character_id)
        if not character:
            return []
        
        relations = []
        for attr in character.attributes:
            if attr.category == "相性":
                target_char_id = int(attr.attr_id_or_name)
                target_char = self.get_character(target_char_id)
                target_name = target_char.name if target_char else f"未知角色({target_char_id})"
                relations.append((target_char_id, target_name, attr.value))
        
        return relations
    
    def set_relation_attribute(self, character_id: int, target_char_id: int, value: Any) -> bool:
        """设置角色相性属性"""
        return self.add_character_attribute(character_id, "相性", str(target_char_id), value)
    
    def get_characters_using_attribute(self, category: str, attr_id_or_name: str) -> List[Character]:
        """获取使用指定属性的所有角色"""
        using_characters = []
        
        for character in self.data_manager.characters.values():
            if character.get_attribute_value(category, attr_id_or_name) is not None:
                using_characters.append(character)
        
        return using_characters
    
    def export_character_to_dict(self, character_id: int) -> Optional[Dict]:
        """将角色导出为字典格式"""
        character = self.get_character(character_id)
        if not character:
            return None
        
        attributes_dict = {}
        for attr in character.attributes:
            if attr.category not in attributes_dict:
                attributes_dict[attr.category] = {}
            attributes_dict[attr.category][str(attr.attr_id_or_name)] = attr.value
        
        return {
            "id": character.id,
            "name": character.name,
            "nickname": character.nickname,
            "attributes": attributes_dict
        }
    
    def import_character_from_dict(self, character_id: int, data: Dict) -> bool:
        """从字典格式导入角色数据"""
        try:
            character = self.get_character(character_id)
            if not character:
                return False
            
            # 更新基本信息
            character.name = data.get("name", character.name)
            character.nickname = data.get("nickname", character.nickname)
            
            # 清空现有属性
            character.attributes.clear()
            
            # 导入属性
            for category, attrs in data.get("attributes", {}).items():
                for attr_id_or_name, value in attrs.items():
                    character.attributes.append(CharacterAttribute(
                        category=category,
                        attr_id_or_name=attr_id_or_name,
                        value=value
                    ))
            
            return True
        except Exception as e:
            print(f"导入角色数据失败: {e}")
            return False
    
    def copy_character_attributes(self, source_id: int, target_id: int, 
                                 categories: List[str] = None) -> bool:
        """复制角色属性到另一个角色"""
        source_char = self.get_character(source_id)
        target_char = self.get_character(target_id)
        
        if not source_char or not target_char:
            return False
        
        try:
            for attr in source_char.attributes:
                # 如果指定了属性大类过滤，则只复制指定大类的属性
                if categories and attr.category not in categories:
                    continue
                
                target_char.set_attribute_value(attr.category, attr.attr_id_or_name, attr.value)
            
            return True
        except Exception as e:
            print(f"复制角色属性失败: {e}")
            return False