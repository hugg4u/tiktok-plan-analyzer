"""
Playwright Browser MCP Server (MCP #5)
=======================================
Browser automation for TikTok DMs and comment extraction.

Tools:
- login_tiktok: Open TikTok login page for manual login, save cookies
- scan_dm_messages: Scan DMs for video links related to a destination
- extract_top_comments: Extract top comments from a TikTok video
- save_cookies / load_cookies: Manage browser session
"""

import json
import asyncio
from pathlib import Path
from typing import Optional

from fastmcp import FastMCP

mcp = FastMCP("PlaywrightBrowserServer")

# Default cookies path
COOKIES_PATH = Path("./data/tiktok_cookies.json")

# Shared browser state
_browser = None
_context = None
_page = None


async def _get_browser():
    """Get or create a persistent browser instance."""
    global _browser, _context, _page
    if _browser is None:
        from playwright.async_api import async_playwright
        pw = await async_playwright().start()
        _browser = await pw.chromium.launch(headless=False)
        _context = await _browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        # Load cookies if available
        if COOKIES_PATH.exists():
            cookies = json.loads(COOKIES_PATH.read_text(encoding="utf-8"))
            await _context.add_cookies(cookies)
        _page = await _context.new_page()
    return _page


@mcp.tool()
async def login_tiktok() -> str:
    """Open TikTok in browser for manual login.
    After you login manually, call save_cookies to persist the session.

    Returns:
        Status message with instructions.
    """
    page = await _get_browser()
    await page.goto("https://www.tiktok.com/login", wait_until="domcontentloaded")
    await asyncio.sleep(3)

    return (
        "🌐 Trình duyệt đã mở trang đăng nhập TikTok.\n"
        "👉 Hãy đăng nhập thủ công trong cửa sổ trình duyệt.\n"
        "👉 Sau khi đăng nhập xong, gọi tool 'save_cookies' để lưu phiên."
    )


@mcp.tool()
async def save_cookies() -> str:
    """Save current browser cookies to file for future sessions.

    Returns:
        Status message.
    """
    global _context
    if _context is None:
        return "❌ Chưa mở trình duyệt. Gọi login_tiktok trước."

    cookies = await _context.cookies()
    COOKIES_PATH.parent.mkdir(parents=True, exist_ok=True)
    COOKIES_PATH.write_text(
        json.dumps(cookies, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return f"✅ Đã lưu {len(cookies)} cookies vào {COOKIES_PATH}"


@mcp.tool()
async def scan_dm_messages(
    contact_name: str,
    keyword: str,
    max_scroll: int = 10,
) -> str:
    """Scan TikTok DMs with a contact to find video links related to a keyword.

    Args:
        contact_name: The contact/username to search DMs with.
        keyword: Destination or keyword to filter messages (e.g., "Đà Lạt").
        max_scroll: Maximum number of scroll actions to load messages.

    Returns:
        JSON array of found video URLs with context.
    """
    page = await _get_browser()

    # Navigate to TikTok messages
    await page.goto("https://www.tiktok.com/messages", wait_until="domcontentloaded")
    await asyncio.sleep(3)

    # Search for the contact
    try:
        search_input = page.locator('[data-e2e="search-user-input"], input[placeholder]').first
        await search_input.click()
        await search_input.fill(contact_name)
        await asyncio.sleep(2)

        # Click on the first matching contact
        contact = page.locator(f'text="{contact_name}"').first
        await contact.click()
        await asyncio.sleep(2)
    except Exception as e:
        return json.dumps({"error": f"Không tìm thấy liên hệ '{contact_name}': {str(e)}"})

    # Scroll to load more messages and collect video links
    video_urls = []
    for _ in range(max_scroll):
        # Get page content
        content = await page.content()

        # Find TikTok video links in the page
        links = await page.locator('a[href*="tiktok.com"]').all()
        for link in links:
            try:
                href = await link.get_attribute("href")
                text = await link.inner_text()
                if href and "/video/" in href:
                    # Check if related to keyword
                    parent_text = await link.evaluate(
                        "el => el.closest('[class]')?.textContent || ''"
                    )
                    if keyword.lower() in parent_text.lower() or keyword.lower() in text.lower():
                        video_urls.append({
                            "url": href,
                            "context": parent_text[:200],
                        })
            except Exception:
                continue

        # Scroll up to load older messages
        await page.keyboard.press("PageUp")
        await asyncio.sleep(1)

    # Deduplicate
    seen = set()
    unique = []
    for v in video_urls:
        if v["url"] not in seen:
            seen.add(v["url"])
            unique.append(v)

    if not unique:
        return json.dumps({
            "message": f"Không tìm thấy video liên quan đến '{keyword}' trong DMs với '{contact_name}'",
            "videos": [],
        }, ensure_ascii=False)

    return json.dumps({
        "message": f"Tìm thấy {len(unique)} video liên quan đến '{keyword}'",
        "videos": unique,
    }, ensure_ascii=False, indent=2)


@mcp.tool()
async def extract_top_comments(
    video_url: str,
    limit: int = 30,
) -> str:
    """Extract top comments from a TikTok video page.

    Args:
        video_url: URL of the TikTok video.
        limit: Maximum number of comments to extract (default 30).

    Returns:
        JSON array of comments with username, text, and likes.
    """
    page = await _get_browser()

    await page.goto(video_url, wait_until="domcontentloaded")
    await asyncio.sleep(4)

    comments = []

    # Scroll to load comments
    scroll_count = min(limit // 5, 15)
    for _ in range(scroll_count):
        await page.keyboard.press("End")
        await asyncio.sleep(1.5)

    # Extract comments from the page
    try:
        comment_elements = await page.locator(
            '[data-e2e="comment-level-1"], '
            '[class*="CommentItem"], '
            '[class*="comment-item"]'
        ).all()

        for elem in comment_elements[:limit]:
            try:
                username = ""
                text = ""
                likes = ""

                # Try to get username
                user_el = elem.locator(
                    '[data-e2e="comment-username-1"], '
                    '[class*="UserName"], '
                    'a[href*="/@"]'
                ).first
                try:
                    username = await user_el.inner_text()
                except Exception:
                    pass

                # Try to get comment text
                text_el = elem.locator(
                    '[data-e2e="comment-level-1"] > span, '
                    '[class*="CommentText"], '
                    'p, span'
                ).first
                try:
                    text = await text_el.inner_text()
                except Exception:
                    text = await elem.inner_text()

                # Try to get like count
                like_el = elem.locator(
                    '[data-e2e="comment-like-count"], '
                    '[class*="like-count"], '
                    '[class*="LikeCount"]'
                ).first
                try:
                    likes = await like_el.inner_text()
                except Exception:
                    pass

                if text.strip():
                    comments.append({
                        "username": username.strip(),
                        "text": text.strip()[:500],
                        "likes": likes.strip(),
                    })
            except Exception:
                continue
    except Exception as e:
        return json.dumps({"error": f"Lỗi trích xuất comments: {str(e)}"})

    return json.dumps({
        "video_url": video_url,
        "total_comments": len(comments),
        "comments": comments,
    }, ensure_ascii=False, indent=2)


@mcp.tool()
async def close_browser() -> str:
    """Close the browser instance.

    Returns:
        Status message.
    """
    global _browser, _context, _page
    if _browser:
        await _browser.close()
        _browser = None
        _context = None
        _page = None
        return "✅ Đã đóng trình duyệt."
    return "ℹ️ Trình duyệt chưa được mở."


if __name__ == "__main__":
    mcp.run()
