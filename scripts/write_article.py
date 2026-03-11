#!/usr/bin/env python3
"""
AI 生成文章脚本

功能：使用 DeepSeek API 生成微信公众号文章内容
依赖：DeepSeek API (通过 OpenAI SDK)

Usage:
    python write_article.py "主题" --style 干货 --length 1500
    python write_article.py "人工智能的发展" --style 情感 --keywords "技术,未来,创新" --output ai_article.md
    python write_article.py "区块链技术" --style 资讯 --title-hint "深度解析" --length 2000
"""

import argparse
import os
import sys
import json
from datetime import datetime
from openai import OpenAI
from config_loader import get_config


# 四种写作风格的 Prompt 模板
STYLE_PROMPTS = {
    "干货": """写作风格要求：
- 专业、信息密度高、有实用价值
- 观点明确，逻辑清晰，结构完整
- 包含具体数据、案例或方法论
- 适合专业人士和深度学习者阅读
- 避免空洞的概念堆砌，注重实操性""",
    
    "情感": """写作风格要求：
- 温暖、有共情力、有故事感
- 以个人经历或真实案例引入
- 语言贴近生活，有画面感
- 引发读者情感共鸣
- 结尾升华主题，给人启发或感动""",
    
    "资讯": """写作风格要求：
- 简洁、客观、信息密度高
- 以事实和数据为主，少主观评论
- 结构清晰，要点突出
- 适合快速获取信息
- 关注时效性和准确性""",
    
    "活泼": """写作风格要求：
- 轻松、幽默、接地气
- 使用网络流行语和生动比喻
- 语言口语化，有亲和力
- 适当运用emoji和俏皮话
- 让读者在轻松氛围中获取知识"""
}


def build_prompt(topic, style="干货", keywords="", length=1500, title_hint=""):
    """
    构建文章生成的 Prompt
    
    Args:
        topic: 文章主题
        style: 写作风格（干货/情感/资讯/活泼）
        keywords: 关键词（逗号分隔）
        length: 目标字数
        title_hint: 标题提示
    
    Returns:
        str: 完整的 prompt
    """
    style_prompt = STYLE_PROMPTS.get(style, STYLE_PROMPTS["干货"])
    
    prompt = f"""请你作为一名专业的微信公众号文章写手，撰写一篇关于「{topic}」的文章。

{style_prompt}

## 文章要求

1. **主题**: {topic}
2. **字数**: 约 {length} 字
3. **格式**: Markdown格式"""
    
    if title_hint:
        prompt += f"\n4. **标题提示**: {title_hint}"
    
    if keywords:
        prompt += f"\n5. **关键词**: {keywords}（文章中需要自然融入这些关键词）"
    
    prompt += """

## 文章结构要求

1. **标题**: 吸引眼球，概括主题，建议15字以内
2. **引言**: 快速吸引读者注意力，抛出问题或场景
3. **正文**: 2-4个二级标题，每个部分重点突出
4. **结尾**: 总结升华或给出行动建议

## 输出格式

请直接输出 Markdown 格式的文章内容，包含：
- 一级标题（# 文章标题）
- 二级标题（## 章节标题）
- 正文段落
- 适当使用**加粗**和*斜体*强调重点
- 可以使用列表和引用块

现在开始创作："""
    
    return prompt


def generate_article(topic, style="干货", keywords="", length=1500, title_hint="", api_key=None, model="deepseek-chat"):
    """
    使用 DeepSeek API 生成文章
    
    Args:
        topic: 文章主题
        style: 写作风格
        keywords: 关键词
        length: 目标字数
        title_hint: 标题提示
        api_key: DeepSeek API Key
        model: DeepSeek 模型名称
    
    Returns:
        tuple: (article_content, metadata)
    """
    if not api_key:
        raise ValueError("未提供 DeepSeek API Key")
    
    print(f"🤖 正在使用 DeepSeek API 生成文章...")
    print(f"📝 主题: {topic}")
    print(f"🎨 风格: {style}")
    print(f"📏 目标字数: {length}")
    print(f"🔧 模型: {model}")
    if keywords:
        print(f"🔑 关键词: {keywords}")
    if title_hint:
        print(f"💡 标题提示: {title_hint}")
    
    # 构建 prompt
    prompt = build_prompt(topic, style, keywords, length, title_hint)
    
    # 初始化 OpenAI 客户端（DeepSeek API 兼容 OpenAI 格式）
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )
    
    try:
        # 调用 DeepSeek API
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "你是一位专业的微信公众号文章写手，擅长创作各种风格的优质内容。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=4096,
            temperature=0.7,
            stream=False
        )
        
        # 提取文章内容
        article_content = response.choices[0].message.content.strip()
        
        # 构建元数据
        metadata = {
            "topic": topic,
            "style": style,
            "keywords": keywords,
            "target_length": length,
            "actual_length": len(article_content),
            "title_hint": title_hint,
            "generated_at": datetime.now().isoformat(),
            "model": model,
            "usage": {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens
            }
        }
        
        print(f"\n✅ 文章生成成功！")
        print(f"   实际字数: {metadata['actual_length']} 字符")
        print(f"   Token 使用: {metadata['usage']['total_tokens']} (输入: {metadata['usage']['prompt_tokens']}, 输出: {metadata['usage']['completion_tokens']})")
        
        return article_content, metadata
        
    except Exception as e:
        raise Exception(f"DeepSeek API 调用失败: {str(e)}")


def save_article(article_content, metadata, output_path):
    """
    保存文章和元数据
    
    Args:
        article_content: 文章内容
        metadata: 元数据
        output_path: 输出路径
    """
    # 保存文章内容
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(article_content)
    
    # 保存元数据（JSON格式）
    metadata_path = output_path.replace('.md', '_metadata.json')
    with open(metadata_path, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    print(f"\n📄 文件已保存:")
    print(f"   文章: {output_path}")
    print(f"   元数据: {metadata_path}")


def main():
    parser = argparse.ArgumentParser(
        description="使用 DeepSeek API 生成微信公众号文章",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 基础用法（使用默认干货风格）
  python write_article.py "人工智能的发展"
  
  # 指定风格和字数
  python write_article.py "区块链技术" --style 资讯 --length 2000
  
  # 添加关键词和标题提示
  python write_article.py "远程办公" --style 活泼 --keywords "效率,工具,协作" --title-hint "打工人必看"
  
  # 完整参数示例
  python write_article.py "健康饮食" --style 情感 --keywords "营养,生活" --length 1800 --title-hint "给家人的" --output health.md

风格说明:
  干货 - 专业、信息密度高、有实用价值（默认）
  情感 - 温暖、有共情力、有故事感
  资讯 - 简洁、客观、信息密度高
  活泼 - 轻松、幽默、接地气
        """
    )
    
    parser.add_argument(
        "topic",
        help="文章主题"
    )
    parser.add_argument(
        "--style",
        choices=["干货", "情感", "资讯", "活泼"],
        default="干货",
        help="写作风格（默认: 干货）"
    )
    parser.add_argument(
        "--keywords",
        default="",
        help="关键词，用逗号分隔（例如: 技术,创新,未来）"
    )
    parser.add_argument(
        "--length",
        type=int,
        default=1500,
        help="目标字数（默认: 1500）"
    )
    parser.add_argument(
        "--title-hint",
        dest="title_hint",
        default="",
        help="标题提示（例如: 深度解析, 新手指南）"
    )
    parser.add_argument(
        "--output",
        help="输出文件路径（默认: article_YYYYMMDD_HHMMSS.md）"
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        help="DeepSeek API Key（默认从环境变量 DEEPSEEK_API_KEY 读取）"
    )
    
    args = parser.parse_args()
    
    # 加载配置
    config = get_config()
    
    # 获取 API Key
    api_key = config.get_deepseek_api_key(args.api_key)
    if not api_key:
        print("❌ 错误: 未找到 DeepSeek API Key")
        config.print_config_help("deepseek")
        sys.exit(1)
    
    # 获取模型名称
    model = config.get_deepseek_model()
    
    # 生成文章
    try:
        article_content, metadata = generate_article(
            topic=args.topic,
            style=args.style,
            keywords=args.keywords,
            length=args.length,
            title_hint=args.title_hint,
            api_key=api_key,
            model=model
        )
    except Exception as e:
        print(f"\n❌ 生成文章失败: {e}")
        sys.exit(1)
    
    # 确定输出路径
    if args.output:
        output_path = args.output
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"article_{timestamp}.md"
    
    # 保存文章
    try:
        save_article(article_content, metadata, output_path)
        print(f"\n🎉 完成！现在可以查看文章并继续后续步骤。")
    except Exception as e:
        print(f"\n❌ 保存文章失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
