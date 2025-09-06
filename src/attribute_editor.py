"""
属性编辑器（非GUI）
提供属性编辑的业务逻辑
"""

from typing import Dict, List, Optional, Tuple
from .data_models import AttributeCategory, Attribute

class AttributeEditor:
    """属性编辑器业务逻辑类"""
    
    def __init__(self, data_manager):
        self.data_manager = data_manager
    
    def get_categories(self) -> List[str]:
        """获取所有属性大类名称"""
        return list(self.data_manager.attribute_categories.keys())
    
    def get_category_display_name(self, category_name: str) -> str:
        """获取属性大类的显示名称"""
        category = self.data_manager.attribute_categories.get(category_name)
        return category.display_name if category else category_name
    
    def get_attributes(self, category_name: str) -> Dict[int, Attribute]:
        """获取指定大类的所有属性"""
        category = self.data_manager.attribute_categories.get(category_name)
        return category.attributes if category else {}
    
    def add_attribute(self, category_name: str, attr_id: int, name: str, comment: str = "") -> bool:
        """添加属性"""
        category = self.data_manager.attribute_categories.get(category_name)
        if not category:
            return False
        
        # 检查ID是否已存在
        if attr_id in category.attributes:
            return False
        
        category.add_attribute(attr_id, name, comment)
        return True
    
    def update_attribute(self, category_name: str, attr_id: int, name: str, comment: str = "") -> bool:
        """更新属性"""
        category = self.data_manager.attribute_categories.get(category_name)
        if not category:
            return False
        
        category.add_attribute(attr_id, name, comment)  # add_attribute也会更新现有属性
        return True
    
    def delete_attribute(self, category_name: str, attr_id: int) -> bool:
        """删除属性"""
        category = self.data_manager.attribute_categories.get(category_name)
        if not category or attr_id not in category.attributes:
            return False
        
        category.remove_attribute(attr_id)
        return True
    
    def get_next_available_id(self, category_name: str) -> int:
        """获取下一个可用的属性ID"""
        category = self.data_manager.attribute_categories.get(category_name)
        return category.get_next_id() if category else 0
    
    def search_attributes(self, category_name: str, search_term: str) -> Dict[int, Attribute]:
        """在指定大类中搜索属性"""
        attributes = self.get_attributes(category_name)
        if not search_term:
            return attributes
        
        search_term = search_term.lower()
        results = {}
        
        for attr_id, attr in attributes.items():
            if (search_term in attr.name.lower() or 
                search_term in attr.comment.lower() or
                search_term in str(attr_id)):
                results[attr_id] = attr
        
        return results
    
    def get_attribute_usage_count(self, category_name: str, attr_id: int) -> int:
        """获取属性在角色中的使用次数"""
        count = 0
        for character in self.data_manager.characters.values():
            if character.get_attribute_value(category_name, str(attr_id)) is not None:
                count += 1
        return count
    
    def get_category_statistics(self, category_name: str) -> Dict[str, int]:
        """获取属性大类的统计信息"""
        category = self.data_manager.attribute_categories.get(category_name)
        if not category:
            return {}
        
        total_attributes = len(category.attributes)
        used_attributes = 0
        total_usage = 0
        
        for attr_id in category.attributes:
            usage_count = self.get_attribute_usage_count(category_name, attr_id)
            if usage_count > 0:
                used_attributes += 1
                total_usage += usage_count
        
        return {
            "total_attributes": total_attributes,
            "used_attributes": used_attributes,
            "unused_attributes": total_attributes - used_attributes,
            "total_usage": total_usage,
            "average_usage": total_usage / used_attributes if used_attributes > 0 else 0
        }
    
    def validate_attribute_data(self, category_name: str, attr_id: int, name: str) -> List[str]:
        """验证属性数据，返回错误信息列表"""
        errors = []
        
        # 检查属性名是否为空
        if not name or not name.strip():
            errors.append("属性名不能为空")
        
        # 检查ID是否为正数
        if attr_id < 0:
            errors.append("属性ID必须为非负数")
        
        # 检查属性名是否重复（不同ID但相同名称）
        category = self.data_manager.attribute_categories.get(category_name)
        if category:
            for existing_id, existing_attr in category.attributes.items():
                if existing_id != attr_id and existing_attr.name == name.strip():
                    errors.append(f"属性名'{name}'已被ID {existing_id}使用")
                    break
        
        return errors
    
    def export_category_to_dict(self, category_name: str) -> Optional[Dict]:
        """将属性大类导出为字典格式"""
        category = self.data_manager.attribute_categories.get(category_name)
        if not category:
            return None
        
        return {
            "name": category.name,
            "display_name": category.display_name,
            "attributes": {
                str(attr_id): {
                    "name": attr.name,
                    "comment": attr.comment
                }
                for attr_id, attr in category.attributes.items()
            }
        }
    
    def import_category_from_dict(self, category_name: str, data: Dict) -> bool:
        """从字典格式导入属性大类"""
        try:
            category = self.data_manager.attribute_categories.get(category_name)
            if not category:
                return False
            
            # 清空现有属性
            category.attributes.clear()
            
            # 导入属性
            for attr_id_str, attr_data in data.get("attributes", {}).items():
                attr_id = int(attr_id_str)
                name = attr_data.get("name", "")
                comment = attr_data.get("comment", "")
                category.add_attribute(attr_id, name, comment)
            
            return True
        except Exception as e:
            print(f"导入属性大类失败: {e}")
            return False