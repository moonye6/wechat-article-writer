# WeChat Official Account API Reference

This document provides reference information for integrating with WeChat Official Account API to submit article drafts.

## Authentication

WeChat Official Account API uses `access_token` for authentication.

### Get Access Token

```http
GET https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=APPID&secret=APPSECRET
```

**Parameters:**
- `grant_type`: Always `client_credential`
- `appid`: Your Official Account AppID
- `secret`: Your Official Account AppSecret

**Response:**
```json
{
  "access_token": "ACCESS_TOKEN",
  "expires_in": 7200
}
```

**Note:** Access tokens expire after 7200 seconds (2 hours). Cache and refresh as needed.

## Upload Images

Before creating a draft, upload all images to WeChat's media library.

### Upload Temporary Media

```http
POST https://api.weixin.qq.com/cgi-bin/media/upload?access_token=ACCESS_TOKEN&type=image
Content-Type: multipart/form-data

[Binary image data]
```

**Response:**
```json
{
  "media_id": "MEDIA_ID",
  "created_at": 1234567890
}
```

**Note:** Temporary media expires after 3 days.

### Upload Permanent Material

```http
POST https://api.weixin.qq.com/cgi-bin/material/add_material?access_token=ACCESS_TOKEN&type=image
Content-Type: multipart/form-data

[Binary image data]
```

**Response:**
```json
{
  "media_id": "MEDIA_ID",
  "url": "http://mmbiz.qpic.cn/..."
}
```

## Create Article Draft

### Add Draft (Single Article)

```http
POST https://api.weixin.qq.com/cgi-bin/draft/add?access_token=ACCESS_TOKEN
Content-Type: application/json

{
  "articles": [
    {
      "title": "Article Title",
      "author": "Author Name",
      "digest": "Article summary/description",
      "content": "HTML content with inline styles",
      "content_source_url": "https://example.com/source",
      "thumb_media_id": "COVER_IMAGE_MEDIA_ID",
      "need_open_comment": 0,
      "only_fans_can_comment": 0
    }
  ]
}
```

**Parameters:**
- `title`: Article title (required)
- `author`: Author name (optional)
- `digest`: Summary shown in article list (optional, auto-generated if empty)
- `content`: HTML content with inline styles (required)
- `content_source_url`: Original source URL (optional)
- `thumb_media_id`: Cover image media_id from upload API (required)
- `need_open_comment`: 0=disable comments, 1=enable comments
- `only_fans_can_comment`: 0=everyone, 1=only fans

**Response:**
```json
{
  "media_id": "DRAFT_MEDIA_ID",
  "errcode": 0,
  "errmsg": "ok"
}
```

### Get Draft List

```http
POST https://api.weixin.qq.com/cgi-bin/draft/batchget?access_token=ACCESS_TOKEN
Content-Type: application/json

{
  "offset": 0,
  "count": 20,
  "no_content": 1
}
```

## Image Requirements

### Cover Image (thumb_media_id)
- **Format:** JPG, PNG
- **Size:** Recommended 900 x 500 pixels
- **File size:** < 64 KB
- **Aspect ratio:** 16:9 or close to it

### Inline Images (in content HTML)
- **Format:** JPG, PNG
- **Size:** Recommended 1200 x 675 pixels (16:9)
- **File size:** 50-90 KB each
- **Best practice:** Optimize images before upload to reduce loading time

## Content HTML Guidelines

WeChat Official Account editor has specific requirements:

1. **No external CSS:** All styles must be inline (`style="..."`)
2. **No class/id attributes:** Remove all `class` and `id` attributes
3. **No external resources:** No external JS, CSS, or fonts
4. **Image embedding:** Use `<img>` tags with `src` pointing to WeChat media URLs
5. **Safe HTML:** Avoid potentially unsafe tags (`<script>`, `<iframe>`, etc.)

### Example Content Structure

```html
<section style="padding: 10px; box-sizing: border-box;">
  <h2 style="font-size: 22px; font-weight: bold; margin: 18px 0 10px; color: #333;">
    Section Title
  </h2>
  <p style="font-size: 16px; line-height: 1.8; margin: 10px 0; color: #333;">
    Paragraph content here...
  </p>
  <img src="http://mmbiz.qpic.cn/..." style="max-width: 100%; height: auto; display: block; margin: 15px auto;">
  <p style="font-size: 16px; line-height: 1.8; margin: 10px 0; color: #333;">
    More content...
  </p>
</section>
```

## Error Codes

Common error codes and solutions:

- `40001`: Invalid access_token → Refresh token
- `40003`: Invalid openid → Check openid format
- `40004`: Invalid media type → Use correct media type
- `40005`: Invalid file type → Check file format
- `40006`: Invalid file size → Reduce file size
- `41001`: Missing access_token → Include token in request
- `41002`: Missing appid → Include appid
- `41004`: Missing secret → Include secret
- `41005`: Missing media file → Attach file to request
- `42001`: access_token expired → Refresh token
- `45009`: Interface call limit → Wait and retry

## Rate Limits

- **Access token:** Request limit: 2000/day
- **Media upload:** 5000 images/day
- **Draft creation:** 100 drafts/day
- **API calls:** Most APIs limited to 5000 calls/minute

## Python Example

```python
import requests
import json

class WeChatAPI:
    def __init__(self, appid, secret):
        self.appid = appid
        self.secret = secret
        self.access_token = None
    
    def get_access_token(self):
        """Get access token"""
        url = f"https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid={self.appid}&secret={self.secret}"
        response = requests.get(url)
        data = response.json()
        self.access_token = data.get('access_token')
        return self.access_token
    
    def upload_image(self, image_path):
        """Upload image and return media_id"""
        url = f"https://api.weixin.qq.com/cgi-bin/material/add_material?access_token={self.access_token}&type=image"
        with open(image_path, 'rb') as f:
            files = {'media': f}
            response = requests.post(url, files=files)
        data = response.json()
        return data.get('media_id'), data.get('url')
    
    def create_draft(self, title, content, thumb_media_id, author='', digest=''):
        """Create article draft"""
        url = f"https://api.weixin.qq.com/cgi-bin/draft/add?access_token={self.access_token}"
        article = {
            "articles": [{
                "title": title,
                "author": author,
                "digest": digest,
                "content": content,
                "thumb_media_id": thumb_media_id,
                "need_open_comment": 0,
                "only_fans_can_comment": 0
            }]
        }
        response = requests.post(url, json=article)
        return response.json()

# Usage
api = WeChatAPI(appid='YOUR_APPID', secret='YOUR_SECRET')
api.get_access_token()

# Upload cover image
cover_media_id, cover_url = api.upload_image('cover.jpg')

# Upload inline images and replace in HTML
# ... (process images in HTML content)

# Create draft
result = api.create_draft(
    title='My Article Title',
    content='<section>HTML content here</section>',
    thumb_media_id=cover_media_id,
    author='Author Name'
)

print(f"Draft created: {result}")
```

## Additional Resources

- Official Documentation: https://developers.weixin.qq.com/doc/offiaccount/
- API Debugging Tool: https://mp.weixin.qq.com/debug/
- Community Forum: https://developers.weixin.qq.com/community/
