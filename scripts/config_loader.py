#!/usr/bin/env python3
"""
配置加载模块

统一管理所有 API 密钥和配置项，支持多种加载方式：
1. 从 config.json 文件加载
2. 从环境变量加载（优先级更高）
3. 从命令行参数传入

优先级: 命令行参数 > 环境变量 > config.json 文件
"""

import os
import json
from pathlib import Path


class Config:
    """配置管理类"""
    
    def __init__(self, config_path=None):
        """
        初始化配置
        
        Args:
            config_path: config.json 文件路径（可选）
        """
        self.config_data = {}
        self._load_config(config_path)
    
    def _load_config(self, config_path=None):
        """
        加载配置文件
        
        Args:
            config_path: 配置文件路径
        """
        # 确定配置文件路径
        if config_path and os.path.exists(config_path):
            config_file = config_path
        else:
            # 默认路径：脚本目录的上级目录下的 config.json
            script_dir = Path(__file__).parent
            config_file = script_dir.parent / 'config.json'
        
        # 加载配置文件
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    self.config_data = json.load(f)
            except json.JSONDecodeError as e:
                print(f"⚠️  警告: config.json 格式错误: {e}")
                self.config_data = {}
            except Exception as e:
                print(f"⚠️  警告: 无法读取 config.json: {e}")
                self.config_data = {}
    
    def get(self, key, default=None, env_var=None, cli_value=None):
        """
        获取配置项（按优先级）
        
        优先级: cli_value > env_var > config_data > default
        
        Args:
            key: 配置项名称
            default: 默认值
            env_var: 环境变量名称
            cli_value: 命令行参数值
        
        Returns:
            配置值
        """
        # 优先级 1: 命令行参数
        if cli_value is not None:
            return cli_value
        
        # 优先级 2: 环境变量
        if env_var:
            env_value = os.environ.get(env_var)
            if env_value:
                return env_value
        
        # 优先级 3: 配置文件
        if key in self.config_data:
            return self.config_data[key]
        
        # 优先级 4: 默认值
        return default
    
    def get_deepseek_api_key(self, cli_value=None):
        """获取 DeepSeek API Key"""
        return self.get(
            'deepseek_api_key',
            default=None,
            env_var='DEEPSEEK_API_KEY',
            cli_value=cli_value
        )
    
    def get_deepseek_model(self, cli_value=None):
        """获取 DeepSeek 模型名称"""
        return self.get(
            'deepseek_model',
            default='deepseek-chat',
            env_var='DEEPSEEK_MODEL',
            cli_value=cli_value
        )
    
    def get_doubao_api_key(self, cli_value=None):
        """获取豆包 API Key"""
        return self.get(
            'doubao_api_key',
            default=None,
            env_var='DOUBAO_API_KEY',
            cli_value=cli_value
        )
    
    def get_wechat_appid(self, cli_value=None):
        """获取微信公众号 AppID"""
        return self.get(
            'appid',
            default=None,
            env_var='WECHAT_APP_ID',
            cli_value=cli_value
        )
    
    def get_wechat_appsecret(self, cli_value=None):
        """获取微信公众号 AppSecret"""
        return self.get(
            'appsecret',
            default=None,
            env_var='WECHAT_APP_SECRET',
            cli_value=cli_value
        )
    
    def validate_deepseek(self):
        """
        验证 DeepSeek 配置是否完整
        
        Returns:
            tuple: (is_valid, error_message)
        """
        api_key = self.get_deepseek_api_key()
        if not api_key:
            return False, "未找到 DeepSeek API Key"
        return True, None
    
    def validate_doubao(self):
        """
        验证豆包配置是否完整
        
        Returns:
            tuple: (is_valid, error_message)
        """
        api_key = self.get_doubao_api_key()
        if not api_key:
            return False, "未找到豆包 API Key"
        return True, None
    
    def validate_wechat(self):
        """
        验证微信公众号配置是否完整
        
        Returns:
            tuple: (is_valid, error_message)
        """
        appid = self.get_wechat_appid()
        appsecret = self.get_wechat_appsecret()
        
        if not appid:
            return False, "未找到微信公众号 AppID"
        if not appsecret:
            return False, "未找到微信公众号 AppSecret"
        
        return True, None
    
    def print_config_help(self, service="all"):
        """
        打印配置帮助信息
        
        Args:
            service: 服务名称 (deepseek/doubao/wechat/all)
        """
        help_text = "\n📋 配置方式说明\n"
        help_text += "=" * 60 + "\n\n"
        
        if service in ["deepseek", "all"]:
            help_text += "【DeepSeek API】\n"
            help_text += "  方式 1: 在 config.json 中配置\n"
            help_text += '    {"deepseek_api_key": "sk-xxxxxxxx"}\n\n'
            help_text += "  方式 2: 设置环境变量\n"
            help_text += "    export DEEPSEEK_API_KEY='sk-xxxxxxxx'\n\n"
            help_text += "  方式 3: 使用命令行参数\n"
            help_text += "    --api-key sk-xxxxxxxx\n\n"
            help_text += "  获取地址: https://platform.deepseek.com/\n\n"
        
        if service in ["doubao", "all"]:
            help_text += "【豆包 AI】\n"
            help_text += "  方式 1: 在 config.json 中配置\n"
            help_text += '    {"doubao_api_key": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}\n\n'
            help_text += "  方式 2: 设置环境变量\n"
            help_text += "    export DOUBAO_API_KEY='xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx'\n\n"
            help_text += "  方式 3: 使用命令行参数\n"
            help_text += "    --api-key xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx\n\n"
            help_text += "  获取地址: https://console.volcengine.com/ark\n\n"
        
        if service in ["wechat", "all"]:
            help_text += "【微信公众号】\n"
            help_text += "  方式 1: 在 config.json 中配置\n"
            help_text += '    {"appid": "wxXXXXXXXX", "appsecret": "xxxxxxxx"}\n\n'
            help_text += "  方式 2: 设置环境变量\n"
            help_text += "    export WECHAT_APP_ID='wxXXXXXXXX'\n"
            help_text += "    export WECHAT_APP_SECRET='xxxxxxxx'\n\n"
            help_text += "  方式 3: 使用命令行参数\n"
            help_text += "    --app-id wxXXXXXXXX --app-secret xxxxxxxx\n\n"
            help_text += "  获取地址: 微信公众平台 → 开发 → 基本配置\n\n"
        
        help_text += "=" * 60 + "\n"
        help_text += "💡 提示: config.json 位于技能根目录，首次使用请复制\n"
        help_text += "   config.json.example 并修改为实际配置。\n"
        
        print(help_text)


# 全局配置实例（单例模式）
_global_config = None


def get_config(config_path=None):
    """
    获取全局配置实例
    
    Args:
        config_path: 配置文件路径（可选）
    
    Returns:
        Config: 配置实例
    """
    global _global_config
    if _global_config is None:
        _global_config = Config(config_path)
    return _global_config


if __name__ == "__main__":
    # 测试配置加载
    config = get_config()
    
    print("测试配置加载：\n")
    
    # 测试 DeepSeek
    print("DeepSeek API Key:", config.get_deepseek_api_key() or "(未配置)")
    print("DeepSeek Model:", config.get_deepseek_model())
    
    # 测试豆包
    print("豆包 API Key:", config.get_doubao_api_key() or "(未配置)")
    
    # 测试微信
    print("微信 AppID:", config.get_wechat_appid() or "(未配置)")
    print("微信 AppSecret:", config.get_wechat_appsecret() or "(未配置)")
    
    print("\n验证结果：\n")
    
    # 验证配置
    is_valid, error = config.validate_deepseek()
    print(f"DeepSeek: {'✅ 已配置' if is_valid else f'❌ {error}'}")
    
    is_valid, error = config.validate_doubao()
    print(f"豆包: {'✅ 已配置' if is_valid else f'❌ {error}'}")
    
    is_valid, error = config.validate_wechat()
    print(f"微信公众号: {'✅ 已配置' if is_valid else f'❌ {error}'}")
