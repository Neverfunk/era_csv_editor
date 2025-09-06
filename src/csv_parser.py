"""
CSV解析器
处理ERA格式的CSV文件，支持分号注释
"""

import csv
import os
from typing import List, Dict, Any, Optional
from pathlib import Path

class CSVParser:
    """CSV文件解析器"""
    
    def __init__(self):
        self.encoding = 'utf-8'
    
    def _remove_comment(self, line: str) -> str:
        """移除行中的分号注释"""
        if ';' in line:
            return line.split(';')[0]
        return line
    
    def _parse_csv_line(self, line: str) -> List[str]:
        """解析CSV行，处理逗号分隔"""
        line = self._remove_comment(line.strip())
        if not line:
            return []
        
        # 简单的CSV解析，处理逗号分隔
        parts = line.split(',')
        return [part.strip() for part in parts]
    
    def parse_attribute_file(self, file_path: str) -> List[List[str]]:
        """解析属性文件（如Talent.csv, Base.csv等）"""
        attributes = []
        
        try:
            with open(file_path, 'r', encoding=self.encoding) as f:
                for line_num, line in enumerate(f, 1):
                    parts = self._parse_csv_line(line)
                    if parts and len(parts) >= 2:
                        # 确保第一部分是数字ID
                        try:
                            int(parts[0])
                            attributes.append(parts)
                        except ValueError:
                            # 跳过非数字ID的行
                            continue
        except FileNotFoundError:
            print(f"文件不存在: {file_path}")
        except Exception as e:
            print(f"解析文件 {file_path} 时出错: {e}")
        
        return attributes
    
    def parse_character_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """解析角色文件"""
        try:
            with open(file_path, 'r', encoding=self.encoding) as f:
                lines = f.readlines()
            
            character_data = {
                'id': 0,
                'name': '',
                'nickname': '',
                'attributes': []
            }
            
            # 解析前三行的基本信息
            for i, line in enumerate(lines[:3]):
                # 移除BOM字符
                line = line.lstrip('\ufeff')
                parts = self._parse_csv_line(line)
                if len(parts) >= 2:
                    if parts[0] == '番号':
                        try:
                            character_data['id'] = int(parts[1])
                        except ValueError:
                            character_data['id'] = 0
                    elif parts[0] == '名前':
                        character_data['name'] = parts[1]
                    elif parts[0] == '呼び名':
                        character_data['nickname'] = parts[1]
            
            # 解析属性行
            for line_num, line in enumerate(lines[3:], 4):
                parts = self._parse_csv_line(line)
                if len(parts) >= 2:  # 至少需要类别和属性名
                    category = parts[0]
                    attr_id_or_name = parts[1]
                    value = parts[2] if len(parts) > 2 else ""  # 如果没有值，使用空字符串
                    
                    # 尝试转换值为适当的类型
                    if value:  # 只有当值不为空时才尝试转换
                        try:
                            # 尝试转换为整数
                            if '.' not in value:
                                value = int(value)
                            else:
                                value = float(value)
                        except ValueError:
                            # 保持为字符串
                            pass
                    
                    character_data['attributes'].append({
                        'category': category,
                        'attr_id_or_name': attr_id_or_name,
                        'value': value,
                        'original_line': line.strip()
                    })
            
            return character_data
        
        except Exception as e:
            print(f"解析角色文件 {file_path} 时出错: {e}")
            return None
    
    def save_attribute_file(self, file_path: str, category) -> bool:
        """保存属性文件"""
        try:
            # 创建备份
            self._create_backup(file_path)
            
            with open(file_path, 'w', encoding=self.encoding, newline='') as f:
                # 写入属性
                for attr_id in sorted(category.attributes.keys()):
                    attr = category.attributes[attr_id]
                    line = f"{attr_id},{attr.name},"
                    if attr.comment:
                        line += f";{attr.comment}"
                    f.write(line + '\n')
            
            return True
        except Exception as e:
            print(f"保存属性文件 {file_path} 时出错: {e}")
            return False
    
    def save_character_file(self, file_path: str, character) -> bool:
        """保存角色文件"""
        try:
            # 创建备份
            self._create_backup(file_path)
            
            with open(file_path, 'w', encoding=self.encoding, newline='') as f:
                # 写入基本信息
                f.write(f"番号,{character.id}\n")
                f.write(f"名前,{character.name}\n")
                f.write(f"呼び名,{character.nickname}\n")
                f.write("\n")
                
                # 按类别分组写入属性
                categories = {}
                for attr in character.attributes:
                    if attr.category not in categories:
                        categories[attr.category] = []
                    categories[attr.category].append(attr)
                
                # 按预定义顺序写入属性类别
                category_order = ['CSTR', '基礎', '素質', '能力', '相性']
                written_categories = set()
                
                for category_name in category_order:
                    if category_name in categories:
                        for attr in categories[category_name]:
                            f.write(f"{attr.category},{attr.attr_id_or_name},{attr.value}\n")
                        f.write("\n")
                        written_categories.add(category_name)
                
                # 写入其他未预定义的类别
                for category_name, attrs in categories.items():
                    if category_name not in written_categories:
                        for attr in attrs:
                            f.write(f"{attr.category},{attr.attr_id_or_name},{attr.value}\n")
                        f.write("\n")
            
            return True
        except Exception as e:
            print(f"保存角色文件 {file_path} 时出错: {e}")
            return False
    
    def _create_backup(self, file_path: str):
        """创建文件备份"""
        try:
            if os.path.exists(file_path):
                backup_path = f"{file_path}.backup"
                with open(file_path, 'r', encoding=self.encoding) as src:
                    with open(backup_path, 'w', encoding=self.encoding) as dst:
                        dst.write(src.read())
        except Exception as e:
            print(f"创建备份文件失败: {e}")
    
    def get_csv_files(self, directory: str) -> List[str]:
        """获取目录下所有CSV文件"""
        csv_files = []
        try:
            for file_path in Path(directory).glob("*.csv"):
                if file_path.name not in ["_Rename.csv", "_Replace.csv"]:
                    csv_files.append(str(file_path))
        except Exception as e:
            print(f"获取CSV文件列表时出错: {e}")
        
        return csv_files
    
    def validate_csv_format(self, file_path: str) -> List[str]:
        """验证CSV文件格式，返回错误信息列表"""
        errors = []
        
        try:
            with open(file_path, 'r', encoding=self.encoding) as f:
                for line_num, line in enumerate(f, 1):
                    parts = self._parse_csv_line(line)
                    if parts:
                        # 检查基本格式
                        if len(parts) < 2:
                            errors.append(f"行 {line_num}: 格式错误，至少需要2列")
                        elif not parts[0].strip():
                            errors.append(f"行 {line_num}: 第一列不能为空")
        except Exception as e:
            errors.append(f"读取文件时出错: {e}")
        
        return errors