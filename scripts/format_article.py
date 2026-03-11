#!/usr/bin/env python3
"""
Markdown to WeChat HTML Converter & Image Uploader

Converts Markdown to WeChat-compatible HTML with inline styles and uploads
all local images to WeChat permanent media library.

核心功能：
1. Markdown 转换为微信兼容的 HTML（内联样式）
2. 上传本地图片到微信永久素材库
3. 替换图片 URL 为微信 CDN 地址
4. 生成可直接复制到微信编辑器的 HTML

Usage:
    # 仅转换 HTML（不上传图片）
    python format_article.py article.md
    
    # 转换并上传图片到微信素材库
    python format_article.py article.md --upload
    
    # 指定输出文件
    python format_article.py article.md --output wechat.html --upload
"""

import argparse
import os
import sys
import re
import json
import time
import markdown
import requests
from bs4 import BeautifulSoup
from pathlib import Path
from config_loader import get_config


# WeChat inline styles (优化后的样式)
STYLES = {
    'h1': 'font-size: 26px; font-weight: bold; margin: 24px 0 12px; color: #2c3e50; line-height: 1.4; text-align: center;',
    'h2': 'font-size: 22px; font-weight: bold; margin: 20px 0 10px; color: #2c3e50; line-height: 1.4; padding-left: 10px; border-left: 4px solid #42b983;',
    'h3': 'font-size: 20px; font-weight: bold; margin: 18px 0 8px; color: #34495e; line-height: 1.4;',
    'h4': 'font-size: 18px; font-weight: bold; margin: 16px 0 8px; color: #555; line-height: 1.4;',
    'p': 'font-size: 16px; line-height: 1.8; margin: 12px 0; color: #333; text-align: justify;',
    'blockquote': 'border-left: 4px solid #42b983; padding: 12px 16px; margin: 16px 0; background: #f7f7f7; color: #666; font-style: italic; border-radius: 4px;',
    'code': 'background: #f5f5f5; padding: 3px 8px; border-radius: 4px; font-family: "SFMono-Regular", Consolas, "Liberation Mono", Menlo, Courier, monospace; color: #e74c3c; font-size: 14px;',
    'pre': 'background: #2c3e50; padding: 16px; border-radius: 6px; overflow-x: auto; margin: 16px 0; line-height: 1.5;',
    'pre code': 'background: none; padding: 0; color: #ecf0f1; font-size: 14px; line-height: 1.6;',
    'ul': 'padding-left: 24px; margin: 12px 0; list-style-type: disc;',
    'ol': 'padding-left: 24px; margin: 12px 0;',
    'li': 'font-size: 16px; line-height: 1.8; margin: 6px 0; color: #333;',
    'a': 'color: #42b983; text-decoration: none; border-bottom: 1px solid #42b983;',
    'img': 'max-width: 100%; height: auto; display: block; margin: 20px auto; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);',
    'strong': 'font-weight: bold; color: #2c3e50;',
    'em': 'font-style: italic; color: #555;',
    'hr': 'border: none; border-top: 2px solid #eee; margin: 24px 0;',
    'table': 'border-collapse: collapse; width: 100%; margin: 16px 0; font-size: 15px;',
    'th': 'background: #42b983; color: white; padding: 12px; border: 1px solid #ddd; font-weight: bold; text-align: left;',
    'td': 'padding: 12px; border: 1px solid #ddd; color: #333;',
}


class WeChatImageUploader:
    """微信图片上传器"""
    
    def __init__(self, app_id=None, app_secret=None):
        """
        初始化上传器
        
        Args:
            app_id: 微信公众号 AppID
            app_secret: 微信公众号 AppSecret
        """
        self.app_id = app_id or os.getenv('WECHAT_APP_ID')
        self.app_secret = app_secret or os.getenv('WECHAT_APP_SECRET')
        self.access_token = None
        self.token_expires_at = 0
        
        # Token 缓存文件
        cache_dir = os.path.join(os.path.expanduser('~'), '.wechat_article_writer')
        os.makedirs(cache_dir, exist_ok=True)
        self.token_cache_file = os.path.join(cache_dir, 'access_token.json')
        
        # 上传缓存（避免重复上传）
        self.upload_cache = {}
        self.upload_cache_file = os.path.join(cache_dir, 'image_upload_cache.json')
        self._load_upload_cache()
    
    def _load_upload_cache(self):
        """加载上传缓存"""
        if os.path.exists(self.upload_cache_file):
            try:
                with open(self.upload_cache_file, 'r') as f:
                    self.upload_cache = json.load(f)
            except:
                self.upload_cache = {}
    
    def _save_upload_cache(self):
        """保存上传缓存"""
        try:
            with open(self.upload_cache_file, 'w') as f:
                json.dump(self.upload_cache, f, indent=2)
        except:
            pass
    
    def get_access_token(self):
        """
        获取 access_token（支持缓存）
        
        Returns:
            str: access_token
        """
        # 尝试从缓存加载
        if os.path.exists(self.token_cache_file):
            try:
                with open(self.token_cache_file, 'r') as f:
                    cache_data = json.load(f)
                    if time.time() < cache_data.get('expires_at', 0):
                        self.access_token = cache_data['access_token']
                        self.token_expires_at = cache_data['expires_at']
                        return self.access_token
            except:
                pass
        
        # 缓存失效，重新获取
        if not self.app_id or not self.app_secret:
            raise ValueError("请设置环境变量 WECHAT_APP_ID 和 WECHAT_APP_SECRET")
        
        url = "https://api.weixin.qq.com/cgi-bin/token"
        params = {
            'grant_type': 'client_credential',
            'appid': self.app_id,
            'secret': self.app_secret
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            if 'access_token' in data:
                self.access_token = data['access_token']
                # Token 有效期 7200 秒，提前 10 分钟过期
                self.token_expires_at = time.time() + data['expires_in'] - 600
                
                # 保存到缓存
                cache_data = {
                    'access_token': self.access_token,
                    'expires_at': self.token_expires_at
                }
                with open(self.token_cache_file, 'w') as f:
                    json.dump(cache_data, f)
                
                return self.access_token
            else:
                raise Exception(f"获取 token 失败: {data}")
        except Exception as e:
            raise Exception(f"获取 access_token 失败: {e}")
    
    def upload_image(self, image_path):
        """
        上传图片到微信永久素材库
        
        Args:
            image_path: 图片路径
        
        Returns:
            tuple: (media_id, url)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图片文件不存在: {image_path}")
        
        # 检查缓存（基于文件内容的哈希）
        import hashlib
        with open(image_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        
        if file_hash in self.upload_cache:
            cached = self.upload_cache[file_hash]
            print(f"   📦 使用缓存: {os.path.basename(image_path)} -> {cached['url'][:50]}...")
            return cached['media_id'], cached['url']
        
        # 确保有 access_token
        if not self.access_token:
            self.get_access_token()
        
        print(f"   📤 上传图片: {os.path.basename(image_path)}")
        
        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={self.access_token}&type=image"
        
        try:
            # 判断图片类型
            ext = os.path.splitext(image_path)[1].lower()
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
            }
            mime_type = mime_types.get(ext, 'image/jpeg')
            
            with open(image_path, 'rb') as f:
                files = {'media': (os.path.basename(image_path), f, mime_type)}
                response = requests.post(url, files=files, timeout=30)
                data = response.json()
            
            if 'media_id' in data:
                media_id = data['media_id']
                url = data.get('url', '')
                
                # 保存到缓存
                self.upload_cache[file_hash] = {
                    'media_id': media_id,
                    'url': url,
                    'filename': os.path.basename(image_path),
                    'upload_time': time.time()
                }
                self._save_upload_cache()
                
                print(f"      ✅ 上传成功: {url[:60]}...")
                return media_id, url
            else:
                raise Exception(f"上传失败: {data}")
        except Exception as e:
            raise Exception(f"上传图片失败: {e}")


def convert_markdown_to_html(markdown_text):
    """Convert Markdown to HTML."""
    # Configure markdown extensions
    md = markdown.Markdown(extensions=[
        'extra',      # Tables, fenced code blocks, etc.
        'codehilite', # Syntax highlighting
        'nl2br',      # Newline to <br>
        'sane_lists', # Better list handling
    ])
    
    html = md.convert(markdown_text)
    return html


def apply_inline_styles(html):
    """Apply inline styles to HTML elements."""
    soup = BeautifulSoup(html, 'html.parser')
    
    # Apply styles to each element type
    for tag, style in STYLES.items():
        if ' ' in tag:  # Handle nested selectors like 'pre code'
            parent_tag, child_tag = tag.split()
            for parent in soup.find_all(parent_tag):
                for child in parent.find_all(child_tag):
                    child['style'] = style
        else:
            for element in soup.find_all(tag):
                existing_style = element.get('style', '')
                element['style'] = f"{existing_style} {style}".strip()
    
    # Remove all class attributes (WeChat doesn't support them)
    for element in soup.find_all(class_=True):
        del element['class']
    
    return str(soup)


def process_images(html, base_path=None, upload_to_wechat=False, uploader=None):
    """
    Process image paths in HTML.
    
    Args:
        html: HTML 内容
        base_path: 图片基础路径
        upload_to_wechat: 是否上传到微信素材库
        uploader: WeChatImageUploader 实例
    
    Returns:
        str: 处理后的 HTML 内容
    """
    soup = BeautifulSoup(html, 'html.parser')
    images = soup.find_all('img')
    
    if not images:
        return str(soup)
    
    print(f"\n🖼️  处理文章配图 (共 {len(images)} 张)...")
    
    for idx, img in enumerate(images, 1):
        src = img.get('src', '')
        
        # 跳过已经是网络地址的图片
        if src.startswith(('http://', 'https://', 'data:')):
            print(f"   [{idx}/{len(images)}] 跳过网络图片: {src[:60]}...")
            continue
        
        # 处理本地路径
        if base_path:
            image_path = os.path.abspath(os.path.join(base_path, src))
        else:
            image_path = os.path.abspath(src)
        
        if not os.path.exists(image_path):
            print(f"   ⚠️  [{idx}/{len(images)}] 图片不存在: {src}")
            continue
        
        # 如果需要上传到微信
        if upload_to_wechat and uploader:
            try:
                media_id, wechat_url = uploader.upload_image(image_path)
                img['src'] = wechat_url
                img['data-media-id'] = media_id
            except Exception as e:
                print(f"   ❌ [{idx}/{len(images)}] 上传失败: {src} - {e}")
        else:
            # 不上传，仅转换为绝对路径
            img['src'] = f"file://{image_path}"
            print(f"   [{idx}/{len(images)}] 本地图片: {os.path.basename(image_path)}")
        
        # Add alt text if missing
        if not img.get('alt'):
            img['alt'] = '图片'
    
    return str(soup)


def md_to_wechat_html(md_content, base_dir=None, access_token=None):
    """
    核心转换函数：Markdown -> 微信 HTML
    
    Args:
        md_content: Markdown 内容
        base_dir: 图片基础路径
        access_token: 微信 access_token（如果需要上传图片）
    
    Returns:
        str: 微信兼容的 HTML 内容
    """
    # 1. Markdown -> HTML
    html = convert_markdown_to_html(md_content)
    
    # 2. 应用内联样式
    html = apply_inline_styles(html)
    
    # 3. 处理图片
    upload_to_wechat = bool(access_token)
    uploader = None
    
    if upload_to_wechat:
        uploader = WeChatImageUploader()
        uploader.access_token = access_token
    
    html = process_images(html, base_dir, upload_to_wechat, uploader)
    
    # 4. 包装为微信 section 格式
    wechat_html = f'<section style="padding: 10px 15px; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, \'Helvetica Neue\', Arial, sans-serif;">\n{html}\n</section>'
    
    return wechat_html


def main():
    parser = argparse.ArgumentParser(
        description="Convert Markdown to WeChat-compatible HTML and upload images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 仅转换 HTML（不上传图片）
  python format_article.py article.md
  
  # 转换并上传图片到微信素材库
  python format_article.py article.md --upload
  
  # 指定输出文件
  python format_article.py article.md --output wechat.html --upload
  
Environment Variables:
  WECHAT_APP_ID     - 微信公众号 AppID
  WECHAT_APP_SECRET - 微信公众号 AppSecret
        """
    )
    parser.add_argument("input_file", help="Path to input Markdown file")
    parser.add_argument(
        "--output",
        help="Output HTML file path (default: input_file with _wechat.html extension)"
    )
    parser.add_argument(
        "--upload",
        action="store_true",
        help="Upload images to WeChat permanent media library"
    )
    parser.add_argument(
        "--app-id",
        help="WeChat AppID (or set WECHAT_APP_ID env variable)"
    )
    parser.add_argument(
        "--app-secret",
        help="WeChat AppSecret (or set WECHAT_APP_SECRET env variable)"
    )
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input_file):
        print(f"❌ Error: Input file not found: {args.input_file}")
        sys.exit(1)
    
    # Load config
    config = get_config()
    
    # Read Markdown file
    try:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            markdown_text = f.read()
    except Exception as e:
        print(f"❌ Error reading file: {e}")
        sys.exit(1)
    
    print("=" * 60)
    print("📝 Markdown -> WeChat HTML Converter")
    print("=" * 60)
    
    # Convert to HTML
    print("\n🔄 Converting Markdown to HTML...")
    html = convert_markdown_to_html(markdown_text)
    
    # Apply inline styles
    print("🎨 Applying inline styles...")
    html = apply_inline_styles(html)
    
    # Process images
    base_path = os.path.dirname(os.path.abspath(args.input_file))
    uploader = None
    
    if args.upload:
        print("\n📤 Preparing to upload images to WeChat...")
        
        # Get WeChat credentials
        app_id = config.get_wechat_appid(args.app_id)
        app_secret = config.get_wechat_appsecret(args.app_secret)
        
        if not app_id or not app_secret:
            print("❌ 错误: 未找到微信公众号配置")
            config.print_config_help("wechat")
            sys.exit(1)
        
        try:
            uploader = WeChatImageUploader(
                app_id=app_id,
                app_secret=app_secret
            )
            uploader.get_access_token()
            print("✅ WeChat API connected")
        except Exception as e:
            print(f"❌ Failed to connect to WeChat API: {e}")
            sys.exit(1)
    
    html = process_images(html, base_path, args.upload, uploader)
    
    # Wrap in section tag for WeChat
    wechat_html = f'<section style="padding: 10px 15px; box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, \'Segoe UI\', Roboto, \'Helvetica Neue\', Arial, sans-serif;">\n{html}\n</section>'
    
    # Determine output path
    if args.output:
        output_path = args.output
    else:
        output_path = os.path.splitext(args.input_file)[0] + '_wechat.html'
    
    # Write output
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(wechat_html)
        
        print("\n" + "=" * 60)
        print("✅ Conversion completed successfully!")
        print("=" * 60)
        print(f"📄 Output: {output_path}")
        print(f"📦 File size: {len(wechat_html)} bytes")
        
        if args.upload:
            print("\n✨ Images have been uploaded to WeChat media library")
            print("   You can now paste the HTML directly into WeChat editor")
        else:
            print("\n💡 Tip: Use --upload flag to upload images to WeChat")
        
        print(f"\n📋 Next steps:")
        print(f"   1. Open the output file: {output_path}")
        print(f"   2. Copy the HTML content")
        print(f"   3. Paste into WeChat Official Account editor")
        
    except Exception as e:
        print(f"\n❌ Error writing output file: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
