#!/usr/bin/env python3
"""
AI 生成封面图脚本

功能：使用豆包 AI 生图（Seedream4.5）生成微信文章封面图和内联图
依赖：豆包 AI生图 API (Seedream4.5)

Usage:
    # 生成封面图
    python generate_image.py "科技感的人工智能" --type cover --output cover.jpg
    
    # 从文章主题生成封面图
    python generate_image.py --topic "人工智能的发展" --style 干货 --type cover
    
    # 生成内联图
    python generate_image.py "数据可视化图表" --type inline --output inline.jpg
"""

import argparse
import os
import sys
import time
import requests
from datetime import datetime
from config_loader import get_config


# 风格对应的图片风格提示词
STYLE_IMAGE_PROMPTS = {
    "干货": "专业、简洁、现代、商务风格，科技感，蓝色或深色调",
    "情感": "温暖、柔和、有情感共鸣，暖色调，生活化场景",
    "资讯": "清晰、信息化、新闻感，红色或蓝色主色调，专业",
    "活泼": "明亮、色彩丰富、有趣、轻松，多彩，年轻化"
}


def build_image_prompt(topic="", title="", style="干货", image_type="cover"):
    """
    根据主题和风格构建图片生成提示词
    
    Args:
        topic: 文章主题
        title: 文章标题
        style: 写作风格
        image_type: 图片类型（cover/inline）
    
    Returns:
        str: 图片生成提示词
    """
    style_prompt = STYLE_IMAGE_PROMPTS.get(style, STYLE_IMAGE_PROMPTS["干货"])
    
    if topic or title:
        # 基于主题/标题生成
        main_subject = title if title else topic
        if image_type == "cover":
            prompt = f"{main_subject}，{style_prompt}，高质量封面图，16:9比例，适合微信公众号"
        else:
            prompt = f"{main_subject}，{style_prompt}，配图插图，16:9比例，简洁明了"
    else:
        # 直接使用用户提供的提示词
        prompt = f"{style_prompt}，高质量，16:9比例"
    
    return prompt


def generate_image_doubao(prompt, width, height, api_key):
    """
    调用豆包 AI 生图 API (Seedream 系列) - 通过 OpenAI 兼容接口
    
    Args:
        prompt: 图片生成提示词
        width: 图片宽度
        height: 图片高度
        api_key: 豆包 API Key
    
    Returns:
        bytes: 图片二进制数据
    """
    from openai import OpenAI
    
    # 尝试多个模型，按优先级排列
    models_to_try = [
        "doubao-seedream-4-5-251128",
        "doubao-seedream-4-0-250828",
        "doubao-seedream-3-0-t2i-250415",
        "doubao-seedream-5-0-260128",
    ]
    
    print(f"📡 调用豆包 AI 生图 API...")
    print(f"   尺寸: {width}x{height}")
    
    # 使用 OpenAI 兼容接口调用火山方舟
    client = OpenAI(
        api_key=api_key,
        base_url="https://ark.cn-beijing.volces.com/api/v3",
    )
    
    last_error = None
    for model_id in models_to_try:
        try:
            print(f"   尝试模型: {model_id}")
            response = client.images.generate(
                model=model_id,
                prompt=prompt,
                n=1,
                size=f"{width}x{height}",
                response_format="url"
            )
            
            # 获取图片 URL
            if not response.data or len(response.data) == 0:
                raise Exception("API 返回数据为空")
            
            image_url = response.data[0].url
            if not image_url:
                raise Exception("未获取到图片 URL")
            
            print(f"✅ 图片生成成功 (模型: {model_id})")
            print(f"   URL: {image_url}")
            
            # 下载图片
            print(f"📥 下载图片...")
            image_response = requests.get(image_url, timeout=30)
            image_response.raise_for_status()
            
            image_data = image_response.content
            print(f"✅ 下载完成，大小: {len(image_data) / 1024:.2f} KB")
            
            return image_data
            
        except Exception as e:
            error_msg = str(e)
            if "ModelNotOpen" in error_msg or "NotFound" in error_msg:
                print(f"   ⚠️ 模型 {model_id} 未激活，尝试下一个...")
                last_error = e
                continue
            else:
                raise Exception(f"生成图片失败: {error_msg}")
    
    raise Exception(f"所有模型均不可用，请在火山方舟控制台激活 Seedream 模型。最后错误: {last_error}")


def _resize_image_data(image_data, target_width, target_height):
    """
    将图片数据缩放到目标尺寸
    
    Args:
        image_data: 原始图片二进制数据
        target_width: 目标宽度
        target_height: 目标高度
    
    Returns:
        bytes: 缩放后的图片二进制数据
    """
    from PIL import Image
    import io
    
    img = Image.open(io.BytesIO(image_data))
    if img.size != (target_width, target_height):
        print(f"   📐 缩放: {img.size[0]}x{img.size[1]} → {target_width}x{target_height}")
        img = img.resize((target_width, target_height), Image.LANCZOS)
    
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=90, optimize=True)
    return buffer.getvalue()


def generate_cover_image(prompt, topic="", title="", style="干货", api_key=None):
    """
    生成封面图（900x500, < 64KB）
    
    Args:
        prompt: 图片生成提示词（如果为空，则从 topic/title 生成）
        topic: 文章主题
        title: 文章标题
        style: 写作风格
        api_key: 豆包 API Key
    
    Returns:
        bytes: 图片二进制数据
    """
    print(f"🎨 生成封面图...")
    
    # 构建提示词
    if not prompt:
        prompt = build_image_prompt(topic, title, style, "cover")
    else:
        # 添加风格提示
        style_hint = STYLE_IMAGE_PROMPTS.get(style, "")
        prompt = f"{prompt}，{style_hint}，微信公众号封面，16:9"
    
    print(f"   提示词: {prompt}")
    print(f"   目标尺寸: 900x500")
    print(f"   大小限制: < 64KB")
    
    # Seedream 要求最小 3686400 像素，使用 1920x1920 正方形生成后裁剪+缩放
    image_data = generate_image_doubao(prompt, 1920, 1920, api_key)
    
    # 裁剪为 16:9 比例后缩放到目标尺寸
    from PIL import Image
    import io
    img = Image.open(io.BytesIO(image_data))
    # 从中心裁剪 16:9 区域
    w, h = img.size
    target_ratio = 16 / 9
    crop_h = int(w / target_ratio)
    top = (h - crop_h) // 2
    img = img.crop((0, top, w, top + crop_h))
    img = img.resize((900, 500), Image.LANCZOS)
    
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=90, optimize=True)
    image_data = buffer.getvalue()
    print(f"   📏 最终大小: {len(image_data) / 1024:.2f} KB")
    
    return image_data


def generate_inline_image(prompt, topic="", title="", style="干货", api_key=None):
    """
    生成内联图（1200x675, 16:9, 50-90KB）
    
    Args:
        prompt: 图片生成提示词
        topic: 相关主题
        title: 相关标题
        style: 写作风格
        api_key: 豆包 API Key
    
    Returns:
        bytes: 图片二进制数据
    """
    print(f"🎨 生成内联图...")
    
    # 构建提示词
    if not prompt:
        prompt = build_image_prompt(topic, title, style, "inline")
    else:
        # 添加风格提示
        style_hint = STYLE_IMAGE_PROMPTS.get(style, "")
        prompt = f"{prompt}，{style_hint}，文章配图，简洁，16:9"
    
    print(f"   提示词: {prompt}")
    print(f"   目标尺寸: 1200x675")
    print(f"   大小限制: 50-90KB")
    
    # Seedream 要求最小 3686400 像素，使用 1920x1920 正方形生成后裁剪+缩放
    image_data = generate_image_doubao(prompt, 1920, 1920, api_key)
    
    # 裁剪为 16:9 比例后缩放到目标尺寸
    from PIL import Image
    import io
    img = Image.open(io.BytesIO(image_data))
    w, h = img.size
    target_ratio = 16 / 9
    crop_h = int(w / target_ratio)
    top = (h - crop_h) // 2
    img = img.crop((0, top, w, top + crop_h))
    img = img.resize((1200, 675), Image.LANCZOS)
    
    buffer = io.BytesIO()
    img.save(buffer, format='JPEG', quality=90, optimize=True)
    image_data = buffer.getvalue()
    print(f"   📏 最终大小: {len(image_data) / 1024:.2f} KB")
    
    return image_data


def main():
    parser = argparse.ArgumentParser(
        description="使用豆包 AI（Seedream4.5）生成微信文章图片",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 方式1: 直接提供提示词
  python generate_image.py "科技感的AI芯片和数字网络" --type cover
  
  # 方式2: 从文章主题生成（自动构建提示词）
  python generate_image.py --topic "人工智能的发展" --style 干货 --type cover
  
  # 方式3: 从文章标题生成
  python generate_image.py --title "深度解析：AI如何改变世界" --style 资讯 --type cover
  
  # 生成内联图
  python generate_image.py "数据分析可视化图表" --type inline --output inline1.jpg
  
  # 指定输出路径
  python generate_image.py "区块链技术架构" --type cover --output blockchain_cover.jpg

风格说明:
  干货 - 专业、科技感、蓝色或深色调
  情感 - 温暖、柔和、暖色调
  资讯 - 清晰、专业、红蓝色调
  活泼 - 明亮、多彩、年轻化
        """
    )
    
    # 提示词输入方式（三选一）
    prompt_group = parser.add_mutually_exclusive_group()
    prompt_group.add_argument(
        "prompt",
        nargs="?",
        help="图片生成提示词（直接描述想要的图片）"
    )
    prompt_group.add_argument(
        "--topic",
        help="文章主题（自动构建提示词）"
    )
    prompt_group.add_argument(
        "--title",
        help="文章标题（自动构建提示词）"
    )
    
    # 必需参数
    parser.add_argument(
        "--type",
        choices=["cover", "inline"],
        required=True,
        help="图片类型: cover (封面图 900x500) 或 inline (内联图 1200x675)"
    )
    
    # 可选参数
    parser.add_argument(
        "--style",
        choices=["干货", "情感", "资讯", "活泼"],
        default="干货",
        help="写作风格，影响图片风格（默认: 干货）"
    )
    parser.add_argument(
        "--output",
        help="输出文件路径（默认: cover_YYYYMMDD_HHMMSS.jpg 或 inline_YYYYMMDD_HHMMSS.jpg）"
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        help="豆包 API Key（默认从环境变量 DOUBAO_API_KEY 读取）"
    )
    
    args = parser.parse_args()
    
    # 检查是否提供了提示词或主题
    if not args.prompt and not args.topic and not args.title:
        parser.error("必须提供以下之一: 提示词 (prompt), 主题 (--topic), 或标题 (--title)")
    
    # 加载配置
    config = get_config()
    
    # 获取 API Key
    api_key = config.get_doubao_api_key(args.api_key)
    if not api_key:
        print("❌ 错误: 未找到豆包 API Key")
        config.print_config_help("doubao")
        sys.exit(1)
    
    # 生成图片
    try:
        if args.type == "cover":
            image_data = generate_cover_image(
                prompt=args.prompt or "",
                topic=args.topic or "",
                title=args.title or "",
                style=args.style,
                api_key=api_key
            )
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_output = f"cover_{timestamp}.jpg"
        else:
            image_data = generate_inline_image(
                prompt=args.prompt or "",
                topic=args.topic or "",
                title=args.title or "",
                style=args.style,
                api_key=api_key
            )
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_output = f"inline_{timestamp}.jpg"
            
    except Exception as e:
        print(f"\n❌ 生成图片失败: {e}")
        sys.exit(1)
    
    # 确定输出路径
    output_path = args.output or default_output
    
    # 保存图片
    try:
        with open(output_path, 'wb') as f:
            f.write(image_data)
        
        file_size = len(image_data) / 1024
        print(f"\n✅ 图片已保存:")
        print(f"   文件: {output_path}")
        print(f"   大小: {file_size:.2f} KB")
        
        # 检查是否需要压缩
        if args.type == "cover" and file_size > 64:
            print(f"\n⚠️  提示: 封面图超过 64KB，建议运行压缩脚本:")
            print(f"   python compress_images.py {output_path} --type cover")
        elif args.type == "inline" and (file_size < 50 or file_size > 90):
            print(f"\n💡 提示: 内联图大小不在推荐范围 (50-90KB)，可运行压缩脚本:")
            print(f"   python compress_images.py {output_path} --type inline")
            
    except Exception as e:
        print(f"\n❌ 保存图片失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
