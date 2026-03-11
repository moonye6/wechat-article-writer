# 快速使用指南

本文档提供微信公众号文章发布工具的快速上手指南。

## 🚀 快速开始

### 第一步：配置 API 密钥

```bash
# 复制配置文件模板
cp config.json.example config.json

# 编辑配置文件，填入真实的 API 密钥
# 详细说明请参考 CONFIG_GUIDE.md
```

配置文件示例：
```json
{
  "deepseek_api_key": "sk-your-deepseek-key",
  "deepseek_model": "deepseek-chat",
  "doubao_api_key": "your-doubao-uuid-key",
  "appid": "wxYourWeChatAppID",
  "appsecret": "YourWeChatAppSecret"
}
```

### 第二步：运行完整流程

```bash
cd scripts

# 1. 生成文章
python write_article.py "人工智能的未来发展" --style 干货 --length 1500

# 2. 生成封面图
python generate_image.py --topic "人工智能的未来发展" --style 干货 --type cover

# 3. 添加配图（可选）
python add_article_images.py article_20250305_120000.md --count 3

# 4. 压缩图片
python compress_images.py cover_20250305_120000.jpg --type cover
python compress_images.py inline_*.jpg --type inline

# 5. 转换为微信 HTML 并上传图片
python format_article.py article_20250305_120000.md --upload

# 6. 发布到草稿箱
python publish_draft.py article_20250305_120000_wechat.html cover_20250305_120000.jpg \
  --title "人工智能的未来发展" \
  --author "技术观察" \
  --process-images
```

---

## 📝 分步骤说明

### 1️⃣ 生成文章 (`write_article.py`)

**功能**：使用 DeepSeek AI 生成文章内容

```bash
# 基础用法
python write_article.py "主题"

# 指定风格和字数
python write_article.py "区块链技术" --style 资讯 --length 2000

# 添加关键词
python write_article.py "远程办公" --keywords "效率,工具,协作"

# 指定输出文件
python write_article.py "健康饮食" --output health.md
```

**参数说明**：
- `topic`：文章主题（必需）
- `--style`：写作风格（干货/情感/资讯/活泼，默认：干货）
- `--length`：目标字数（默认：1500）
- `--keywords`：关键词（逗号分隔）
- `--title-hint`：标题提示（如：深度解析、新手指南）
- `--output`：输出文件路径

**输出**：
- `article_YYYYMMDD_HHMMSS.md`：Markdown 格式文章
- `article_YYYYMMDD_HHMMSS_metadata.json`：元数据（字数、Token 使用等）

---

### 2️⃣ 生成封面图 (`generate_image.py`)

**功能**：使用豆包 AI (Seedream4.5) 生成封面图

```bash
# 方式1：直接描述图片内容
python generate_image.py "科技感的AI芯片" --type cover

# 方式2：从文章主题生成
python generate_image.py --topic "人工智能的发展" --style 干货 --type cover

# 方式3：从文章标题生成
python generate_image.py --title "深度解析：AI如何改变世界" --style 资讯 --type cover

# 指定输出文件
python generate_image.py "区块链技术架构" --type cover --output blockchain_cover.jpg
```

**参数说明**：
- `prompt`：图片描述（直接输入）
- `--topic`：文章主题（自动构建提示词）
- `--title`：文章标题（自动构建提示词）
- `--type`：图片类型（cover 封面图 900x500 / inline 内联图 1200x675）
- `--style`：写作风格（影响图片风格）
- `--output`：输出文件路径

**输出**：
- `cover_YYYYMMDD_HHMMSS.jpg`：封面图（900x500）
- `inline_YYYYMMDD_HHMMSS.jpg`：内联图（1200x675）

---

### 3️⃣ 添加配图 (`add_article_images.py`)

**功能**：智能分析文章内容，在合适位置插入配图

```bash
# 基础用法（自动生成 3 张配图）
python add_article_images.py article.md

# 指定配图数量
python add_article_images.py article.md --count 5

# 手动指定配图描述
python add_article_images.py article.md --prompts "数据图表" "技术架构" "未来展望"
```

**参数说明**：
- `input_file`：文章 Markdown 文件（必需）
- `--count`：配图数量（默认：3）
- `--prompts`：手动指定配图描述（覆盖自动生成）
- `--style`：图片风格（默认：干货）

**输出**：
- `article_with_images.md`：插入配图后的文章
- `inline_1.jpg`, `inline_2.jpg`, ...：生成的配图

---

### 4️⃣ 压缩图片 (`compress_images.py`)

**功能**：压缩图片到微信要求的大小

```bash
# 压缩封面图（目标：< 64KB）
python compress_images.py cover.jpg --type cover

# 压缩内联图（目标：50-90KB）
python compress_images.py inline.jpg --type inline

# 批量压缩
python compress_images.py inline_*.jpg --type inline
```

**参数说明**：
- `image_path`：图片路径（支持通配符）
- `--type`：图片类型（cover 封面图 / inline 内联图）
- `--output-dir`：输出目录（默认：覆盖原文件）

**微信图片要求**：
- 封面图：900x500，< 64KB
- 内联图：推荐 1200x675，50-90KB，最大 2MB

---

### 5️⃣ 转换为微信 HTML (`format_article.py`)

**功能**：将 Markdown 转换为微信兼容的 HTML，并上传图片到微信素材库

```bash
# 仅转换 HTML（不上传图片）
python format_article.py article.md

# 转换并上传图片到微信
python format_article.py article.md --upload

# 指定输出文件
python format_article.py article.md --output wechat.html --upload
```

**参数说明**：
- `input_file`：Markdown 文件（必需）
- `--upload`：上传图片到微信永久素材库
- `--output`：输出 HTML 文件路径
- `--app-id`：微信 AppID（可选，优先级高于配置文件）
- `--app-secret`：微信 AppSecret（可选）

**输出**：
- `article_wechat.html`：微信兼容的 HTML（带内联样式）
- 图片自动上传并替换为微信 CDN 地址

**功能特性**：
- ✅ Markdown 转 HTML（支持代码块、表格、引用）
- ✅ 自动应用内联样式（微信编辑器兼容）
- ✅ 上传本地图片到微信永久素材库
- ✅ 智能缓存（基于 MD5，避免重复上传）
- ✅ Access Token 自动管理（缓存 2 小时）

---

### 6️⃣ 发布到草稿箱 (`publish_draft.py`)

**功能**：将处理好的内容推送到微信公众号草稿箱

```bash
# 基础用法
python publish_draft.py article_wechat.html cover.jpg --title "文章标题"

# 完整参数
python publish_draft.py article_wechat.html cover.jpg \
  --title "人工智能发展" \
  --author "技术观察" \
  --digest "深度解析AI技术趋势" \
  --process-images \
  --open-comment

# 仅粉丝可评论
python publish_draft.py article_wechat.html cover.jpg \
  --title "标题" \
  --open-comment \
  --fans-only-comment
```

**参数说明**：
- `html_file`：文章 HTML 文件（必需）
- `cover_image`：封面图片（必需）
- `--title`：文章标题（必需，最多 64 字）
- `--author`：作者名称（可选）
- `--digest`：文章摘要（可选，最多 120 字，留空自动生成）
- `--source-url`：原文链接（可选）
- `--process-images`：处理文章内图片（上传到微信）
- `--open-comment`：打开评论功能
- `--fans-only-comment`：仅粉丝可评论

**输出**：
- 草稿 media_id（可用于后续群发）
- 草稿 URL（微信后台查看）

**数据验证**：
- ✅ 标题长度（≤ 64 字）
- ✅ 内容长度（≥ 100 字符）
- ✅ 封面图大小（< 1MB）
- ✅ 封面图格式（JPG/PNG/GIF）

---

## 🔧 高级用法

### 批量生成文章

```bash
#!/bin/bash
# batch_create.sh

topics=(
  "人工智能的未来"
  "区块链技术解析"
  "云计算发展趋势"
)

for topic in "${topics[@]}"; do
  python write_article.py "$topic" --style 干货
  python generate_image.py --topic "$topic" --style 干货 --type cover
done
```

### 使用环境变量

```bash
# 在 ~/.bashrc 或 ~/.zshrc 中添加
export DEEPSEEK_API_KEY="sk-your-key"
export DOUBAO_API_KEY="your-doubao-key"
export WECHAT_APP_ID="wxYourAppID"
export WECHAT_APP_SECRET="YourAppSecret"

# 之后无需 --api-key 参数
python write_article.py "主题"
```

### 自定义图片位置

```bash
# 手动编辑 Markdown，在合适位置插入图片
# ![描述](path/to/image.jpg)

# 然后转换并上传
python format_article.py article.md --upload
```

---

## 📊 费用说明

### DeepSeek API

- **计费方式**：按 Token 计费
- **价格**：¥0.001/1K tokens（输入）+ ¥0.002/1K tokens（输出）
- **预估**：生成一篇 1500 字文章约 0.05-0.15 元

### 豆包 AI（Seedream4.5）

- **计费方式**：按生成次数计费
- **价格**：¥0.06/张（900x500），¥0.08/张（1200x675）
- **预估**：1 封面 + 3 配图约 0.3-0.4 元

### 微信公众号 API

- **免费**：图片上传和草稿发布均免费
- **限制**：素材库上传次数（100 次/天）

---

## ❓ 常见问题

### Q1: 如何修改文章内容？

**方法 1**：编辑生成的 Markdown 文件
```bash
# 用编辑器打开
vim article_20250305_120000.md

# 修改后重新转换
python format_article.py article_20250305_120000.md --upload
```

**方法 2**：使用不同的提示词重新生成
```bash
python write_article.py "主题" --title-hint "深度解析" --keywords "技术,创新"
```

### Q2: 图片上传失败怎么办？

**检查清单**：
1. 确认微信 AppID 和 AppSecret 正确
2. 检查图片大小是否超限（单张 < 2MB）
3. 检查图片格式（仅支持 JPG/PNG/GIF）
4. 查看微信公众平台 IP 白名单设置
5. 检查素材库是否达到上限

**调试方法**：
```bash
# 查看详细错误信息
python format_article.py article.md --upload 2>&1 | tee upload.log
```

### Q3: 草稿发布后找不到？

登录微信公众平台，进入 **素材管理** → **草稿箱**，即可看到创建的草稿。

### Q4: 如何自定义文章样式？

编辑 `scripts/format_article.py` 中的 `STYLES` 字典：
```python
STYLES = {
    'h1': 'font-size: 28px; color: #1a1a1a; ...',
    'p': 'font-size: 17px; line-height: 2.0; ...',
    # ...
}
```

---

## 📚 更多文档

- **配置指南**：[CONFIG_GUIDE.md](CONFIG_GUIDE.md)
- **技能结构**：[SKILL_STRUCTURE.md](SKILL_STRUCTURE.md)
- **快速参考**：[QUICK_REFERENCE.md](QUICK_REFERENCE.md)
- **变更日志**：[CHANGELOG.md](CHANGELOG.md)

---

## 💡 最佳实践

1. **先生成再修改**：让 AI 先生成初稿，然后手动优化
2. **批量压缩图片**：生成图片后统一压缩，提高效率
3. **使用配置文件**：避免每次输入 API 密钥
4. **定期备份**：重要文章及时保存到其他位置
5. **检查草稿**：发布前在微信后台预览效果

---

祝使用愉快！如有问题，请参考其他文档或提交 Issue。
