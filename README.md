# 🎬 TikTok Plan Analyzer

> AI Agent sử dụng MCP (Model Context Protocol) để phân tích video TikTok từ tin nhắn và ghi kết quả vào Google Sheets.

## 📋 Tổng Quan

Hệ thống tự động:
1. **Đọc** dữ liệu export từ TikTok (JSON) → trích xuất URLs video từ DMs
2. **Phân tích** metadata video bằng `yt-dlp` + AI analysis
3. **Ghi** kết quả phân tích vào Google Sheets

## 🏗️ Kiến Trúc

```
┌─────────────────────────────────────────────────┐
│              AI Agent (LangGraph)                │
│         Orchestrates the entire pipeline         │
├─────────────┬───────────────┬───────────────────┤
│ MCP Server  │  MCP Server   │    MCP Server     │
│ TikTok Data │ Video Analysis│  Google Sheets    │
│             │  (yt-dlp+AI)  │   (gspread)       │
└─────────────┴───────────────┴───────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Google Cloud Service Account credentials
- TikTok data export (JSON format)

### Installation

```bash
# Clone & setup
cd tiktok-plan-analyzer
python -m venv .venv
.venv\Scripts\activate    # Windows
pip install -e .
```

### Configuration

1. Copy `.env.example` → `.env` và điền thông tin
2. Đặt file Google credentials vào `credentials/`
3. Đặt file TikTok export JSON vào `data/`

### Run

```bash
# Chạy AI Agent
python scripts/run_agent.py

# Hoặc chạy MCP servers riêng lẻ
python scripts/run_mcp_servers.py
```

## 📁 Cấu Trúc Dự Án

```
tiktok-plan-analyzer/
├── mcp_servers/          # 3 MCP Server implementations
├── agent/                # LangGraph AI Agent
├── models/               # Pydantic data models
├── utils/                # Configuration & logging
├── scripts/              # CLI entry points
└── tests/                # Unit tests
```

## 📄 License

MIT
