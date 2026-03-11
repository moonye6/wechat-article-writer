# 快速上手指南

> 5 分钟开始使用微信公众号文章发布工具

## 第一步：安装依赖（1 分钟）

```bash
cd .codebuddy/skills/wechat-article-writer
pip install -r scripts/requirements.txt
```

## 第二步：配置密钥（2 分钟）

### 1. 复制配置模板

```bash
cp config.json.example config.json
```

### 2. 编辑配置文件

用你喜欢的编辑器打开 `config.json`：

```bash
vim config.json
# 或
code config.json
# 或
nano config.json
```

### 3. 填入真实密钥

```json
{
  "deepseek_api_key": "你的-DeepSeek-密钥",
  "deepseek_model": "deepseek-chat",
  "doubao_api_key": "你的-豆包-密钥",
  "appid": "你的-微信AppID",
  "appsecret": "你的-微信AppSecret"
}
```

### 4. 获取密钥

| 服务 | 获取地址 | 说明 |
|------|---------|------|
| **DeepSeek** | https://platform.deepseek.com/ | 注册 → API Keys → 创建密钥 |
| **豆包 AI** | https://console.volcengine.com/ark | 注册 → 模型推理 → 接入点 → Seedream4.5 |
| **微信公众号** | https://mp.weixin.qq.com/ | 登录 → 设置与开发 → 基本配置 |

**💡 提示：** 详细获取步骤请参考 [CONFIG_GUIDE.md](CONFIG_GUIDE.md)

### 5. 验证配置

```bash
cd scripts
python config_loader.py
```

如果看到 ✅ 表示配置成功：

```
DeepSeek: ✅ 已配置
豆包: ✅ 已配置
微信公众号: ✅ 已配置
```

## 第三步：生成第一篇文章（2 分钟）

```bash
cd scripts

# 1. 生成文章
python write_article.py "人工智能的未来" --style 干货

# 2. 生成封面图
python generate_image.py --topic "人工智能的未来" --style 干货 --type cover
```

**输出：**
- `article_20250305_120000.md` - 文章内容
- `cover_20250305_120000.jpg` - 封面图

## 第四步：发布到微信（可选）

### 转换为微信 HTML

```bash
python format_article.py article_20250305_120000.md --upload
```

**输出：**
- `article_20250305_120000_wechat.html` - 微信兼容的 HTML
- 图片自动上传到微信素材库

### 推送到草稿箱

```bash
python publish_draft.py article_20250305_120000_wechat.html cover_20250305_120000.jpg \
  --title "人工智能的未来" \
  --author "技术观察"
```

**结果：**
- 草稿已创建到微信公众号后台
- 登录微信公众平台 → 素材管理 → 草稿箱 查看

## 🎉 恭喜！

你已经成功生成了第一篇 AI 文章！

## 下一步

### 探索更多功能

1. **添加配图**
   ```bash
   python add_article_images.py article.md --count 3
   ```

2. **压缩图片**
   ```bash
   python compress_images.py cover.jpg --type cover
   python compress_images.py inline_*.jpg --type inline
   ```

3. **尝试不同风格**
   ```bash
   python write_article.py "健康饮食" --style 情感
   python write_article.py "科技新闻" --style 资讯
   python write_article.py "生活技巧" --style 活泼
   ```

### 学习更多

- **完整使用指南**：[USAGE.md](USAGE.md)
- **配置详解**：[CONFIG_GUIDE.md](CONFIG_GUIDE.md)
- **快速参考**：[QUICK_REFERENCE.md](QUICK_REFERENCE.md)

## 常见问题

### Q: 提示 "未找到 API Key"？

**检查清单：**
1. ✅ 已复制 `config.json.example` 为 `config.json`
2. ✅ 已填入真实的密钥（不是示例中的 `xxx`）
3. ✅ JSON 格式正确（无语法错误）
4. ✅ 运行 `python config_loader.py` 验证

### Q: 文章生成失败？

**可能原因：**
1. DeepSeek API Key 错误
2. DeepSeek 账户余额不足
3. 网络连接问题

**解决方法：**
- 检查 API Key 是否正确
- 登录 DeepSeek 平台查看余额
- 尝试重新运行

### Q: 图片生成失败？

**可能原因：**
1. 豆包 API Key 错误
2. 豆包账户余额不足
3. 提示词不合规

**解决方法：**
- 检查 API Key 是否正确
- 登录豆包平台查看余额
- 尝试修改提示词

### Q: 微信上传失败？

**可能原因：**
1. 微信 AppID 或 AppSecret 错误
2. IP 未加入白名单
3. 图片超过大小限制

**解决方法：**
- 检查微信配置是否正确
- 登录微信公众平台添加 IP 白名单
- 使用压缩脚本处理图片

更多问题请参考 [CONFIG_GUIDE.md](CONFIG_GUIDE.md#常见问题)

## 需要帮助？

- 📖 阅读 [USAGE.md](USAGE.md) - 详细使用指南
- 📖 阅读 [CONFIG_GUIDE.md](CONFIG_GUIDE.md) - 配置详解
- 🐛 查看 [CHANGELOG.md](CHANGELOG.md) - 更新日志
- 💬 提交 Issue - 报告问题或建议

---

祝使用愉快！✨
