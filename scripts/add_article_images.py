#!/usr/bin/env python3
"""
智能配图脚本

功能：分析文章内容，智能添加 2-5 张相关配图（16:9 比例）
依赖：本地图片生成后进行智能配图

Usage:
    python add_article_images.py <article_file> [--image-dir <image_directory>]
    python add_article_images.py article.md --image-dir ./images
    python add_article_images.py article.md --style 干货 --auto-generate
"""

import argparse
import os
import sys
import re
import subprocess
import json


def extract_article_metadata(article_content):
    """
    提取文章元数据（标题、风格等）
    
    Args:
        article_content: 文章内容
    
    Returns:
        dict: 元数据 {"title": "", "style": ""}
    """
    lines = article_content.split('\n')
    title = ""
    
    # 提取一级标题
    for line in lines:
        if line.startswith('# '):
            title = line.replace('# ', '').strip()
            break
    
    return {"title": title}


def analyze_article_structure(article_content):
    """
    分析文章结构，确定配图位置（扫描 ## 小标题）
    
    Args:
        article_content: 文章内容（Markdown）
    
    Returns:
        list: 配图位置列表 [(行号, 标题, 上下文, 权重), ...]
    """
    print(f"📊 分析文章结构...")
    
    lines = article_content.split('\n')
    total_lines = len(lines)
    image_positions = []
    
    # 1. 扫描所有 ## 小标题
    for i, line in enumerate(lines):
        if line.startswith('## ') and not line.startswith('### '):
            title = line.replace('## ', '').strip()
            
            # 2. 提取上下文（标题后的内容）
            context_lines = []
            for j in range(i + 1, min(i + 6, total_lines)):
                if lines[j].strip() and not lines[j].startswith('#'):
                    context_lines.append(lines[j].strip())
                if len(context_lines) >= 3:  # 获取3行有效内容
                    break
            
            context = ' '.join(context_lines)[:300]  # 限制上下文长度
            
            # 3. 计算该位置的权重（优先选择内容丰富的章节）
            # 权重因素：
            # - 标题长度适中（4-15字）
            # - 上下文内容丰富
            # - 不在文章开头或结尾
            weight = 1.0
            
            # 标题长度权重
            if 4 <= len(title) <= 15:
                weight += 0.5
            
            # 上下文内容权重
            if len(context) > 100:
                weight += 0.3
            
            # 位置权重（避免太靠前或太靠后）
            position_ratio = i / total_lines
            if 0.2 < position_ratio < 0.8:
                weight += 0.2
            
            image_positions.append((i, title, context, weight))
    
    # 4. 按权重排序，选择最佳位置
    image_positions.sort(key=lambda x: x[3], reverse=True)
    
    # 5. 根据文章长度和章节数量决定配图数量（2-5张）
    article_length = len(article_content)
    section_count = len(image_positions)
    
    if article_length < 1000 or section_count <= 2:
        target_count = 2
    elif article_length < 2000 or section_count <= 3:
        target_count = 3
    elif article_length < 3000 or section_count <= 4:
        target_count = 4
    else:
        target_count = 5
    
    # 限制在可用章节数量内
    target_count = min(target_count, section_count)
    
    # 选择 top N 个位置，并按原始顺序排序（保持文章结构）
    selected_positions = image_positions[:target_count]
    selected_positions.sort(key=lambda x: x[0])  # 按行号排序
    
    print(f"   扫描到 {section_count} 个 ## 小标题")
    print(f"   选择 {target_count} 个最佳配图位置")
    
    return selected_positions


def generate_image_prompt(title, context, article_title=""):
    """
    根据章节标题和上下文生成图片提示词
    
    Args:
        title: 章节标题
        context: 上下文内容
        article_title: 文章总标题
    
    Returns:
        str: 图片生成提示词
    """
    # 智能生成提示词：
    # 1. 主体：章节标题
    # 2. 细节：从上下文提取关键信息
    # 3. 风格：根据内容类型调整
    
    # 提取关键词（简单实现：取前50字）
    key_context = context[:50] if context else ""
    
    # 构建提示词
    if article_title and article_title != title:
        # 包含文章主题的上下文
        prompt = f"{title}，{key_context}"
    else:
        prompt = f"{title}，{key_context}"
    
    # 清理提示词（移除 Markdown 标记）
    prompt = re.sub(r'[*_`#\[\]()]', '', prompt)
    prompt = ' '.join(prompt.split())  # 标准化空格
    
    return prompt


def call_generate_image(prompt, image_path, style="干货", api_key=None):
    """
    调用 generate_image.py 生成图片
    
    Args:
        prompt: 图片提示词
        image_path: 输出路径
        style: 图片风格
        api_key: 豆包 API Key
    
    Returns:
        bool: 是否成功
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    generate_script = os.path.join(script_dir, "generate_image.py")
    
    # 构建命令
    cmd = [
        sys.executable,
        generate_script,
        prompt,
        "--type", "inline",
        "--style", style,
        "--output", image_path
    ]
    
    if api_key:
        cmd.extend(["--api-key", api_key])
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0:
            return True
        else:
            print(f"     ⚠️  生成失败: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"     ⚠️  生成超时")
        return False
    except Exception as e:
        print(f"     ⚠️  调用失败: {e}")
        return False


def insert_images_into_article(article_content, image_infos):
    """
    将图片插入到文章中（在 ## 标题后插入）
    
    Args:
        article_content: 原始文章内容
        image_infos: [(行号, 图片路径, alt文本), ...]
    
    Returns:
        str: 插入图片后的文章内容
    """
    lines = article_content.split('\n')
    
    # 从后往前插入，避免索引偏移
    for position, image_path, alt_text in sorted(image_infos, reverse=True):
        # 在 ## 标题后插入图片（跳过空行）
        insert_pos = position + 1
        
        # 跳过标题后的空行
        while insert_pos < len(lines) and not lines[insert_pos].strip():
            insert_pos += 1
        
        # 插入图片 Markdown（保持适当的空行）
        image_markdown = f"\n![{alt_text}]({image_path})\n"
        lines.insert(insert_pos, image_markdown)
    
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="智能分析文章并添加配图（自动扫描 ## 小标题）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 基础用法（分析文章，但不自动生成图片）
  python add_article_images.py article.md
  
  # 自动生成图片并插入
  python add_article_images.py article.md --auto-generate --style 干货
  
  # 指定图片保存目录
  python add_article_images.py article.md --image-dir ./my_images --auto-generate
  
  # 指定输出文件
  python add_article_images.py article.md --output final_article.md --auto-generate

工作流程:
  1. 扫描文章中的所有 ## 小标题
  2. 分析每个章节的内容和权重
  3. 智能选择 2-5 个最佳配图位置
  4. 根据章节标题和上下文生成图片提示词
  5. 调用 generate_image.py 生成内联图（可选）
  6. 将图片插入到文章相应位置
        """
    )
    
    parser.add_argument(
        "article_file",
        help="文章文件路径（Markdown）"
    )
    parser.add_argument(
        "--image-dir",
        default="./images",
        help="图片保存目录（默认: ./images）"
    )
    parser.add_argument(
        "--output",
        help="输出文件路径（默认: 原文件名_with_images.md）"
    )
    parser.add_argument(
        "--style",
        choices=["干货", "情感", "资讯", "活泼"],
        default="干货",
        help="图片风格（默认: 干货）"
    )
    parser.add_argument(
        "--auto-generate",
        action="store_true",
        help="自动调用 generate_image.py 生成图片"
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        help="豆包 API Key（用于自动生成图片，默认从环境变量读取）"
    )
    parser.add_argument(
        "--max-images",
        type=int,
        default=5,
        help="最大配图数量（默认: 5）"
    )
    
    args = parser.parse_args()
    
    # 检查文章文件
    if not os.path.exists(args.article_file):
        print(f"❌ 错误: 文章文件不存在: {args.article_file}")
        sys.exit(1)
    
    # 读取文章
    try:
        with open(args.article_file, 'r', encoding='utf-8') as f:
            article_content = f.read()
    except Exception as e:
        print(f"❌ 读取文章失败: {e}")
        sys.exit(1)
    
    # 提取文章元数据
    metadata = extract_article_metadata(article_content)
    article_title = metadata.get("title", "")
    
    if article_title:
        print(f"📄 文章标题: {article_title}")
    
    # 创建图片目录
    os.makedirs(args.image_dir, exist_ok=True)
    
    # 分析文章结构
    image_positions = analyze_article_structure(article_content)
    
    if not image_positions:
        print("⚠️  未找到合适的配图位置（没有 ## 小标题）")
        sys.exit(0)
    
    # 限制最大数量
    image_positions = image_positions[:args.max_images]
    
    print(f"\n🎨 准备为 {len(image_positions)} 个位置配图:")
    
    # 生成并插入图片
    image_infos = []
    successful_count = 0
    
    for idx, (position, title, context, weight) in enumerate(image_positions, 1):
        print(f"\n  [{idx}/{len(image_positions)}] {title}")
        print(f"     权重: {weight:.2f}")
        
        # 生成提示词
        prompt = generate_image_prompt(title, context, article_title)
        print(f"     提示词: {prompt[:60]}...")
        
        # 图片文件名
        timestamp = f"{idx:02d}"
        image_filename = f"inline_{timestamp}.jpg"
        image_path = os.path.join(args.image_dir, image_filename)
        
        if args.auto_generate:
            # 自动生成图片
            print(f"     🎨 正在生成图片...")
            
            api_key = args.api_key or os.environ.get('DOUBAO_API_KEY')
            if not api_key:
                print(f"     ⚠️  未配置 API Key，跳过生成")
            else:
                success = call_generate_image(
                    prompt=prompt,
                    image_path=image_path,
                    style=args.style,
                    api_key=api_key
                )
                
                if success:
                    successful_count += 1
                    print(f"     ✅ 生成成功: {image_filename}")
                else:
                    print(f"     ⚠️  生成失败，将跳过此图片")
                    continue
        else:
            # 仅显示命令，不实际生成
            print(f"     💡 建议命令:")
            print(f"        python generate_image.py \"{prompt}\" --type inline --style {args.style} --output {image_path}")
        
        # 相对路径（用于 Markdown）
        relative_path = os.path.join(os.path.basename(args.image_dir), image_filename)
        image_infos.append((position, relative_path, title))
    
    if not image_infos:
        print("\n⚠️  没有可用的图片，未修改文章")
        sys.exit(0)
    
    # 插入图片到文章
    print(f"\n📝 插入图片到文章...")
    article_with_images = insert_images_into_article(article_content, image_infos)
    
    # 确定输出路径
    if args.output:
        output_path = args.output
    else:
        base_name = os.path.splitext(args.article_file)[0]
        output_path = f"{base_name}_with_images.md"
    
    # 保存结果
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(article_with_images)
        
        print(f"\n✅ 配图完成!")
        print(f"   输出文件: {output_path}")
        print(f"   图片数量: {len(image_infos)}")
        
        if args.auto_generate:
            print(f"   成功生成: {successful_count}/{len(image_infos)}")
        
        print(f"\n💡 下一步:")
        if not args.auto_generate:
            print(f"   1. 使用上述命令生成图片")
            print(f"   2. 或重新运行并添加 --auto-generate 参数")
        else:
            print(f"   1. 检查图片大小，必要时运行压缩: python compress_image.py {args.image_dir}/*.jpg --type inline")
            print(f"   2. 转换为微信格式: python format_article.py {output_path}")
        
    except Exception as e:
        print(f"❌ 保存文章失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
