# General Search

统一多引擎 Web 搜索服务，为 LLM / AI 应用提供标准化的搜索接口。

## 支持的搜索引擎

| 引擎 | 后端 | 适合场景 |
|------|------|---------|
| **Google** | ddgs API | 英文通用搜索、技术问题 |
| **DuckDuckGo** | ddgs API | 英文搜索、注重隐私 |
| **Bing** | HTML 爬取 | 中英文搜索备选 |
| **Baidu** | baidusearch 库 | 中文搜索首选 |

当主引擎失败时，自动按优先级 fallback 到其他引擎。

## 安装

```bash
pip install fastapi uvicorn pydantic tenacity loguru requests beautifulsoup4 lxml ddgs baidusearch
```

## 快速开始

### 启动 API 服务

```bash
python api.py
# 或
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

启动后访问 `http://localhost:8000/docs` 查看 Swagger 文档。

### API 接口

#### GET /search

```bash
curl "http://localhost:8000/search?query=Python&num_results=3&engine=duckduckgo"
```

#### POST /search

```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "大模型", "num_results": 3, "engine": "baidu"}'
```

#### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| `query` | string | 是 | - | 搜索关键词 |
| `num_results` | int | 否 | 5 | 返回结果数量 (1-50) |
| `lang` | string | 否 | en | 语言代码 |
| `country` | string | 否 | us | 国家代码 |
| `fetch_content` | bool | 否 | false | 是否抓取结果页面正文 |
| `engine` | string | 否 | - | 指定引擎: google, duckduckgo, bing, baidu。不指定则自动 fallback |

#### 响应示例

```json
{
  "query": "Python",
  "results": [
    {
      "position": 1,
      "url": "https://www.python.org/",
      "title": "Welcome to Python.org",
      "description": "The official home of the Python Programming Language",
      "source": "duckduckgo",
      "raw_content": null
    }
  ],
  "metadata": {
    "total_results": 1,
    "language": "en",
    "country": "us"
  },
  "error": null
}
```

#### GET /engines

返回支持的搜索引擎列表。

#### GET /health

健康检查。

### 作为 Python 模块调用

```python
import asyncio
from web_search import WebSearch

async def main():
    ws = WebSearch()
    response = await ws.execute(query="Python programming", num_results=3)
    for r in response.results:
        print(f"{r.title} - {r.url}")

asyncio.run(main())
```

## 配置

编辑 `config.py` 修改默认配置：

```python
class SearchSettings(BaseModel):
    engine: str = "Google"                              # 首选引擎
    fallback_engines: List[str] = ["DuckDuckGo", "Baidu", "Bing"]  # fallback 顺序
    retry_delay: int = 60                               # 全部失败后重试等待秒数
    max_retries: int = 3                                # 最大重试次数
    lang: str = "en"                                    # 默认语言
    country: str = "us"                                 # 默认国家
```

## 项目结构

```
├── api.py                  # FastAPI 接口层
├── web_search.py           # 搜索调度核心（fallback、重试、内容抓取）
├── config.py               # 搜索配置
├── base.py                 # BaseTool / ToolResult 基类
├── logger.py               # 日志配置 (loguru)
└── search/
    ├── base.py             # SearchItem 模型 + WebSearchEngine 抽象基类
    ├── google_search.py    # Google 引擎 (ddgs 后端)
    ├── duckduckgo_search.py # DuckDuckGo 引擎
    ├── bing_search.py      # Bing 引擎 (HTML 爬取)
    └── baidu_search.py     # Baidu 引擎
```

## License

MIT
