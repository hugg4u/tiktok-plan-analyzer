"""
Web Application
================
FastAPI server with WebSocket chat UI for the TikTok Travel Planner.
"""

import os
import uuid
import json
import asyncio
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

# App setup
app = FastAPI(title="TikTok Travel Planner")

# Serve static files
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    """Serve the main chat UI."""
    html_path = STATIC_DIR / "index.html"
    return HTMLResponse(content=html_path.read_text(encoding="utf-8"))


@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for chat with the AI agent."""
    await websocket.accept()

    # Import agent graph lazily
    from agent.graph import get_graph

    graph = get_graph()
    config = {"configurable": {"thread_id": session_id}}

    # Send welcome message
    await websocket.send_json({
        "type": "assistant",
        "content": (
            "🎬 Xin chào! Tôi là **TikTok Travel Planner**.\n\n"
            "Tôi có thể giúp bạn:\n"
            "- 📎 Phân tích video TikTok du lịch (gửi link)\n"
            "- 🔍 Quét tin nhắn TikTok tìm video\n"
            "- 📊 Ghi kết quả vào Google Sheets\n\n"
            "Hãy gửi link video TikTok hoặc cho tôi biết bạn cần gì!"
        ),
    })

    try:
        while True:
            # Receive user message
            data = await websocket.receive_text()

            try:
                msg = json.loads(data)
                user_message = msg.get("content", data)
            except json.JSONDecodeError:
                user_message = data

            # Send typing indicator
            await websocket.send_json({"type": "status", "content": "Đang xử lý..."})

            # Stream agent response
            try:
                async for event in graph.astream(
                    {"messages": [{"role": "user", "content": user_message}]},
                    config=config,
                    stream_mode="messages",
                ):
                    msg_obj, metadata = event
                    
                    # Send tool call status
                    if hasattr(msg_obj, "tool_calls") and msg_obj.tool_calls:
                        for tc in msg_obj.tool_calls:
                            await websocket.send_json({
                                "type": "tool_call",
                                "content": f"🔧 Đang gọi: {tc['name']}...",
                                "tool_name": tc["name"],
                            })

                    # Send tool results
                    elif msg_obj.type == "tool":
                        await websocket.send_json({
                            "type": "tool_result",
                            "content": f"✅ Kết quả từ tool",
                            "tool_name": msg_obj.name if hasattr(msg_obj, "name") else "",
                        })

                    # Send AI response chunks
                    elif msg_obj.type == "ai" and msg_obj.content:
                        if not (hasattr(msg_obj, "tool_calls") and msg_obj.tool_calls):
                            await websocket.send_json({
                                "type": "assistant",
                                "content": msg_obj.content,
                            })

            except Exception as e:
                await websocket.send_json({
                    "type": "error",
                    "content": f"❌ Lỗi xử lý: {str(e)}",
                })

            # Send done signal
            await websocket.send_json({"type": "done"})

    except WebSocketDisconnect:
        pass


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "TikTok Travel Planner"}


def main():
    """Run the web server."""
    import uvicorn

    host = os.getenv("WEB_HOST", "0.0.0.0")
    port = int(os.getenv("WEB_PORT", "8000"))

    print(f"\n🎬 TikTok Travel Planner")
    print(f"🌐 http://localhost:{port}")
    print(f"{'=' * 40}\n")

    uvicorn.run(app, host=host, port=port, reload=False)


if __name__ == "__main__":
    main()
