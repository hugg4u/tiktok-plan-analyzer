# 🎬 TikTok Travel Planner - Hướng Dẫn Xây Dựng Dự Án

## 1. Tổng Quan Dự Án

**Mục tiêu**: Xây dựng AI Agent phân tích video TikTok về du lịch/điểm đến, tự động trích xuất thông tin và ghi vào Google Sheets.

**Tính năng chính**:
- Chat với agent qua **Web UI** (FastAPI + WebSocket)
- Nhận link TikTok hoặc tự truy cập TikTok DMs bằng **Playwright**
- Phân tích video/ảnh bằng **Ollama** (`llama3.2-vision:11b`)
- Lấy **top comments** từ video TikTok
- **Tìm kiếm web** thông tin về địa điểm được nhắc đến
- Ghi kết quả vào **Google Sheets** (tự đọc cấu trúc cột)
- Giao tiếp **tiếng Việt**

---

## 2. Cấu Hình Phần Cứng

| Thông số | Giá trị |
|----------|---------|
| CPU | Intel i5-13400F |
| RAM | 32GB DDR4 |
| GPU | **NVIDIA RTX 3060 - 12GB VRAM** |
| Storage | 1.36TB |
| OS | Windows 11 Pro |

**Ollama Models**:
- `llama3.2-vision:11b` (~7-8GB VRAM) → Phân tích ảnh/video
- `llama3.2:8b` (~5GB VRAM) → Text processing, tóm tắt, đánh giá

---

## 3. Kiến Trúc Hệ Thống

```
┌─────────────────────────────────────────────────────────┐
│                    Web UI (Chat)                        │
│              FastAPI + WebSocket + HTML/JS              │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│              AI Agent (LangGraph Orchestrator)           │
│         Điều phối toàn bộ pipeline xử lý                │
│         LLM: Ollama llama3.2-vision / llama3.2          │
├─────────┬──────────┬──────────┬──────────┬──────────────┤
│ MCP #1  │ MCP #2   │ MCP #3   │ MCP #4   │ MCP #5      │
│ TikTok  │ Video    │ Google   │ Web      │ Playwright   │
│ Data    │ Analysis │ Sheets   │ Search   │ Browser      │
│ Parser  │ (yt-dlp  │ (gspread)│(DuckDuck │ (TikTok DMs │
│         │ +vision) │          │ Go)      │ + Comments)  │
└─────────┴──────────┴──────────┴──────────┴──────────────┘
```

---

## 4. MCP Servers Chi Tiết

### MCP #1: TikTok Data Parser
- `load_tiktok_data(file_path)` — Parse file JSON export
- `extract_video_urls(sender?)` — Trích xuất URLs video
- `filter_messages_by_date(start, end)` — Lọc theo ngày

### MCP #2: Video Analysis
- `get_video_metadata(url)` — yt-dlp lấy metadata (title, views, likes, duration, hashtags...)
- `analyze_images(image_urls)` — llama3.2-vision phân tích ảnh slideshow
- `summarize_video(metadata)` — Tóm tắt nội dung video
- `evaluate_destination(info)` — Đánh giá điểm đến du lịch

### MCP #3: Google Sheets
- `read_sheet_structure(spreadsheet, sheet)` — Đọc cấu trúc cột hiện có
- `append_rows(spreadsheet, sheet, data)` — Ghi dữ liệu mới
- `update_row(spreadsheet, row, data)` — Cập nhật row
- `get_sheet_stats(spreadsheet)` — Thống kê

### MCP #4: Web Search
- `search_destination(query)` — Tìm thông tin điểm đến trên web (DuckDuckGo)
- `search_restaurant(name, location)` — Tìm thông tin quán ăn/nhà hàng
- `get_destination_reviews(place)` — Lấy đánh giá từ nhiều nguồn

### MCP #5: Playwright Browser
- `login_tiktok(credentials)` — Đăng nhập TikTok (manual/saved cookies)
- `scan_dm_messages(contact, keyword)` — Quét DMs tìm video liên quan đến địa điểm
- `extract_top_comments(video_url, limit=50)` — Lấy top comments từ video
- `take_screenshot(url)` — Chụp ảnh trang cho vision analysis

---

## 5. Luồng Xử Lý (Agent Workflow)

### Kịch bản A: User gửi link video trực tiếp

```
User (Web UI): "Phân tích video này: https://tiktok.com/..."
    │
    ▼
[1] Agent nhận link → gọi MCP #2 get_video_metadata(url)
    │
    ▼
[2] Agent gọi MCP #5 extract_top_comments(url, limit=50)
    │
    ▼
[3] Nếu video là slideshow ảnh → gọi MCP #2 analyze_images()
    │
    ▼
[4] Trích xuất tên địa điểm/quán từ metadata + comments
    │
    ▼
[5] Agent gọi MCP #4 search_destination() cho từng địa điểm
    │
    ▼
[6] Agent tổng hợp: tóm tắt video + đánh giá + lưu ý
    │
    ▼
[7] Agent hỏi user: "Ghi vào sheet nào? Tab nào?"
    │
    ▼
[8] Agent gọi MCP #3 read_sheet_structure() → append_rows()
    │
    ▼
[9] Trả kết quả cho user qua Web UI
```

### Kịch bản B: Quét DMs tìm video

```
User: "Tìm video về Đà Lạt trong tin nhắn với @abc"
    │
    ▼
[1] Agent gọi MCP #5 login_tiktok() (nếu chưa login)
    │
    ▼
[2] Agent gọi MCP #5 scan_dm_messages("abc", "Đà Lạt")
    │
    ▼
[3] Trả về danh sách video URLs tìm thấy
    │
    ▼
[4] Với mỗi video → chạy pipeline giống Kịch bản A (bước 1-9)
```

---

## 6. Cấu Trúc Dự Án

```
tiktok-plan-analyzer/
├── pyproject.toml
├── .env.example / .env
├── GUIDE.md                          ← File này
│
├── mcp_servers/
│   ├── tiktok_data_server.py         # MCP #1: Parse JSON export
│   ├── video_analysis_server.py      # MCP #2: yt-dlp + vision
│   ├── google_sheets_server.py       # MCP #3: Google Sheets
│   ├── web_search_server.py          # MCP #4: DuckDuckGo search
│   └── playwright_server.py          # MCP #5: Browser automation
│
├── agent/
│   ├── graph.py                      # LangGraph agent workflow
│   ├── state.py                      # Agent state schema
│   ├── nodes.py                      # Processing nodes
│   └── prompts.py                    # System prompts (tiếng Việt)
│
├── web/
│   ├── app.py                        # FastAPI server + WebSocket
│   ├── static/
│   │   ├── index.html                # Chat UI
│   │   ├── styles.css                # Styling
│   │   └── app.js                    # WebSocket client
│   └── templates/                    # Jinja2 templates (nếu cần)
│
├── models/                           # Pydantic schemas
├── utils/                            # Config, logger
├── data/                             # TikTok JSON exports
├── credentials/                      # Google service account
├── scripts/                          # CLI entry points
└── tests/
```

---

## 7. Dependencies

```
# MCP
mcp>=1.0.0
fastmcp>=2.0.0

# AI / LLM
langchain>=0.3.0
langgraph>=0.2.0
langchain-ollama>=0.2.0

# Video / TikTok
yt-dlp>=2024.0.0

# Browser automation
playwright>=1.40.0

# Google Sheets
gspread>=6.0.0
google-auth>=2.0.0

# Web search
duckduckgo-search>=6.0.0

# Web UI
fastapi>=0.110.0
uvicorn>=0.27.0
websockets>=12.0

# Data
pandas>=2.0.0
pydantic>=2.0.0

# Utils
python-dotenv>=1.0.0
rich>=13.0.0
```

---

## 8. Setup Từng Bước

### Bước 1: Cài đặt Ollama + Models
```bash
# Cài Ollama (nếu chưa có)
# Download từ https://ollama.com

# Pull models cần thiết
ollama pull llama3.2-vision:11b
ollama pull llama3.2:8b
```

### Bước 2: Setup Google Cloud (Hướng dẫn chi tiết)
```
1. Vào https://console.cloud.google.com
2. Tạo project mới: "TikTok Travel Planner"
3. Enable APIs:
   - Google Sheets API
   - Google Drive API
4. Tạo Service Account:
   - IAM & Admin → Service Accounts → Create
   - Tên: "tiktok-analyzer"
   - Role: Editor
   - Create Key → JSON → Download
5. Đặt file JSON vào: credentials/service_account.json
6. Share Google Sheet với email service account (Editor permission)
```

### Bước 3: Setup Python Environment
```bash
cd tiktok-plan-analyzer
python -m venv .venv
.venv\Scripts\activate
pip install -e .

# Cài Playwright browsers
playwright install chromium
```

### Bước 4: Cấu hình .env
```bash
cp .env.example .env
# Sửa file .env với thông tin của bạn
```

### Bước 5: Chạy
```bash
# Start Web UI + Agent
python web/app.py

# Mở browser: http://localhost:8000
```

---

## 9. Web UI Design

Giao diện chat đơn giản nhưng hiệu quả:

```
┌──────────────────────────────────────────┐
│  🎬 TikTok Travel Planner               │
├──────────────────────────────────────────┤
│                                          │
│  🤖 Xin chào! Tôi có thể giúp bạn:     │
│     - Phân tích video TikTok du lịch     │
│     - Tìm thông tin điểm đến             │
│     - Ghi kết quả vào Google Sheets      │
│                                          │
│  👤 Phân tích video này:                 │
│     https://tiktok.com/@abc/video/123    │
│                                          │
│  🤖 Đang phân tích...                   │
│     📊 Metadata: Đà Lạt Coffee Tour     │
│     👁 Views: 1.2M | ❤ Likes: 50K       │
│     💬 Top comments đã trích xuất        │
│     🔍 Đang tìm kiếm thông tin...       │
│     ✅ Đã ghi vào Google Sheets!         │
│                                          │
│  👤 Ghi vào sheet "Du Lịch 2024" tab    │
│     "Đà Lạt"                             │
│                                          │
├──────────────────────────────────────────┤
│  [Nhập tin nhắn...]            [Gửi 📤] │
└──────────────────────────────────────────┘
```

---

## 10. Quy Trình Phát Triển (Phases)

### Phase 1: Foundation ✅
- [x] Project structure
- [x] Pydantic models
- [x] Config & Logger
- [ ] Setup .env & Google credentials

### Phase 2: MCP Servers
- [ ] MCP #1: TikTok Data Parser (đã có draft)
- [ ] MCP #2: Video Analysis (yt-dlp + vision)
- [ ] MCP #3: Google Sheets (đã có draft)
- [ ] MCP #4: Web Search (DuckDuckGo)
- [ ] MCP #5: Playwright Browser (TikTok DMs + Comments)

### Phase 3: AI Agent
- [ ] LangGraph state & nodes
- [ ] Agent graph workflow
- [ ] System prompts (tiếng Việt)
- [ ] MCP client integration

### Phase 4: Web UI
- [ ] FastAPI WebSocket backend
- [ ] Chat UI (HTML/CSS/JS)
- [ ] Streaming responses
- [ ] Session management

### Phase 5: Testing & Polish
- [ ] Unit tests
- [ ] End-to-end test với video thực
- [ ] Error handling & retry logic
- [ ] UI polish

---

## 11. Lưu Ý Quan Trọng

### TikTok Anti-Bot
- Playwright cần dùng **stealth mode** để tránh bị phát hiện
- Nên lưu cookies sau khi login thủ công lần đầu
- Không nên quét quá nhiều trong thời gian ngắn
- Cân nhắc dùng `playwright-stealth` package

### Google Sheets Rate Limit
- Google Sheets API có giới hạn: 300 requests/phút
- Nên batch writes thay vì ghi từng row

### Ollama Performance
- llama3.2-vision:11b cần ~8GB VRAM → còn ~4GB cho OS/apps
- Không chạy đồng thời 2 model lớn
- First load sẽ chậm, các lần sau nhanh hơn (model cached)

### Privacy & Security
- KHÔNG lưu TikTok password vào file
- Dùng cookie-based auth sau khi login thủ công
- Google credentials phải nằm trong .gitignore
