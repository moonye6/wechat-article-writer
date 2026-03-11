#!/usr/bin/env python3
"""
图片压缩与优化脚本（微信公众号专用）

这个脚本极其关键！为微信公众号图片提供智能压缩和裁剪：
- 封面图: 900x500 像素, < 64KB（微信硬性要求）
- 内联图: 1200x675 像素 (16:9), 50-90KB（最佳体验）

核心功能：
- 智能裁剪（保留图片中心区域）
- 多级质量压缩（自动寻找最佳质量）
- 批量处理支持
- 保留原图备份

Usage:
    # 压缩封面图
    python compress_images.py cover.jpg --type cover
    
    # 压缩内联图
    python compress_images.py inline.jpg --type inline
    
    # 批量压缩
    python compress_images.py images/*.jpg --type inline
    
    # 自定义参数
    python compress_images.py photo.jpg --width 1200 --height 675 --max-size 80
"""

import argparse
import os
import sys
import glob
from PIL import Image
from pathlib import Path


def smart_crop_to_ratio(img, target_width, target_height):
    """
    智能裁剪图片到目标比例（保留中心区域）
    
    Args:
        img: PIL Image 对象
        target_width: 目标宽度
        target_height: 目标高度
    
    Returns:
        PIL Image: 裁剪后的图片
    """
    # 计算目标比例
    target_ratio = target_width / target_height
    
    # 获取原始尺寸
    original_width, original_height = img.size
    original_ratio = original_width / original_height
    
    # 判断裁剪方向
    if original_ratio > target_ratio:
        # 原图更宽，需要裁剪宽度（保留中心）
        new_width = int(original_height * target_ratio)
        new_height = original_height
        left = (original_width - new_width) // 2
        top = 0
        right = left + new_width
        bottom = original_height
    else:
        # 原图更高，需要裁剪高度（保留中心）
        new_width = original_width
        new_height = int(original_width / target_ratio)
        left = 0
        top = (original_height - new_height) // 2
        right = original_width
        bottom = top + new_height
    
    # 裁剪图片
    cropped_img = img.crop((left, top, right, bottom))
    
    return cropped_img


def compress_image(input_path, output_path, target_width, target_height, max_size_kb, 
                   min_size_kb=None, backup=False):
    """
    压缩并裁剪图片到指定要求
    
    Args:
        input_path: 输入图片路径
        output_path: 输出图片路径
        target_width: 目标宽度（像素）
        target_height: 目标高度（像素）
        max_size_kb: 最大文件大小（KB）
        min_size_kb: 最小文件大小（KB，可选）
        backup: 是否备份原图
    
    Returns:
        dict: 压缩结果信息
    """
    result = {
        "success": False,
        "original_size": 0,
        "final_size": 0,
        "quality": 0,
        "message": ""
    }
    
    try:
        # 1. 打开图片
        print(f"📂 打开图片: {input_path}")
        img = Image.open(input_path)
        
        # 获取原始信息
        original_width, original_height = img.size
        original_file_size = os.path.getsize(input_path) / 1024
        result["original_size"] = original_file_size
        
        print(f"   原始尺寸: {original_width}x{original_height}")
        print(f"   原始大小: {original_file_size:.2f} KB")
        
        # 2. 转换颜色模式为 RGB
        if img.mode in ('RGBA', 'P', 'LA'):
            print(f"   转换模式: {img.mode} → RGB")
            # 创建白色背景
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            # 合并图层
            if img.mode in ('RGBA', 'LA'):
                background.paste(img, mask=img.split()[-1])
            else:
                background.paste(img)
            img = background
        elif img.mode != 'RGB':
            print(f"   转换模式: {img.mode} → RGB")
            img = img.convert('RGB')
        
        # 3. 智能裁剪到目标比例
        target_ratio = target_width / target_height
        original_ratio = original_width / original_height
        
        if abs(original_ratio - target_ratio) > 0.01:  # 比例不匹配
            print(f"   智能裁剪: {original_ratio:.2f} → {target_ratio:.2f} 比例")
            img = smart_crop_to_ratio(img, target_width, target_height)
            crop_width, crop_height = img.size
            print(f"   裁剪后: {crop_width}x{crop_height}")
        
        # 4. 缩放到目标尺寸
        print(f"   缩放至: {target_width}x{target_height}")
        img_resized = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        # 5. 备份原图（如果需要）
        if backup and input_path != output_path:
            backup_path = str(Path(input_path).parent / f"{Path(input_path).stem}_backup{Path(input_path).suffix}")
            if not os.path.exists(backup_path):
                img_original = Image.open(input_path)
                img_original.save(backup_path)
                print(f"   备份原图: {backup_path}")
        
        # 6. 多级质量压缩（自动寻找最佳质量）
        print(f"   压缩目标: ≤ {max_size_kb} KB")
        if min_size_kb:
            print(f"   最佳范围: {min_size_kb}-{max_size_kb} KB")
        
        quality = 95
        max_size_bytes = max_size_kb * 1024
        min_size_bytes = min_size_kb * 1024 if min_size_kb else 0
        best_quality = 95
        best_size = 0
        
        # 尝试不同质量级别
        while quality > 15:
            # 保存临时图片
            img_resized.save(output_path, 'JPEG', quality=quality, optimize=True)
            file_size = os.path.getsize(output_path)
            
            # 检查是否满足要求
            if file_size <= max_size_bytes:
                # 如果有最小值要求，尽量接近最佳范围
                if min_size_bytes > 0 and file_size < min_size_bytes:
                    # 记录但继续尝试更高质量
                    best_quality = quality
                    best_size = file_size
                    quality += 2  # 小幅提升质量
                    if quality > 95:
                        break
                    continue
                else:
                    # 完美符合要求
                    result["success"] = True
                    result["final_size"] = file_size / 1024
                    result["quality"] = quality
                    result["message"] = "压缩成功"
                    
                    print(f"\n✅ 压缩成功!")
                    print(f"   最终尺寸: {target_width}x{target_height}")
                    print(f"   文件大小: {file_size / 1024:.2f} KB")
                    print(f"   压缩质量: {quality}")
                    print(f"   压缩比例: {original_file_size / (file_size / 1024):.2f}x")
                    print(f"   输出路径: {output_path}")
                    
                    return result
            
            # 降低质量继续尝试
            quality -= 5
        
        # 如果找到了接近最佳范围的版本，使用它
        if best_size > 0:
            img_resized.save(output_path, 'JPEG', quality=best_quality, optimize=True)
            result["success"] = True
            result["final_size"] = best_size / 1024
            result["quality"] = best_quality
            result["message"] = "压缩成功（略低于推荐范围）"
            
            print(f"\n✅ 压缩成功（略低于推荐范围）")
            print(f"   最终尺寸: {target_width}x{target_height}")
            print(f"   文件大小: {best_size / 1024:.2f} KB")
            print(f"   压缩质量: {best_quality}")
            print(f"   输出路径: {output_path}")
            
            return result
        
        # 无法达到要求
        file_size = os.path.getsize(output_path)
        result["success"] = False
        result["final_size"] = file_size / 1024
        result["quality"] = quality + 5
        result["message"] = f"无法压缩到 {max_size_kb} KB"
        
        print(f"\n⚠️  警告: 无法压缩到目标大小")
        print(f"   最终大小: {file_size / 1024:.2f} KB (目标: ≤{max_size_kb} KB)")
        print(f"   最低质量: {quality + 5}")
        print(f"   建议: 使用更小的图片或调整参数")
        
        return result
        
    except Exception as e:
        result["message"] = f"压缩失败: {str(e)}"
        print(f"\n❌ 错误: 压缩图片失败")
        print(f"   原因: {e}")
        return result


def batch_compress(file_patterns, image_type, custom_params=None, backup=False):
    """
    批量压缩图片
    
    Args:
        file_patterns: 文件模式列表（支持通配符）
        image_type: 图片类型（cover/inline）
        custom_params: 自定义参数 dict
        backup: 是否备份原图
    
    Returns:
        dict: 批量处理结果统计
    """
    # 收集所有文件
    all_files = []
    for pattern in file_patterns:
        # 展开通配符
        matched = glob.glob(pattern)
        if matched:
            all_files.extend(matched)
        elif os.path.exists(pattern):
            all_files.append(pattern)
    
    # 去重
    all_files = list(set(all_files))
    
    if not all_files:
        print("❌ 错误: 未找到匹配的图片文件")
        return {"total": 0, "success": 0, "failed": 0}
    
    print(f"📦 批量压缩模式")
    print(f"   找到 {len(all_files)} 个文件")
    print()
    
    # 确定参数
    if custom_params:
        width = custom_params["width"]
        height = custom_params["height"]
        max_size = custom_params["max_size"]
        min_size = custom_params.get("min_size")
    elif image_type == "cover":
        width, height, max_size, min_size = 900, 500, 64, None
    else:  # inline
        width, height, max_size, min_size = 1200, 675, 90, 50
    
    # 批量处理
    results = {"total": len(all_files), "success": 0, "failed": 0, "details": []}
    
    for idx, input_file in enumerate(all_files, 1):
        print(f"\n{'='*60}")
        print(f"[{idx}/{len(all_files)}] 处理: {os.path.basename(input_file)}")
        print(f"{'='*60}")
        
        # 确定输出路径
        input_path = Path(input_file)
        output_path = str(input_path.parent / f"{input_path.stem}_compressed.jpg")
        
        # 压缩图片
        result = compress_image(
            input_file, 
            output_path, 
            width, 
            height, 
            max_size,
            min_size,
            backup
        )
        
        if result["success"]:
            results["success"] += 1
        else:
            results["failed"] += 1
        
        results["details"].append({
            "file": input_file,
            "success": result["success"],
            "original_size": result["original_size"],
            "final_size": result["final_size"],
            "message": result["message"]
        })
    
    # 打印汇总
    print(f"\n{'='*60}")
    print(f"📊 批量处理完成!")
    print(f"{'='*60}")
    print(f"   总计: {results['total']} 个文件")
    print(f"   成功: {results['success']} 个")
    print(f"   失败: {results['failed']} 个")
    
    if results['success'] > 0:
        total_original = sum(d["original_size"] for d in results["details"] if d["success"])
        total_final = sum(d["final_size"] for d in results["details"] if d["success"])
        compression_ratio = total_original / total_final if total_final > 0 else 0
        
        print(f"\n   原始总大小: {total_original:.2f} KB")
        print(f"   压缩后总大小: {total_final:.2f} KB")
        print(f"   节省空间: {total_original - total_final:.2f} KB ({(1 - total_final/total_original)*100:.1f}%)")
        print(f"   平均压缩比: {compression_ratio:.2f}x")
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="压缩和优化图片（微信公众号专用）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  # 压缩封面图
  python compress_images.py cover.jpg --type cover
  
  # 压缩内联图
  python compress_images.py inline.jpg --type inline
  
  # 批量压缩（支持通配符）
  python compress_images.py images/*.jpg --type inline
  python compress_images.py *.png --type cover
  
  # 自定义参数
  python compress_images.py photo.jpg --width 1200 --height 675 --max-size 80
  
  # 备份原图
  python compress_images.py cover.jpg --type cover --backup
  
  # 指定输出路径
  python compress_images.py input.jpg --type inline --output result.jpg

图片类型:
  cover  - 封面图: 900x500 像素, < 64KB（微信硬性要求）
  inline - 内联图: 1200x675 像素, 50-90KB（最佳体验）
        """
    )
    
    parser.add_argument(
        "input_paths",
        nargs="+",
        help="输入图片路径（支持通配符，如 *.jpg）"
    )
    parser.add_argument(
        "--type",
        choices=["cover", "inline"],
        help="图片类型: 'cover' (封面) 或 'inline' (内联)"
    )
    parser.add_argument(
        "--width",
        type=int,
        help="自定义目标宽度（像素）"
    )
    parser.add_argument(
        "--height",
        type=int,
        help="自定义目标高度（像素）"
    )
    parser.add_argument(
        "--max-size",
        type=int,
        help="最大文件大小（KB）"
    )
    parser.add_argument(
        "--min-size",
        type=int,
        help="最小文件大小（KB，用于内联图最佳范围）"
    )
    parser.add_argument(
        "--output",
        help="输出路径（仅单文件模式，默认: 原文件名_compressed.jpg）"
    )
    parser.add_argument(
        "--backup",
        action="store_true",
        help="备份原图"
    )
    
    args = parser.parse_args()
    
    # 判断是单文件还是批量模式
    is_batch = len(args.input_paths) > 1 or any('*' in p or '?' in p for p in args.input_paths)
    
    # 验证参数
    if not args.type and not (args.width and args.height and args.max_size):
        print("❌ 错误: 必须指定 --type 或同时指定 --width, --height, --max-size")
        sys.exit(1)
    
    if args.output and is_batch:
        print("❌ 错误: 批量模式不支持 --output 参数")
        sys.exit(1)
    
    # 确定参数
    if args.type == "cover":
        width, height, max_size, min_size = 900, 500, 64, None
    elif args.type == "inline":
        width, height, max_size, min_size = 1200, 675, 90, args.min_size or 50
    else:
        # 自定义参数
        width = args.width
        height = args.height
        max_size = args.max_size
        min_size = args.min_size
    
    # 批量模式
    if is_batch:
        custom_params = None if args.type else {
            "width": width,
            "height": height,
            "max_size": max_size,
            "min_size": min_size
        }
        
        results = batch_compress(
            args.input_paths,
            args.type,
            custom_params,
            args.backup
        )
        
        sys.exit(0 if results["failed"] == 0 else 1)
    
    # 单文件模式
    input_file = args.input_paths[0]
    
    if not os.path.exists(input_file):
        print(f"❌ 错误: 文件不存在: {input_file}")
        sys.exit(1)
    
    # 确定输出路径
    if args.output:
        output_path = args.output
    else:
        input_path = Path(input_file)
        output_path = str(input_path.parent / f"{input_path.stem}_compressed.jpg")
    
    # 压缩图片
    result = compress_image(
        input_file,
        output_path,
        width,
        height,
        max_size,
        min_size,
        args.backup
    )
    
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()
