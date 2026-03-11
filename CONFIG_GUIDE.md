# 配置指南

本工具需要配置 API 密钥才能正常运行。本文档详细说明如何配置各个服务的密钥。

## 📋 配置文件说明

配置文件路径：`config.json`（技能根目录下）

### 快速开始

1. **复制示例配置文件**

```bash
cp config.json.example config.json
```

2. **编辑配置文件**

打开 `config.json`，填入真实的 API 密钥：

```json
{
  "deepseek_api_key": "sk-xxxxxxxxxxxxxxxx",
  "deepseek_model": "deepseek-chat",
  "doubao_api_key": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "appid": "wx1234567890abcdef",
  "appsecret": "1234567890abcdef1234567890abcdef"
}
```

## 🔑 配置项详解

### 1. DeepSeek API（文章生成）

**使用场景**：`write_article.py` 使用 DeepSeek 生成文章内容

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `deepseek_api_key` | DeepSeek API 密钥 | `sk-xxxxxxxxxxxxxxxx` |
| `deepseek_model` | 使用的模型（可选） | `deepseek-chat`（默认） |

**获取方式**：

1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com/)
2. 注册账号并登录
3. 进入 **API Keys** 页面
4. 点击 **创建新的 API Key**
5. 复制密钥并填入 `config.json`

**注意事项**：
- 密钥格式：`sk-` 开头
- 需要充值才能使用（按 token 计费）
- 请妥善保管密钥，不要泄露或提交到代码仓库

---

### 2. 豆包 AI（图片生成）

**使用场景**：`generate_image.py` 使用豆包 Seedream4.5 模型生成封面图和配图

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `doubao_api_key` | 豆包 API 密钥 | `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` |

**获取方式**：

1. 访问 [豆包开放平台](https://console.volcengine.com/ark)
2. 注册并登录火山引擎账号
3. 进入 **模型推理** → **接入点管理**
4. 创建接入点，选择 **Seedream4.5** 模型
5. 复制 API Key 并填入 `config.json`

**注意事项**：
- 密钥格式：UUID 格式（8-4-4-4-12）
- 需要开通豆包服务并充值
- 图片生成按次计费

---

### 3. 微信公众号（图片上传 & 草稿发布）

**使用场景**：
- `format_article.py --upload`：上传图片到微信素材库
- `publish_draft.py`：创建草稿到公众号后台

| 配置项 | 说明 | 示例 |
|--------|------|------|
| `appid` | 微信公众号 AppID | `wx1234567890abcdef` |
| `appsecret` | 微信公众号 AppSecret | `1234567890abcdef1234567890abcdef` |

**获取方式**：

1. 登录 [微信公众平台](https://mp.weixin.qq.com/)
2. 左侧菜单 → **设置与开发**
3. 查找以下入口之一（不同账号类型和平台版本可能不同）：
   - **设置与开发** → **基本配置**
   - **设置与开发** → **开发接口管理**
   - **开发** → **基本配置**
4. 在页面中找到 **开发者ID(AppID)** — 直接显示
5. **开发者密码(AppSecret)** — 需点击「重置」获取，管理员需扫码确认
6. 复制 AppID 和 AppSecret 并填入 `config.json`

> **⚠️ 找不到「基本配置」或「开发者ID」？**
>
> - **个人订阅号**权限有限，可能没有完整的开发接口菜单
> - **推荐使用测试号**：访问 https://mp.weixin.qq.com/debug/cgi-bin/sandbox?t=sandbox/login
>   用微信扫码即可获得测试 AppID 和 AppSecret，功能齐全，无需认证
> - 如需正式使用，需要**企业/组织认证的服务号或订阅号**

**注意事项**：
- AppID 格式：`wx` 开头，18 位字符
- AppSecret 是 32 位十六进制字符串
- 重置 AppSecret 后，旧密钥立即失效
- **个人订阅号**开发接口权限有限，建议使用测试号开发调试
- **认证服务号/订阅号**拥有完整的素材管理和草稿接口权限
- IP 白名单：如果调用失败，需在公众平台 **基本配置** → **IP 白名单** 添加服务器 IP
  - 查看当前 IP：`curl ipinfo.io/ip`

---

## 🔒 配置优先级

本工具支持多种配置方式，优先级从高到低：

1. **命令行参数**（最高优先级）
   ```bash
   python write_article.py "主题" --api-key sk-xxxxxxxx
   ```

2. **环境变量**
   ```bash
   export DEEPSEEK_API_KEY="sk-xxxxxxxx"
   export DOUBAO_API_KEY="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
   export WECHAT_APP_ID="wxXXXXXXXXXXXXXXXX"
   export WECHAT_APP_SECRET="xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   ```

3. **配置文件** `config.json`（推荐）
   ```json
   {
     "deepseek_api_key": "sk-xxxxxxxx",
     "doubao_api_key": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
     "appid": "wxXXXXXXXXXXXXXXXX",
     "appsecret": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
   }
   ```

**推荐使用配置文件**，这样：
- ✅ 无需每次输入参数
- ✅ 统一管理所有密钥
- ✅ 团队协作时易于维护
- ✅ 不会暴露在命令历史记录中

---

## 🛡️ 安全建议

### ⚠️ 保护你的密钥

1. **不要提交到 Git**
   - `config.json` 已在 `.gitignore` 中排除
   - 仅提交 `config.json.example` 作为模板

2. **不要在公开场合分享**
   - 不要将密钥发送到聊天、论坛、邮件
   - 截图时注意打码

3. **定期更换密钥**
   - 如果怀疑密钥泄露，立即重置
   - 定期更换提高安全性

4. **使用最小权限**
   - DeepSeek/豆包：仅开通必要的 API 权限
   - 微信公众号：仅用于素材管理和草稿

---

## ✅ 验证配置

运行以下命令验证配置是否正确：

```bash
cd scripts
python config_loader.py
```

输出示例：

```
测试配置加载：

DeepSeek API Key: sk-****************
DeepSeek Model: deepseek-chat
豆包 API Key: ********-****-****-****-************
微信 AppID: wx****************
微信 AppSecret: ********************************

验证结果：

DeepSeek: ✅ 已配置
豆包: ✅ 已配置
微信公众号: ✅ 已配置
```

---

## 🐛 常见问题

### Q1: "未找到 DeepSeek API Key" 错误

**原因**：未配置 DeepSeek 密钥

**解决方案**：
1. 检查 `config.json` 中是否填写了 `deepseek_api_key`
2. 或设置环境变量：`export DEEPSEEK_API_KEY='sk-xxxx'`
3. 或使用命令行参数：`--api-key sk-xxxx`

### Q2: "未找到豆包 API Key" 错误

**原因**：未配置豆包密钥

**解决方案**：
1. 检查 `config.json` 中是否填写了 `doubao_api_key`
2. 确认格式是否为 UUID 格式（8-4-4-4-12）

### Q3: "未找到微信公众号配置" 错误

**原因**：未配置微信公众号 AppID 或 AppSecret

**解决方案**：
1. 检查 `config.json` 中是否填写了 `appid` 和 `appsecret`
2. 确认 AppID 以 `wx` 开头，AppSecret 是 32 位字符

### Q4: 微信 API 调用失败 (errcode: 40001)

**错误信息**：`invalid credential, access_token is invalid or not latest`

**原因**：AppSecret 错误或 IP 未加入白名单

**解决方案**：
1. 重新检查 AppSecret 是否正确
2. 登录微信公众平台，进入 **基本配置** → **IP 白名单**
3. 添加服务器出口 IP（可用 `curl ipinfo.io/ip` 查看）

### Q5: config.json 不生效

**原因**：配置文件路径不正确或格式错误

**解决方案**：
1. 确认 `config.json` 位于技能根目录（与 `scripts/` 同级）
2. 检查 JSON 格式是否正确（可用 `jsonlint` 验证）
3. 运行 `python scripts/config_loader.py` 查看是否正确加载

---

## 📞 技术支持

如有其他问题，请参考各平台官方文档：

- DeepSeek 文档：https://platform.deepseek.com/api-docs/
- 豆包文档：https://www.volcengine.com/docs/82379/1099455
- 微信公众平台技术文档：https://developers.weixin.qq.com/doc/offiaccount/Getting_Started/Overview.html
