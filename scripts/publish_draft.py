#!/usr/bin/env python3
"""
微信公众号草稿发布脚本

功能：将文章和图片推送到微信公众号草稿箱
核心流程：
  1. 获取 access_token（带缓存）
  2. 上传封面图到永久素材库
  3. 处理文章内图片（可选）
  4. 创建草稿并返回 media_id

Usage:
    # 基础用法
    python publish_draft.py article_wechat.html cover.jpg --title "文章标题"
    
    # 完整参数
    python publish_draft.py article_wechat.html cover.jpg \
      --title "人工智能发展" \
      --author "技术观察" \
      --digest "深度解析AI技术趋势" \
      --process-images
    
    # 使用环境变量
    export WECHAT_APP_ID="wxXXXXXXXXXXXXXXXX"
    export WECHAT_APP_SECRET="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
    python publish_draft.py article.html cover.jpg --title "标题"
"""

import argparse
import os
import sys
import json
import time
import hashlib
import requests
from pathlib import Path
from bs4 import BeautifulSoup
from config_loader import get_config


class WeChatAPI:
    """微信公众号 API 封装"""
    
    def __init__(self, app_id, app_secret):
        """
        初始化微信 API
        
        Args:
            app_id: 微信公众号 AppID
            app_secret: 微信公众号 AppSecret
        """
        self.app_id = app_id
        self.app_secret = app_secret
        self.access_token = None
        self.token_expires_at = 0
        
        # Token 缓存文件
        cache_dir = os.path.join(os.path.expanduser('~'), '.wechat_article_writer')
        os.makedirs(cache_dir, exist_ok=True)
        self.token_cache_file = os.path.join(cache_dir, 'access_token.json')
        
        # 图片上传缓存
        self.upload_cache = {}
        self.upload_cache_file = os.path.join(cache_dir, 'image_upload_cache.json')
        self._load_upload_cache()
    
    def _load_upload_cache(self):
        """加载图片上传缓存"""
        if os.path.exists(self.upload_cache_file):
            try:
                with open(self.upload_cache_file, 'r') as f:
                    self.upload_cache = json.load(f)
            except:
                self.upload_cache = {}
    
    def _save_upload_cache(self):
        """保存图片上传缓存"""
        try:
            with open(self.upload_cache_file, 'w') as f:
                json.dump(self.upload_cache, f, indent=2)
        except:
            pass
    
    def get_access_token(self, force_refresh=False):
        """
        获取 access_token（支持缓存）
        
        Args:
            force_refresh: 强制刷新 token
        
        Returns:
            str: access_token
        """
        # 尝试从缓存加载
        if not force_refresh and os.path.exists(self.token_cache_file):
            try:
                with open(self.token_cache_file, 'r') as f:
                    cache_data = json.load(f)
                    if time.time() < cache_data.get('expires_at', 0):
                        self.access_token = cache_data['access_token']
                        self.token_expires_at = cache_data['expires_at']
                        print("📦 使用缓存的 access_token")
                        return self.access_token
            except:
                pass
        
        # 缓存失效，重新获取
        print("🔑 获取 access_token...")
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
                
                print("   ✅ access_token 获取成功")
                return self.access_token
            else:
                error_msg = data.get('errmsg', '未知错误')
                raise Exception(f"获取 token 失败: {error_msg} (errcode: {data.get('errcode')})")
        except requests.exceptions.RequestException as e:
            raise Exception(f"API 请求失败: {e}")
    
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
        with open(image_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        
        if file_hash in self.upload_cache:
            cached = self.upload_cache[file_hash]
            print(f"   📦 使用缓存: {os.path.basename(image_path)}")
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
                image_url = data.get('url', '')
                
                # 保存到缓存
                self.upload_cache[file_hash] = {
                    'media_id': media_id,
                    'url': image_url,
                    'filename': os.path.basename(image_path),
                    'upload_time': time.time()
                }
                self._save_upload_cache()
                
                print(f"      ✅ 上传成功: {media_id}")
                return media_id, image_url
            else:
                error_msg = data.get('errmsg', '未知错误')
                raise Exception(f"上传失败: {error_msg} (errcode: {data.get('errcode')})")
        except requests.exceptions.RequestException as e:
            raise Exception(f"上传图片失败: {e}")
    
    def create_draft(self, title, content, thumb_media_id, author='', digest='', 
                     content_source_url='', need_open_comment=0, only_fans_can_comment=0):
        """
        创建草稿
        
        Args:
            title: 文章标题
            content: HTML 内容
            thumb_media_id: 封面图 media_id
            author: 作者
            digest: 摘要（不超过 120 字）
            content_source_url: 原文链接
            need_open_comment: 是否打开评论（0/1）
            only_fans_can_comment: 是否仅粉丝可评论（0/1）
        
        Returns:
            dict: API 响应
        """
        # 确保有 access_token
        if not self.access_token:
            self.get_access_token()
        
        print(f"\n📝 创建草稿: {title}")
        
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={self.access_token}"
        
        # 构建文章数据
        article_data = {
            "articles": [{
                "title": title,
                "author": author,
                "digest": digest[:120] if digest else '',  # 限制 120 字
                "content": content,
                "content_source_url": content_source_url,
                "thumb_media_id": thumb_media_id,
                "need_open_comment": need_open_comment,
                "only_fans_can_comment": only_fans_can_comment
            }]
        }
        
        try:
            # 必须手动序列化，ensure_ascii=False 保留中文字符
            # requests 的 json 参数默认 ensure_ascii=True，会把中文转成 \uXXXX
            json_str = json.dumps(article_data, ensure_ascii=False)
            response = requests.post(url, data=json_str.encode('utf-8'), 
                                    headers={'Content-Type': 'application/json'},
                                    timeout=30)
            data = response.json()
            
            if data.get('errcode', 0) == 0:
                print(f"   ✅ 草稿创建成功")
                return data
            else:
                error_msg = data.get('errmsg', '未知错误')
                raise Exception(f"创建草稿失败: {error_msg} (errcode: {data.get('errcode')})")
        except requests.exceptions.RequestException as e:
            raise Exception(f"创建草稿失败: {e}")


def process_html_images(html_content, image_dir, wechat_api):
    """
    处理 HTML 中的图片，上传到微信并替换 URL
    
    Args:
        html_content: HTML 内容
        image_dir: 图片目录
        wechat_api: WeChatAPI 实例
    
    Returns:
        str: 处理后的 HTML 内容
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    images = soup.find_all('img')
    
    if not images:
        return html_content
    
    print(f"\n🖼️  处理文章内图片 (共 {len(images)} 张)...")
    
    uploaded_count = 0
    skipped_count = 0
    failed_count = 0
    
    for idx, img in enumerate(images, 1):
        src = img.get('src', '')
        
        # 跳过已经是微信 URL 的图片
        if src.startswith('https://mmbiz.qpic.cn'):
            print(f"   [{idx}/{len(images)}] 跳过微信图片")
            skipped_count += 1
            continue
        
        # 跳过其他网络图片
        if src.startswith(('http://', 'https://', 'data:')):
            print(f"   [{idx}/{len(images)}] 跳过网络图片")
            skipped_count += 1
            continue
        
        # 处理本地路径
        # 优先尝试相对于 HTML 文件的路径
        if image_dir:
            image_path = os.path.join(image_dir, src)
        else:
            image_path = src
        
        # 如果不存在，尝试绝对路径
        if not os.path.exists(image_path):
            image_path = os.path.abspath(src)
        
        if not os.path.exists(image_path):
            print(f"   ⚠️  [{idx}/{len(images)}] 图片不存在: {src}")
            failed_count += 1
            continue
        
        # 上传图片
        try:
            media_id, url = wechat_api.upload_image(image_path)
            img['src'] = url
            img['data-media-id'] = media_id
            uploaded_count += 1
        except Exception as e:
            print(f"   ❌ [{idx}/{len(images)}] 上传失败: {src} - {e}")
            failed_count += 1
    
    print(f"\n   📊 统计: 上传 {uploaded_count} 张，跳过 {skipped_count} 张，失败 {failed_count} 张")
    
    return str(soup)


def auto_generate_digest(html_content, max_length=120):
    """
    自动生成文章摘要
    
    Args:
        html_content: HTML 内容
        max_length: 最大长度（默认 120 字）
    
    Returns:
        str: 摘要文本
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 提取所有段落文本
    paragraphs = soup.find_all('p')
    text = ''
    
    for p in paragraphs:
        text = p.get_text(strip=True)
        if len(text) > 20:  # 至少 20 字
            break
    
    # 截取前 max_length 字
    if len(text) > max_length:
        text = text[:max_length-3] + '...'
    
    return text


def validate_draft_data(title, html_content, cover_image):
    """
    验证草稿数据
    
    Args:
        title: 标题
        html_content: HTML 内容
        cover_image: 封面图路径
    
    Returns:
        tuple: (is_valid, error_message)
    """
    # 检查标题
    if not title or len(title.strip()) == 0:
        return False, "标题不能为空"
    
    if len(title) > 64:
        return False, f"标题过长（{len(title)} 字），最多 64 字"
    
    # 检查内容
    if not html_content or len(html_content.strip()) == 0:
        return False, "文章内容不能为空"
    
    if len(html_content) < 100:
        return False, "文章内容过短，至少需要 100 字符"
    
    # 检查封面图
    if not os.path.exists(cover_image):
        return False, f"封面图不存在: {cover_image}"
    
    # 检查图片大小
    file_size = os.path.getsize(cover_image)
    if file_size > 1024 * 1024:  # 1MB
        return False, f"封面图过大（{file_size/1024:.1f}KB），建议小于 1MB"
    
    # 检查图片格式
    ext = os.path.splitext(cover_image)[1].lower()
    if ext not in ['.jpg', '.jpeg', '.png', '.gif']:
        return False, f"封面图格式不支持: {ext}，仅支持 JPG/PNG/GIF"
    
    return True, ""


def main():
    parser = argparse.ArgumentParser(
        description="推送文章到微信公众号草稿箱",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # 基础用法
  python publish_draft.py article_wechat.html cover.jpg --title "文章标题"
  
  # 完整参数
  python publish_draft.py article_wechat.html cover.jpg \\
    --title "人工智能发展" \\
    --author "技术观察" \\
    --digest "深度解析AI技术趋势" \\
    --process-images
  
Environment Variables:
  WECHAT_APP_ID     - 微信公众号 AppID
  WECHAT_APP_SECRET - 微信公众号 AppSecret
        """
    )
    parser.add_argument("html_file", help="文章 HTML 文件路径")
    parser.add_argument("cover_image", help="封面图片路径")
    parser.add_argument("--title", required=True, help="文章标题（最多 64 字）")
    parser.add_argument("--author", default="", help="作者名称")
    parser.add_argument("--digest", default="", help="文章摘要（最多 120 字，留空自动生成）")
    parser.add_argument("--source-url", default="", help="原文链接")
    parser.add_argument("--process-images", action="store_true", 
                       help="处理文章内图片（上传到微信）")
    parser.add_argument("--open-comment", action="store_true", 
                       help="打开评论功能")
    parser.add_argument("--fans-only-comment", action="store_true", 
                       help="仅粉丝可评论")
    parser.add_argument("--app-id", help="微信公众号 AppID (或设置 WECHAT_APP_ID 环境变量)")
    parser.add_argument("--app-secret", help="微信公众号 AppSecret (或设置 WECHAT_APP_SECRET 环境变量)")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("📱 微信公众号草稿发布")
    print("=" * 60)
    
    # Load config
    config = get_config()
    
    # 获取 AppID 和 Secret
    app_id = config.get_wechat_appid(args.app_id)
    app_secret = config.get_wechat_appsecret(args.app_secret)
    
    if not app_id or not app_secret:
        print("❌ 错误: 未找到微信公众号配置")
        config.print_config_help("wechat")
        sys.exit(1)
    
    # 检查文件
    if not os.path.exists(args.html_file):
        print(f"\n❌ 错误: HTML 文件不存在: {args.html_file}")
        sys.exit(1)
    
    if not os.path.exists(args.cover_image):
        print(f"\n❌ 错误: 封面图片不存在: {args.cover_image}")
        sys.exit(1)
    
    # 读取 HTML 内容
    try:
        with open(args.html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
    except Exception as e:
        print(f"\n❌ 读取 HTML 文件失败: {e}")
        sys.exit(1)
    
    # 验证数据
    is_valid, error_msg = validate_draft_data(args.title, html_content, args.cover_image)
    if not is_valid:
        print(f"\n❌ 数据验证失败: {error_msg}")
        sys.exit(1)
    
    # 自动生成摘要（如果未提供）
    digest = args.digest
    if not digest:
        print("\n📄 未提供摘要，自动生成...")
        digest = auto_generate_digest(html_content, max_length=50)
        print(f"   生成摘要: {digest}")
    
    # 初始化微信 API
    print(f"\n🚀 开始推送...")
    print(f"   标题: {args.title}")
    print(f"   作者: {args.author or '(未设置)'}")
    print(f"   摘要: {digest[:50]}{'...' if len(digest) > 50 else ''}")
    
    try:
        wechat_api = WeChatAPI(app_id, app_secret)
        wechat_api.get_access_token()
    except Exception as e:
        print(f"\n❌ 初始化微信 API 失败: {e}")
        sys.exit(1)
    
    # 上传封面图
    print(f"\n📤 上传封面图...")
    try:
        cover_media_id, cover_url = wechat_api.upload_image(args.cover_image)
    except Exception as e:
        print(f"\n❌ 上传封面图失败: {e}")
        sys.exit(1)
    
    # 处理文章内图片（可选）
    processed_html = html_content
    if args.process_images:
        image_dir = os.path.dirname(os.path.abspath(args.html_file))
        try:
            processed_html = process_html_images(html_content, image_dir, wechat_api)
        except Exception as e:
            print(f"\n⚠️  处理图片时出错: {e}")
            print("   将使用原始 HTML 内容继续...")
            processed_html = html_content
    
    # 创建草稿
    try:
        result = wechat_api.create_draft(
            title=args.title,
            content=processed_html,
            thumb_media_id=cover_media_id,
            author=args.author,
            digest=digest,
            content_source_url=args.source_url,
            need_open_comment=1 if args.open_comment else 0,
            only_fans_can_comment=1 if args.fans_only_comment else 0
        )
        
        print("\n" + "=" * 60)
        print("✅ 推送成功!")
        print("=" * 60)
        print(f"📋 草稿 media_id: {result.get('media_id')}")
        print(f"\n📱 下一步:")
        print(f"   1. 登录微信公众平台: https://mp.weixin.qq.com/")
        print(f"   2. 进入「内容管理」->「草稿箱」")
        print(f"   3. 找到草稿「{args.title}」")
        print(f"   4. 预览或发布文章")
        
    except Exception as e:
        print(f"\n❌ 创建草稿失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
