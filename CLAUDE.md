# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Python library providing a unified web search abstraction layer for LLM/AI applications. Implements multiple search engine backends (Google, DuckDuckGo, Bing, Baidu) behind a common interface that returns standardized `SearchItem` results.

## Architecture

- **`search/base.py`** — Core abstractions: `SearchItem` (Pydantic model for results) and `WebSearchEngine` (abstract base class with `perform_search(query, num_results)` method)
- **`search/google_search.py`**, **`duckduckgo_search.py`**, **`baidu_search.py`** — Thin wrappers around third-party search libraries, adapting varied response formats to `SearchItem`
- **`search/bing_search.py`** — HTTP scraper using `requests` + `BeautifulSoup` with user-agent rotation and pagination
- **`logger.py`** — Logging config using `loguru`, writes to `logs/` directory

All search engines inherit from `WebSearchEngine` and implement `perform_search()`. Each adapter handles multiple response formats (strings, dicts, objects) with fallback logic.

## Dependencies

No `requirements.txt` or `pyproject.toml` exists. Key libraries: `pydantic`, `loguru`, `googlesearch`, `duckduckgo_search`, `requests`, `beautifulsoup4`, `lxml`, `baidusearch`.

## Development Notes

- Python 3.10+
- No test suite, linter config, or CI/CD currently configured
- Code formatter: Black (configured in PyCharm, targeting Python 3.9)
