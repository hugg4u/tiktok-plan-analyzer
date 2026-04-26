"""
Video Analysis MCP Server (MCP #2)
===================================
Extract metadata, analyze images, and summarize TikTok videos.

Tools:
- get_video_metadata: Extract metadata via yt-dlp
- batch_get_metadata: Batch metadata extraction
- analyze_images: Analyze slideshow images using Ollama vision
- analyze_video_content: Structured engagement analysis
"""

import json
import base64
import httpx
from typing import Optional

from fastmcp import FastMCP

mcp = FastMCP("VideoAnalysisServer")

OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_VISION_MODEL = "llama3.2-vision:11b"
OLLAMA_TEXT_MODEL = "llama3.2:8b"


def _extract_metadata(url: str) -> dict:
    """Extract metadata from a TikTok video URL using yt-dlp."""
    import yt_dlp

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                "url": url,
                "title": info.get("title", "N/A"),
                "description": info.get("description", "N/A"),
                "uploader": info.get("uploader", "N/A"),
                "uploader_id": info.get("uploader_id", "N/A"),
                "view_count": info.get("view_count", 0),
                "like_count": info.get("like_count", 0),
                "comment_count": info.get("comment_count", 0),
                "repost_count": info.get("repost_count", 0),
                "duration": info.get("duration", 0),
                "upload_date": info.get("upload_date", "N/A"),
                "thumbnail": info.get("thumbnail", ""),
                "tags": info.get("tags", []),
                "track": info.get("track", "N/A"),
                "artist": info.get("artist", "N/A"),
                "status": "success",
            }
    except Exception as e:
        return {"url": url, "status": "error", "error": str(e)}


@mcp.tool()
async def get_video_metadata(video_url: str) -> str:
    """Extract metadata from a TikTok video URL using yt-dlp.

    Args:
        video_url: The TikTok video URL.

    Returns:
        JSON with title, views, likes, duration, hashtags, music, etc.
    """
    result = _extract_metadata(video_url)
    return json.dumps(result, ensure_ascii=False, indent=2)


@mcp.tool()
async def batch_get_metadata(video_urls_json: str) -> str:
    """Extract metadata for multiple TikTok videos.

    Args:
        video_urls_json: JSON array of video URLs.

    Returns:
        JSON array of metadata for each video.
    """
    try:
        urls = json.loads(video_urls_json)
    except json.JSONDecodeError:
        return '{"error": "Invalid JSON array"}'

    results = [_extract_metadata(url.strip()) for url in urls]
    return json.dumps(results, ensure_ascii=False, indent=2)


@mcp.tool()
async def analyze_images(image_urls_json: str, context: str = "") -> str:
    """Analyze slideshow images from a TikTok video using Ollama vision model.

    Downloads each image and sends to llama3.2-vision for analysis.

    Args:
        image_urls_json: JSON array of image URLs to analyze.
        context: Additional context about what to look for (e.g., destination name).

    Returns:
        JSON with analysis for each image and overall summary.
    """
    try:
        image_urls = json.loads(image_urls_json)
    except json.JSONDecodeError:
        return '{"error": "Invalid JSON array"}'

    prompt = (
        f"Hãy phân tích chi tiết hình ảnh này về du lịch/điểm đến. "
        f"Mô tả: địa điểm, đồ ăn, quang cảnh, và bất kỳ thông tin hữu ích nào. "
        f"Trả lời bằng tiếng Việt."
    )
    if context:
        prompt += f"\nBối cảnh: {context}"

    analyses = []
    async with httpx.AsyncClient(timeout=120.0) as client:
        for url in image_urls[:10]:  # Max 10 images
            try:
                # Download image
                img_response = await client.get(url)
                if img_response.status_code != 200:
                    analyses.append({"url": url, "error": "Cannot download image"})
                    continue

                img_b64 = base64.b64encode(img_response.content).decode("utf-8")

                # Send to Ollama vision
                response = await client.post(
                    f"{OLLAMA_BASE_URL}/api/generate",
                    json={
                        "model": OLLAMA_VISION_MODEL,
                        "prompt": prompt,
                        "images": [img_b64],
                        "stream": False,
                    },
                )
                result = response.json()
                analyses.append({
                    "url": url,
                    "analysis": result.get("response", ""),
                })
            except Exception as e:
                analyses.append({"url": url, "error": str(e)})

    return json.dumps({
        "total_images": len(image_urls),
        "analyzed": len([a for a in analyses if "analysis" in a]),
        "results": analyses,
    }, ensure_ascii=False, indent=2)


@mcp.tool()
async def summarize_video_content(
    metadata_json: str,
    comments_json: str = "[]",
    search_results_json: str = "[]",
) -> str:
    """Generate a comprehensive AI summary of a TikTok travel video.

    Combines video metadata, comments, and web search results to produce
    a travel-focused analysis with ratings and tips.

    Args:
        metadata_json: JSON string of video metadata.
        comments_json: JSON string of top comments.
        search_results_json: JSON string of web search results about the destination.

    Returns:
        JSON with structured summary, ratings, tips, and warnings.
    """
    try:
        metadata = json.loads(metadata_json)
        comments = json.loads(comments_json) if comments_json else []
        search_results = json.loads(search_results_json) if search_results_json else []
    except json.JSONDecodeError:
        return '{"error": "Invalid JSON input"}'

    # Build prompt for LLM
    comments_text = ""
    if isinstance(comments, dict):
        comments_list = comments.get("comments", [])
    else:
        comments_list = comments

    if comments_list:
        top_comments = comments_list[:20]
        comments_text = "\n".join(
            f"- {c.get('username', '?')}: {c.get('text', '')}" for c in top_comments
        )

    search_text = ""
    if search_results:
        search_text = "\n".join(
            f"- {r.get('title', '')}: {r.get('body', '')}" for r in search_results[:10]
        )

    prompt = f"""Phân tích video TikTok du lịch sau và tạo đánh giá chi tiết bằng tiếng Việt.

## Thông tin video:
- Tiêu đề: {metadata.get('title', 'N/A')}
- Mô tả: {metadata.get('description', 'N/A')}
- Người đăng: {metadata.get('uploader', 'N/A')}
- Lượt xem: {metadata.get('view_count', 0):,}
- Lượt thích: {metadata.get('like_count', 0):,}
- Bình luận: {metadata.get('comment_count', 0):,}
- Thời lượng: {metadata.get('duration', 0)}s
- Hashtags: {', '.join(metadata.get('tags', []))}

## Top bình luận:
{comments_text if comments_text else 'Không có dữ liệu'}

## Thông tin từ web:
{search_text if search_text else 'Không có dữ liệu'}

## Yêu cầu:
Trả lời dưới dạng JSON với các trường:
- "summary": Tóm tắt nội dung video (2-3 câu)
- "destinations": Danh sách điểm đến/quán được nhắc đến
- "rating": Đánh giá tổng quan (1-5 sao) dựa trên comments + thông tin web
- "highlights": Điểm nổi bật
- "warnings": Lưu ý khi đến (giá cả, đông đúc, thời tiết, lừa đảo...)
- "tips": Mẹo du lịch hữu ích
- "sentiment": Cảm nhận chung từ comments (tích cực/tiêu cực/trung lập)
"""

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": OLLAMA_TEXT_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                },
            )
            result = response.json()
            ai_response = result.get("response", "{}")

            try:
                parsed = json.loads(ai_response)
            except json.JSONDecodeError:
                parsed = {"raw_response": ai_response}

            return json.dumps({
                "video_url": metadata.get("url", ""),
                "analysis": parsed,
            }, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})


@mcp.tool()
async def analyze_video_content(video_metadata_json: str) -> str:
    """Generate engagement metrics analysis from video metadata.

    Args:
        video_metadata_json: JSON string of video metadata.

    Returns:
        Structured analysis with engagement rate and level.
    """
    try:
        metadata = json.loads(video_metadata_json)
    except json.JSONDecodeError:
        return '{"error": "Invalid JSON"}'

    if metadata.get("status") == "error":
        return json.dumps({"error": metadata.get("error", "Unknown error")})

    views = metadata.get("view_count", 0)
    likes = metadata.get("like_count", 0)
    comments = metadata.get("comment_count", 0)

    engagement_rate = ((likes + comments) / views * 100) if views > 0 else 0

    if engagement_rate > 10:
        level = "🔥 Viral"
    elif engagement_rate > 5:
        level = "📈 High"
    elif engagement_rate > 2:
        level = "📊 Medium"
    else:
        level = "📉 Low"

    description = metadata.get("description", "")
    hashtags = [w for w in description.split() if w.startswith("#")]

    duration = metadata.get("duration", 0)
    duration_str = f"{duration // 60}m {duration % 60}s" if duration else "N/A"

    analysis = {
        "title": metadata.get("title", "N/A"),
        "creator": metadata.get("uploader", "N/A"),
        "creator_id": metadata.get("uploader_id", "N/A"),
        "duration": duration_str,
        "views": f"{views:,}",
        "likes": f"{likes:,}",
        "comments": f"{comments:,}",
        "engagement_rate": f"{engagement_rate:.2f}%",
        "engagement_level": level,
        "hashtags": hashtags if hashtags else metadata.get("tags", []),
        "music": f"{metadata.get('track', 'N/A')} - {metadata.get('artist', 'N/A')}",
        "upload_date": metadata.get("upload_date", "N/A"),
        "url": metadata.get("url", ""),
    }

    return json.dumps(analysis, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    mcp.run()
