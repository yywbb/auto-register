"""插件注册表 - 管理所有工具插件"""
from typing import Dict, Type, List
from loguru import logger

from .base_registration import BaseRegistration
from .types import ToolType


class PluginRegistry:
    """插件注册表"""
    
    _plugins: Dict[ToolType, Type[BaseRegistration]] = {}
    
    @classmethod
    def register(cls, tool_type: ToolType):
        """装饰器：注册插件"""
        def decorator(plugin_class: Type[BaseRegistration]):
            cls._plugins[tool_type] = plugin_class
            logger.info(f"已注册插件: {tool_type.value} -> {plugin_class.__name__}")
            return plugin_class
        return decorator
    
    @classmethod
    def get(cls, tool_type: ToolType) -> Type[BaseRegistration]:
        """获取插件类"""
        if tool_type not in cls._plugins:
            raise ValueError(f"未找到插件: {tool_type.value}")
        return cls._plugins[tool_type]
    
    @classmethod
    def create(cls, tool_type: ToolType) -> BaseRegistration:
        """创建插件实例"""
        plugin_class = cls.get(tool_type)
        return plugin_class()
    
    @classmethod
    def list_plugins(cls) -> List[ToolType]:
        """列出所有已注册的插件"""
        return list(cls._plugins.keys())
    
    @classmethod
    def get_plugin_info(cls) -> List[dict]:
        """获取所有插件信息"""
        return [
            {
                "type": tool_type.value,
                "name": plugin_class.TOOL_NAME,
                "signup_url": plugin_class.SIGNUP_URL
            }
            for tool_type, plugin_class in cls._plugins.items()
        ]
