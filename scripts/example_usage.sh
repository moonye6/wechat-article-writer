#!/bin/bash
# WeChat Article Writer - 完整工作流示例

set -e  # 遇到错误立即退出

echo "🚀 WeChat Article Writer - 六步全自动工作流"
echo "============================================"
echo ""

# 配置参数
TOPIC="人工智能如何改变我们的生活"
STYLE="干货"
KEYWORDS="AI,技术,创新,生活"
LENGTH=1800
TITLE_HINT="深度解析"
AUTHOR="技术观察"

# 创建输出目录
OUTPUT_DIR="output_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$OUTPUT_DIR/images"
cd "$OUTPUT_DIR"

echo "📁 工作目录: $OUTPUT_DIR"
echo ""

# Step 1: 生成文章
echo "==================== Step 1: 生成文章 ===================="
python ../write_article.py "$TOPIC" \
  --style "$STYLE" \
  --keywords "$KEYWORDS" \
  --length $LENGTH \
  --title-hint "$TITLE_HINT" \
  --output article.md

if [ ! -f article.md ]; then
  echo "❌ 文章生成失败"
  exit 1
fi
echo ""

# Step 2: 生成封面图
echo "==================== Step 2: 生成封面图 ===================="
COVER_PROMPT="科技感的人工智能芯片和数字网络"
python ../generate_image.py "$COVER_PROMPT" \
  --type cover \
  --output cover.jpg

if [ ! -f cover.jpg ]; then
  echo "❌ 封面图生成失败"
  exit 1
fi
echo ""

# Step 3: 智能配图
echo "==================== Step 3: 智能配图 ===================="
python ../add_article_images.py article.md \
  --image-dir ./images \
  --output article_with_images.md

if [ ! -f article_with_images.md ]; then
  echo "⚠️  配图步骤失败，使用原文章继续"
  cp article.md article_with_images.md
fi
echo ""

# Step 4: 压缩封面图
echo "==================== Step 4: 压缩图片 ===================="
echo "压缩封面图..."
python ../compress_images.py cover.jpg --type cover --output cover_compressed.jpg

# 批量压缩内联图
if [ -d "images" ] && [ "$(ls -A images/*.jpg 2>/dev/null)" ]; then
  echo "压缩内联图..."
  for img in images/*.jpg; do
    if [ -f "$img" ]; then
      python ../compress_images.py "$img" --type inline
    fi
  done
fi
echo ""

# Step 5: 转换为微信HTML
echo "==================== Step 5: 转换为微信HTML ===================="
python ../format_article.py article_with_images.md \
  --output article_wechat.html

if [ ! -f article_wechat.html ]; then
  echo "❌ HTML 转换失败"
  exit 1
fi
echo ""

# Step 6: 推送草稿箱（需要配置微信凭证）
echo "==================== Step 6: 推送草稿箱 ===================="
if [ -n "$WECHAT_APPID" ] && [ -n "$WECHAT_SECRET" ]; then
  # 提取文章标题（第一个 # 标题）
  ARTICLE_TITLE=$(grep -m 1 "^# " article.md | sed 's/^# //')
  
  if [ -f cover_compressed.jpg ]; then
    COVER_FILE="cover_compressed.jpg"
  else
    COVER_FILE="cover.jpg"
  fi
  
  python ../publish_draft.py article_wechat.html "$COVER_FILE" \
    --title "$ARTICLE_TITLE" \
    --author "$AUTHOR"
  
  echo ""
  echo "✅ 文章已推送到微信公众号草稿箱！"
else
  echo "⚠️  跳过推送步骤（未配置微信凭证）"
  echo "   如需推送，请设置环境变量："
  echo "   export WECHAT_APPID='your_appid'"
  echo "   export WECHAT_SECRET='your_secret'"
fi
echo ""

# 完成
echo "============================================"
echo "🎉 工作流完成！"
echo ""
echo "📄 生成的文件："
ls -lh article*.md article*.html *.jpg 2>/dev/null || true
echo ""
echo "📁 完整输出目录: $OUTPUT_DIR"
