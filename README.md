# 微信公众号文章发布工具

> 一站式 AI 驱动的微信公众号内容创作和发布工具

## 🌟 特性

- ✅ **AI 文章生成**：使用 DeepSeek 生成高质量文章（支持 4 种风格）
- ✅ **AI 图片生成**：使用豆包 Seedream4.5 生成封面图和配图
- ✅ **智能配图**：自动分析文章结构，在合适位置插入配图
- ✅ **图片压缩**：智能裁剪和压缩，符合微信规格要求
- ✅ **HTML 转换**：Markdown 转微信兼容 HTML，自动上传图片
- ✅ **一键发布**：推送到微信公众号草稿箱

## 📦 安装

### 1. 克隆或下载项目

```bash
# 如果已在技能目录中，跳过此步骤
cd .codebuddy/skills/wechat-article-writer
```

### 2. 安装依赖

```bash
pip install -r scripts/requirements.txt
```

依赖包括：
- `openai` - DeepSeek API 调用
- `Pillow` - 图片处理
- `markdown` - Markdown 解析
- `beautifulsoup4` - HTML 处理
- `requests` - HTTP 请求

### 3. 配置 API 密钥

```bash
# 复制配置模板
cp config.json.example config.json

# 编辑配置文件，填入真实的 API 密钥
vim config.json
```

配置文件格式：
```json
{
  "deepseek_api_key": "sk-xxxxxxxxxxxxxxxx",
  "deepseek_model": "deepseek-chat",
  "doubao_api_key": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "appid": "wx1234567890abcdef",
  "appsecret": "1234567890abcdef1234567890abcdef"
}
```

**获取密钥：**
- DeepSeek：https://platform.deepseek.com/
- 豆包 AI：https://console.volcengine.com/ark
- 微信公众号：微信公众平台 → 开发 → 基本配置

详细配置说明请参考 [CONFIG_GUIDE.md](CONFIG_GUIDE.md)

## 🚀 快速开始

### 方式 1：一键运行完整流程

```bash
cd scripts
./example_usage.sh "人工智能的未来发展"
```

### 方式 2：分步执行

```bash
cd scripts

# 1️⃣ 生成文章
python write_article.py "人工智能的未来发展" --style 干货 --length 1500

# 2️⃣ 生成封面图
python generate_image.py --topic "人工智能的未来发展" --style 干货 --type cover

# 3️⃣ 添加配图（可选）
python add_article_images.py article_20250305_120000.md --count 3

# 4️⃣ 压缩图片
python compress_images.py cover_20250305_120000.jpg --type cover
python compress_images.py inline_*.jpg --type inline

# 5️⃣ 转换为微信 HTML 并上传图片
python format_article.py article_20250305_120000.md --upload

# 6️⃣ 发布到草稿箱
python publish_draft.py article_20250305_120000_wechat.html cover_20250305_120000.jpg \
  --title "人工智能的未来发展" \
  --author "技术观察" \
  --process-images
```

## 📚 详细文档

| 文档 | 说明 |
|------|------|
| [USAGE.md](USAGE.md) | 快速使用指南（分步骤详解） |
| [CONFIG_GUIDE.md](CONFIG_GUIDE.md) | 配置指南（密钥获取、配置方式） |
| [SKILL_STRUCTURE.md](SKILL_STRUCTURE.md) | 项目结构说明 |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | 快速参考手册 |
| [CHANGELOG.md](CHANGELOG.md) | 更新日志 |

## 🛠️ 脚本说明

### 1. write_article.py - 文章生成

使用 DeepSeek AI 生成文章内容。

```bash
python write_article.py "主题" --style 干货 --length 1500
```

**支持的风格：**
- `干货` - 专业、信息密度高、有实用价值
- `情感` - 温暖、有共情力、有故事感
- `资讯` - 简洁、客观、信息密度高
- `活泼` - 轻松、幽默、接地气

### 2. generate_image.py - 图片生成

使用豆包 AI (Seedream4.5) 生成封面图和配图。

```bash
# 生成封面图
python generate_image.py --topic "主题" --style 干货 --type cover

# 生成内联图
python generate_image.py "描述" --type inline
```

### 3. add_article_images.py - 智能配图

自动分析文章结构，在合适位置插入配图。

```bash
python add_article_images.py article.md --count 3
```

### 4. compress_images.py - 图片压缩

智能裁剪和压缩图片，符合微信规格。

```bash
# 压缩封面图（< 64KB）
python compress_images.py cover.jpg --type cover

# 压缩内联图（50-90KB）
python compress_images.py inline.jpg --type inline
```

### 5. format_article.py - HTML 转换

将 Markdown 转换为微信兼容 HTML，并上传图片到微信素材库。

```bash
python format_article.py article.md --upload
```

### 6. publish_draft.py - 草稿发布

将处理好的内容推送到微信公众号草稿箱。

```bash
python publish_draft.py article_wechat.html cover.jpg \
  --title "标题" \
  --author "作者" \
  --process-images
```

## ⚙️ 配置方式

本工具支持 3 种配置方式（优先级从高到低）：

### 1. 命令行参数（最高优先级）

```bash
python write_article.py "主题" --api-key sk-xxxxxxxx
```

### 2. 环境变量

```bash
export DEEPSEEK_API_KEY="sk-xxxxxxxx"
export DOUBAO_API_KEY="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
export WECHAT_APP_ID="wxXXXXXXXXXXXXXXXX"
export WECHAT_APP_SECRET="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### 3. 配置文件（推荐）

编辑 `config.json`：

```json
{
  "deepseek_api_key": "sk-xxxxxxxx",
  "doubao_api_key": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "appid": "wxXXXXXXXXXXXXXXXX",
  "appsecret": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
}
```

**推荐使用配置文件**，因为：
- ✅ 无需每次输入参数
- ✅ 统一管理所有密钥
- ✅ 团队协作时易于维护
- ✅ 不会暴露在命令历史记录中

## 💰 费用说明

### DeepSeek API
- **计费**：按 Token 计费
- **价格**：¥0.001/1K tokens（输入）+ ¥0.002/1K tokens（输出）
- **预估**：生成一篇 1500 字文章约 ¥0.05-0.15

### 豆包 AI
- **计费**：按生成次数计费
- **价格**：¥0.06/张（900x500），¥0.08/张（1200x675）
- **预估**：1 封面 + 3 配图约 ¥0.3-0.4

### 微信公众号 API
- **免费**：图片上传和草稿发布均免费
- **限制**：素材库上传次数（100 次/天）

**总成本**：生成一篇完整文章约 ¥0.4-0.6

## 🔒 安全建议

1. **不要提交配置文件到 Git**
   - `config.json` 已在 `.gitignore` 中排除
   - 仅提交 `config.json.example` 作为模板

2. **不要在公开场合分享密钥**
   - 不要将密钥发送到聊天、论坛、邮件
   - 截图时注意打码

3. **定期更换密钥**
   - 如果怀疑密钥泄露，立即重置
   - 定期更换提高安全性

## ❓ 常见问题

### Q1: "未找到 API Key" 错误

**解决方案：**
1. 检查 `config.json` 是否正确填写
2. 或设置环境变量
3. 或使用命令行参数

详细说明请参考 [CONFIG_GUIDE.md](CONFIG_GUIDE.md)

### Q2: 图片上传失败

**检查清单：**
1. 微信 AppID 和 AppSecret 是否正确
2. 图片大小是否超限（单张 < 2MB）
3. 图片格式是否支持（JPG/PNG/GIF）
4. 微信公众平台 IP 白名单设置

### Q3: 草稿发布后找不到

登录微信公众平台，进入 **素材管理** → **草稿箱**，即可看到创建的草稿。

### Q4: 如何自定义文章样式

编辑 `scripts/format_article.py` 中的 `STYLES` 字典。

更多问题请参考 [CONFIG_GUIDE.md](CONFIG_GUIDE.md) 的常见问题章节。

## 📈 版本历史

- **v1.5.0** (2026-03-05) - 统一配置管理系统
- **v1.4.0** (2026-03-04) - publish_draft.py 完整实现
- **v1.3.0** (2026-03-04) - format_article.py 完整实现
- **v1.2.1** (2026-03-03) - compress_images.py 完整优化
- **v1.2.0** (2026-03-03) - add_article_images.py 完整实现
- **v1.1.0** (2026-03-03) - write_article.py 和 generate_image.py 实现
- **v1.0.0** (2026-03-03) - 初始版本

完整更新日志请参考 [CHANGELOG.md](CHANGELOG.md)

## 🙏 致谢

感谢以下服务提供商：
- [DeepSeek](https://platform.deepseek.com/) - 文章生成
- [豆包 AI](https://console.volcengine.com/ark) - 图片生成
- [微信公众平台](https://mp.weixin.qq.com/) - 文章发布

## 📝 许可证

MIT License

## 📮 反馈

如有问题或建议，欢迎提交 Issue 或 Pull Request！
