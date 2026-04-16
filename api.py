import asyncio
from typing import List, Optional

from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from web_search import WebSearch, SearchResult, SearchMetadata

app = FastAPI(
    title="LLM Web Search API",
    description="统一多引擎 Web 搜索服务，支持 Google、DuckDuckGo、Bing、Baidu",
    version="1.0.0",
)

web_search = WebSearch()

SUPPORTED_ENGINES = list(web_search._search_engine.keys())


class SearchRequest(BaseModel):
    query: str = Field(description="搜索关键词")
    num_results: int = Field(default=5, ge=1, le=50, description="返回结果数量")
    lang: Optional[str] = Field(default=None, description="语言代码，如 en、zh")
    country: Optional[str] = Field(default=None, description="国家代码，如 us、cn")
    fetch_content: bool = Field(default=False, description="是否抓取结果页面正文内容")
    engine: Optional[str] = Field(default=None, description="指定搜索引擎: google, duckduckgo, bing, baidu")


class SearchResponseModel(BaseModel):
    query: str
    results: List[SearchResult]
    metadata: Optional[SearchMetadata] = None
    error: Optional[str] = None


@app.get("/search", response_model=SearchResponseModel, summary="GET 方式搜索")
async def search_get(
    query: str = Query(description="搜索关键词"),
    num_results: int = Query(default=5, ge=1, le=50, description="返回结果数量"),
    lang: Optional[str] = Query(default=None, description="语言代码"),
    country: Optional[str] = Query(default=None, description="国家代码"),
    fetch_content: bool = Query(default=False, description="是否抓取正文"),
    engine: Optional[str] = Query(default=None, description="指定搜索引擎"),
):
    return await _do_search(query, num_results, lang, country, fetch_content, engine)


@app.post("/search", response_model=SearchResponseModel, summary="POST 方式搜索")
async def search_post(req: SearchRequest):
    return await _do_search(
        req.query, req.num_results, req.lang, req.country, req.fetch_content, req.engine
    )


async def _do_search(
    query: str,
    num_results: int,
    lang: Optional[str],
    country: Optional[str],
    fetch_content: bool,
    engine: Optional[str],
) -> SearchResponseModel:
    """执行搜索，支持指定单一引擎或使用默认 fallback 策略。"""
    if engine:
        engine = engine.lower()
        if engine not in SUPPORTED_ENGINES:
            return SearchResponseModel(
                query=query,
                results=[],
                error=f"不支持的搜索引擎: {engine}，可选: {', '.join(SUPPORTED_ENGINES)}",
            )
        # 指定引擎：只用这一个，不 fallback
        search_engine = web_search._search_engine[engine]
        try:
            items = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: list(search_engine.perform_search(query, num_results=num_results)),
            )
        except Exception as e:
            return SearchResponseModel(query=query, results=[], error=str(e))

        results = [
            SearchResult(
                position=i + 1,
                url=item.url,
                title=item.title or f"Result {i + 1}",
                description=item.description or "",
                source=engine,
            )
            for i, item in enumerate(items)
        ]

        if fetch_content:
            results = await web_search._fetch_content_for_results(results)

        return SearchResponseModel(
            query=query,
            results=results,
            metadata=SearchMetadata(
                total_results=len(results),
                language=lang or "en",
                country=country or "us",
            ),
        )

    # 默认：走 WebSearch 的 fallback 策略
    response = await web_search.execute(
        query=query,
        num_results=num_results,
        lang=lang,
        country=country,
        fetch_content=fetch_content,
    )
    return SearchResponseModel(
        query=response.query,
        results=response.results,
        metadata=response.metadata,
        error=response.error,
    )


@app.get("/engines", summary="查看支持的搜索引擎列表")
async def list_engines():
    return {"engines": SUPPORTED_ENGINES}


@app.get("/health", summary="健康检查")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
