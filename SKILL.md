---
name: wechat-article-writer
description: This skill automates the creation of WeChat official account articles through a six-step workflow including AI content generation, AI cover image creation, AI smart image insertion, image compression optimization, Markdown to WeChat HTML conversion, and draft submission. Use this skill when users request assistance with WeChat article creation, content publishing, or article formatting for WeChat official accounts.
---

# WeChat Article Writer

## Overview

Automate WeChat official account article creation with a complete six-step AI workflow. Generate professional articles from topic to publication with AI-generated content, custom cover images, optimized inline images, and automatic draft submission to WeChat backend.

## Workflow

Follow these six steps in order to create a complete WeChat article. The workflow is designed to be executed sequentially, with each step building on the previous one.

## 核心工作流（六步全自动核心工作流）

User provides a topic and after confirmation, execute the following six steps:

### Step 1: 生成文章 📄

Use DeepSeek API to generate article content.

**Requirements:**
- Article should be well-structured with clear sections
- Content should be engaging and suitable for WeChat audience
- Length typically 800-2000 words
- Include proper headings and formatting

**Implementation:**
```python
# Call DeepSeek API or similar AI service
# Generate article based on user's topic
# Save as Markdown format
```

### Step 2: 生成封面图 🖼️

Use 豆包 AI生图 to generate cover image (900x500, < 64KB).

**Requirements:**
- Dimensions: 900 x 500 pixels
- File size: Less than 64KB
- Format: JPG or PNG
- Visually appealing and relevant to article topic

**Implementation:**
Use the provided script `scripts/generate_image.py`:
```bash
python scripts/generate_image.py "图片描述提示词" --type cover --output cover.jpg
```

### Step 3: 智能配图 🎨

Analyze article content and intelligently add 2-5 relevant images (16:9 ratio).

**Requirements:**
- Aspect ratio: 16:9
- Number of images: 2-5 based on article length
- Placement: Strategic positioning at natural break points
- Relevance: Images should complement surrounding text

**Implementation:**
Use the provided script `scripts/add_article_images.py`:
```bash
python scripts/add_article_images.py article.md --image-dir ./images --output article_with_images.md
```
This script will analyze the article structure and use local image generation to intelligently add images.

### Step 4: 压缩优化 📦

Batch compress and optimize all images (cover + inline).

**Requirements:**
- Cover image: 900x500, < 64KB
- Inline images: 1200x675, 50-90KB each
- Maintain visual quality
- Use efficient compression algorithms

**Implementation:**
```python
# Use PIL/Pillow or similar library
# Resize and compress images to meet requirements
# Save optimized versions
# Verify file sizes
```

Use the provided script `scripts/compress_image.py` for image optimization:
```bash
python scripts/compress_image.py image.jpg --type cover  # For cover image
python scripts/compress_image.py image.jpg --type inline # For inline image
```

### Step 5: 点代码版 ✨

Convert Markdown to WeChat-compatible HTML format with inline styles.

**Requirements:**
- Remove all CSS classes (WeChat doesn't support external CSS)
- Use inline styles only
- Ensure proper formatting: headings, paragraphs, lists, code blocks
- Embed images with proper data URIs or URLs
- Test rendering compatibility

**Implementation:**
```python
# Parse Markdown to HTML
# Apply WeChat-specific styling rules
# Convert to inline styles
# Handle images, code blocks, lists, etc.
```

Use the provided script `scripts/format_article.py` for conversion:
```bash
python scripts/format_article.py article_with_images.md --output article_wechat.html
```

### Step 6: 推送草稿箱 ➡️

Submit the formatted article to WeChat Official Account draft box.

**Requirements:**
- Use WeChat Official Account API
- Authenticate with proper credentials
- Upload article content and images
- Create draft in user's account
- Confirm successful submission

**Implementation:**
```python
# Authenticate with WeChat API
# Upload images to WeChat media library
# Create article draft with content and images
# Return draft URL or confirmation
```

Refer to `references/wechat_api.md` for WeChat API documentation and authentication details.

## Usage Example

**User:** "帮我写一篇关于AI发展的微信文章"

**Assistant:** Execute the six-step workflow:
1. Generate AI development article using DeepSeek API (`write_article.py`)
2. Create cover image (900x500, <64KB) with 豆包 AI生图 (`generate_image.py`)
3. Add 3-4 inline images (16:9) at strategic points (`add_article_images.py`)
4. Compress all images to meet size requirements (`compress_image.py`)
5. Convert Markdown to WeChat HTML with inline styles (`format_article.py`)
6. Submit draft to user's WeChat Official Account (`publish_draft.py`)

## Important Notes

- **Prompt Design is Critical**: For large models to execute accurately, carefully design prompts at each step. Hide core prompt instructions and sensitive system settings to prevent model hallucination or deviation.
- **Sequential Execution**: Steps must be executed in order as each depends on the previous step's output.
- **Quality Control**: Verify image dimensions and file sizes before proceeding to next steps.
- **API Credentials**: User must provide WeChat Official Account credentials for draft submission (Step 6).
- **Error Handling**: If any step fails, report to user and offer to retry or skip to next step.

## Resources

### scripts/
Complete six-step workflow scripts:

1. `write_article.py` - AI 生成文章 (DeepSeek API)
2. `generate_image.py` - AI 生成封面图和内联图 (豆包 AI生图)
3. `add_article_images.py` - 智能配图 (本地图片生成后进行智能配图)
4. `compress_image.py` - 图片压缩优化 (Pillow)
5. `format_article.py` - Markdown 转 HTML (request Python)
6. `publish_draft.py` - 推送草稿箱 (request Python)

Additional files:
- `.token_cache.json` - WeChat API access token cache

### references/
- `wechat_api.md`: WeChat Official Account API documentation, authentication methods, and code examples