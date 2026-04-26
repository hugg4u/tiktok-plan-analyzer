# TikTok Plan Analyzer - Dự Án Phân Tích Video từ Tin Nhắn TikTok

## Mô tả dự án

Xây dựng hệ thống AI Agent sử dụng MCP (Model Context Protocol) để:
1. **Trích xuất dữ liệu** từ các video được chia sẻ trong tin nhắn TikTok (DMs)
2. **Phân tích nội dung** video bằng AI (metadata, nội dung, transcript...)
3. **Ghi kết quả** vào Google Sheets để quản lý và theo dõi

---

## Kiến Trúc Hệ Thống

```mermaid
graph TB
    subgraph Input["📥 Data Input"]
        A["TikTok Data Export<br/>(JSON format)"]
        B["Video URLs từ DMs"]
    end

    subgraph MCP_Servers["🔧 MCP Servers"]
        C["TikTok Data MCP Server<br/>- Parse exported JSON<br/>- Extract video URLs from DMs<br/>- Filter by sender"]
        D["Video Analysis MCP Server<br/>- yt-dlp metadata extraction<br/>- AI content analysis<br/>- Transcript extraction"]
        E["Google Sheets MCP Server<br/>- Read/Write sheets<br/>- Create/Update rows<br/>- Format data"]
    end

    subgraph Agent["🤖 AI Agent (Orchestrator)"]
        F["LangGraph Agent<br/>+ LLM (Ollama/OpenAI)<br/>+ MCP Client"]
    end

    subgraph Output["📊 Output"]
        G["Google Sheets<br/>Dashboard"]
    end

    A --> C
    B --> D
    C --> F
    D --> F
    F --> E
    E --> G
```

---

## Cấu Trúc Dự Án

```
e:\workspace\Python\tiktok-plan-analyzer\
├── README.md
├── pyproject.toml                    # Dependencies & project config
├── .env.example                      # Template cho environment variables
├── .env                              # Actual secrets (gitignored)
│
├── data/                             # TikTok exported data
│   └── .gitkeep
│
├── credentials/                      # Google Service Account keys
│   └── .gitkeep
│
├── mcp_servers/                      # MCP Server implementations
│   ├── __init__.py
│   ├── tiktok_data_server.py         # Parse TikTok exported JSON
│   ├── video_analysis_server.py      # Extract & analyze video metadata
│   └── google_sheets_server.py       # Google Sheets operations
│
├── agent/                            # AI Agent orchestrator
│   ├── __init__.py
│   ├── graph.py                      # LangGraph agent definition
│   ├── state.py                      # Agent state schema
│   ├── nodes.py                      # Agent processing nodes
│   └── prompts.py                    # System prompts for the agent
│
├── models/                           # Data models / schemas
│   ├── __init__.py
│   ├── tiktok_message.py             # TikTok message data model
│   ├── video_info.py                 # Video metadata model
│   └── sheet_row.py                  # Google Sheets row model
│
├── utils/                            # Shared utilities
│   ├── __init__.py
│   ├── config.py                     # Configuration management
│   └── logger.py                     # Logging setup
│
├── scripts/                          # CLI entry points
│   ├── run_agent.py                  # Main agent runner
│   ├── run_mcp_servers.py            # Start all MCP servers
│   └── test_connection.py            # Test Google Sheets & MCP connections
│
└── tests/                            # Unit tests
    ├── __init__.py
    ├── test_tiktok_parser.py
    ├── test_video_analysis.py
    └── test_sheets_integration.py
```

---

## Chi Tiết Các Thành Phần

### 1. TikTok Data MCP Server (`mcp_servers/tiktok_data_server.py`)

Xử lý dữ liệu export từ TikTok (JSON format).

**Cách lấy dữ liệu TikTok:**
- Vào **Profile** → **Settings and privacy** → **Account** → **Download your data**
- Chọn format **JSON**
- Chờ TikTok xử lý (vài giờ đến vài ngày)
- Download file `.zip` và giải nén

**Cấu trúc JSON của TikTok:**
```json
{
  "Direct Messages": {
    "Chat History": {
      "Chat History with [Username]:": [
        {
          "Date": "2024-01-01 12:00:00",
          "From": "[Sender Username]",
          "Content": "[Message text or Video URL]"
        }
      ]
    }
  }
}
```

**MCP Tools:**

| Tool | Mô tả |
|------|--------|
| `load_tiktok_data` | Load và parse file JSON export |
| `list_conversations` | Liệt kê tất cả conversations |
| `get_messages_by_sender` | Lọc tin nhắn theo người gửi |
| `extract_video_urls` | Trích xuất URLs video từ messages |
| `filter_messages_by_date` | Lọc tin nhắn theo khoảng thời gian |

---

### 2. Video Analysis MCP Server (`mcp_servers/video_analysis_server.py`)

Phân tích metadata và nội dung video TikTok.

**MCP Tools:**

| Tool | Mô tả |
|------|--------|
| `get_video_metadata` | Dùng `yt-dlp` để lấy metadata (title, views, likes, duration...) |
| `download_video` | Download video để phân tích nội dung |
| `analyze_video_content` | Dùng AI để phân tích nội dung video (description, hashtags) |
| `extract_audio_transcript` | Trích xuất transcript từ audio (nếu có) |
| `batch_analyze_videos` | Phân tích batch nhiều video cùng lúc |

**Metadata được trích xuất:**
- Title, Description
- Uploader / Creator
- View count, Like count, Comment count
- Duration, Upload date
- Hashtags, Music used
- Thumbnail URL

---

### 3. Google Sheets MCP Server (`mcp_servers/google_sheets_server.py`)

Quản lý đọc/ghi dữ liệu vào Google Sheets.

**MCP Tools:**

| Tool | Mô tả |
|------|--------|
| `create_spreadsheet` | Tạo spreadsheet mới |
| `read_sheet` | Đọc dữ liệu từ sheet |
| `append_rows` | Thêm dữ liệu mới vào sheet |
| `update_row` | Cập nhật row hiện có |
| `format_header` | Format header row (bold, colors) |
| `get_sheet_stats` | Lấy thống kê (total rows, last updated) |

**Cấu trúc Google Sheet Output:**

| STT | Date Sent | Sender | Video URL | Title | Creator | Views | Likes | Duration | Hashtags | AI Summary | Analyzed At |
|-----|-----------|--------|-----------|-------|---------|-------|-------|----------|----------|------------|-------------|
| 1 | 2024-01-01 | user_a | https://... | ... | ... | 1.2M | 50K | 30s | #fyp | ... | 2024-01-02 |

---

### 4. AI Agent Orchestrator (`agent/`)

Agent chính điều phối toàn bộ quy trình, sử dụng LangGraph.

```mermaid
graph LR
    A["Start"] --> B["Load TikTok Data"]
    B --> C["Extract Video URLs"]
    C --> D["Analyze Videos<br/>(batch)"]
    D --> E["Format Results"]
    E --> F["Write to Google Sheets"]
    F --> G["Generate Summary"]
    G --> H["End"]
```

---

## Dependencies

```toml
[project]
name = "tiktok-plan-analyzer"
version = "0.1.0"
requires-python = ">=3.11"

dependencies = [
    # MCP
    "mcp>=1.0.0",
    "fastmcp>=2.0.0",
    
    # AI / LLM
    "langchain>=0.3.0",
    "langgraph>=0.2.0",
    "langchain-ollama>=0.2.0",      # hoặc langchain-openai
    
    # TikTok / Video
    "yt-dlp>=2024.0.0",
    
    # Google Sheets
    "gspread>=6.0.0",
    "google-auth>=2.0.0",
    
    # Data processing
    "pandas>=2.0.0",
    "pydantic>=2.0.0",
    
    # Utils
    "python-dotenv>=1.0.0",
    "rich>=13.0.0",                  # Pretty console output
]
```

---

## User Review Required

> [!IMPORTANT]
> ### Lựa chọn LLM Backend
> Dự án cần chọn LLM backend cho AI Agent:
> - **Ollama (Local)**: Miễn phí, privacy, nhưng cần GPU mạnh. Bạn đang dùng Llama 3.2 trong các dự án trước.
> - **OpenAI API**: Mạnh hơn, nhưng tốn phí.
> - **Google Gemini**: Có free tier, tốc độ nhanh.
> 
> Bạn muốn dùng LLM nào?

> [!IMPORTANT]
> ### Phương thức lấy dữ liệu TikTok
> Có 2 cách chính để lấy data từ TikTok DMs:
> 1. **Data Export (Khuyến nghị)**: Download data từ TikTok Settings → JSON format. An toàn, hợp pháp.
> 2. **Browser Automation**: Dùng Playwright/Selenium để scrape trực tiếp. Rủi ro bị ban account.
> 
> Tôi khuyến nghị **cách 1** (Data Export). Bạn đồng ý?

> [!WARNING]
> ### Google Cloud Setup cần thực hiện trước
> Để sử dụng Google Sheets API, bạn cần:
> 1. Tạo project trên Google Cloud Console
> 2. Enable Google Sheets API
> 3. Tạo Service Account và download credentials JSON
> 4. Share Google Sheet với email của Service Account
> 
> Bạn đã có Google Cloud project chưa?

---

## Open Questions

1. **Nội dung phân tích**: Bạn muốn AI phân tích những gì từ video? (metadata cơ bản, nội dung video, transcript, sentiment analysis...)
2. **Bộ lọc tin nhắn**: Bạn muốn lọc tin nhắn từ người gửi cụ thể nào? Hay tất cả conversations?
3. **Tần suất chạy**: Chạy 1 lần (one-shot) hay chạy định kỳ (scheduled)?
4. **Ngôn ngữ nội dung**: Video chủ yếu là tiếng Việt hay tiếng Anh? (ảnh hưởng đến transcript extraction)

---

## Proposed Changes

### Phase 1: Project Setup & MCP Servers

#### [NEW] Project Root Files
- `pyproject.toml` - Project configuration & dependencies
- `.env.example` - Environment variables template
- `README.md` - Project documentation

#### [NEW] MCP Servers (`mcp_servers/`)
- `tiktok_data_server.py` - Parse TikTok exported JSON, extract video URLs
- `video_analysis_server.py` - yt-dlp metadata extraction, AI analysis
- `google_sheets_server.py` - Google Sheets CRUD operations

#### [NEW] Data Models (`models/`)
- `tiktok_message.py` - Pydantic models for TikTok messages
- `video_info.py` - Video metadata schema
- `sheet_row.py` - Google Sheets row schema

---

### Phase 2: AI Agent

#### [NEW] Agent (`agent/`)
- `graph.py` - LangGraph workflow definition
- `state.py` - Agent state management
- `nodes.py` - Processing nodes (load → extract → analyze → write)
- `prompts.py` - System prompts

---

### Phase 3: Integration & Testing

#### [NEW] Scripts (`scripts/`)
- `run_agent.py` - Main entry point
- `run_mcp_servers.py` - MCP servers launcher
- `test_connection.py` - Connection tester

#### [NEW] Tests (`tests/`)
- Unit tests for each component

---

## Verification Plan

### Automated Tests
1. Parse sample TikTok JSON data → verify correct URL extraction
2. Extract metadata from a test TikTok video URL → verify data fields
3. Write/read test data to Google Sheets → verify CRUD operations
4. Run full agent pipeline with sample data → verify end-to-end flow

### Manual Verification
1. Download actual TikTok data export → test with real data
2. Verify Google Sheets output format and data accuracy
3. Check AI analysis quality for Vietnamese content
