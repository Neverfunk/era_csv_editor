"""
配置管理器
管理中英文对照表和程序设置
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self._load_default_config()
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return {
            "display_names": {
                # 属性大类的中英文对照
                "Talent": "素質",
                "Base": "基礎",
                "Abl": "能力",
                "Relation": "相性"
            },
            "ui_settings": {
                "window_width": 1200,
                "window_height": 800,
                "font_family": "Microsoft YaHei",
                "font_size": 10,
                "theme": "default"
            },
            "data_settings": {
                "auto_backup": True,
                "backup_count": 5,
                "auto_save": True,
                "encoding": "utf-8"
            },
            "editor_settings": {
                "show_id_column": True,
                "show_comment_column": True,
                "confirm_delete": True,
                "batch_operation_warning": True
            }
        }
    
    def load_config(self):
        """从文件加载配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并配置，保持默认值
                    self._merge_config(self.config, loaded_config)
            except Exception as e:
                print(f"加载配置文件失败: {e}")
    
    def save_config(self) -> bool:
        """保存配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置文件失败: {e}")
            return False
    
    def _merge_config(self, default: Dict, loaded: Dict):
        """递归合并配置"""
        for key, value in loaded.items():
            if key in default:
                if isinstance(default[key], dict) and isinstance(value, dict):
                    self._merge_config(default[key], value)
                else:
                    default[key] = value
            else:
                default[key] = value
    
    def get_display_name(self, category_name: str) -> str:
        """获取属性大类的显示名称"""
        return self.config["display_names"].get(category_name, category_name)
    
    def set_display_name(self, category_name: str, display_name: str):
        """设置属性大类的显示名称"""
        self.config["display_names"][category_name] = display_name
        self.save_config()
    
    def get_display_names(self) -> Dict[str, str]:
        """获取所有显示名称映射"""
        return self.config["display_names"].copy()
    
    def update_display_names(self, new_names: Dict[str, str]):
        """批量更新显示名称"""
        self.config["display_names"].update(new_names)
        self.save_config()
    
    def get_ui_setting(self, key: str, default=None):
        """获取UI设置"""
        return self.config["ui_settings"].get(key, default)
    
    def set_ui_setting(self, key: str, value: Any):
        """设置UI设置"""
        self.config["ui_settings"][key] = value
        self.save_config()
    
    def get_data_setting(self, key: str, default=None):
        """获取数据设置"""
        return self.config["data_settings"].get(key, default)
    
    def set_data_setting(self, key: str, value: Any):
        """设置数据设置"""
        self.config["data_settings"][key] = value
        self.save_config()
    
    def get_editor_setting(self, key: str, default=None):
        """获取编辑器设置"""
        return self.config["editor_settings"].get(key, default)
    
    def set_editor_setting(self, key: str, value: Any):
        """设置编辑器设置"""
        self.config["editor_settings"][key] = value
        self.save_config()
    
    def reset_to_default(self):
        """重置为默认配置"""
        self.config = self._load_default_config()
        self.save_config()
    
    def export_config(self, file_path: str) -> bool:
        """导出配置到指定文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"导出配置失败: {e}")
            return False
    
    def import_config(self, file_path: str) -> bool:
        """从指定文件导入配置"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
            
            # 验证配置格式
            if self._validate_config(imported_config):
                self.config = self._load_default_config()
                self._merge_config(self.config, imported_config)
                self.save_config()
                return True
            else:
                print("配置文件格式无效")
                return False
        except Exception as e:
            print(f"导入配置失败: {e}")
            return False
    
    def _validate_config(self, config: Dict) -> bool:
        """验证配置格式"""
        required_sections = ["display_names", "ui_settings", "data_settings", "editor_settings"]
        for section in required_sections:
            if section not in config:
                return False
            if not isinstance(config[section], dict):
                return False
        return True
    
    def get_all_settings(self) -> Dict[str, Any]:
        """获取所有设置"""
        return self.config.copy()
    
    def create_config_dialog_data(self) -> Dict[str, Any]:
        """创建配置对话框的数据结构"""
        return {
            "属性大类显示名称": {
                "type": "key_value_list",
                "data": self.config["display_names"],
                "description": "设置属性大类的中文显示名称"
            },
            "界面设置": {
                "type": "settings_group",
                "data": {
                    "窗口宽度": {
                        "type": "integer",
                        "value": self.config["ui_settings"]["window_width"],
                        "min": 800,
                        "max": 2000
                    },
                    "窗口高度": {
                        "type": "integer", 
                        "value": self.config["ui_settings"]["window_height"],
                        "min": 600,
                        "max": 1500
                    },
                    "字体": {
                        "type": "string",
                        "value": self.config["ui_settings"]["font_family"]
                    },
                    "字体大小": {
                        "type": "integer",
                        "value": self.config["ui_settings"]["font_size"],
                        "min": 8,
                        "max": 20
                    }
                }
            },
            "编辑器设置": {
                "type": "settings_group",
                "data": {
                    "显示ID列": {
                        "type": "boolean",
                        "value": self.config["editor_settings"]["show_id_column"]
                    },
                    "显示注释列": {
                        "type": "boolean",
                        "value": self.config["editor_settings"]["show_comment_column"]
                    },
                    "删除确认": {
                        "type": "boolean",
                        "value": self.config["editor_settings"]["confirm_delete"]
                    },
                    "批量操作警告": {
                        "type": "boolean",
                        "value": self.config["editor_settings"]["batch_operation_warning"]
                    }
                }
            }
        }