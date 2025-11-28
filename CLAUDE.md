# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Madrid Content Analyzer - A Gradio web application designed for Hugging Face Spaces that automatically fetches content from Madrid City Council sources, analyzes language clarity using the Aclarador system, and displays results in an interactive dashboard.

**Key Technologies**: Gradio 4.44, DuckDB (analytics database), APScheduler (background tasks), Plotly (visualizations), Aclarador (language clarity analyzer)

## Development Commands

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run the application locally (launches on http://localhost:7860)
python app.py

# Test Aclarador integration
python -c "from analyzers.analyzer_wrapper import AclaradorAnalyzer; a=AclaradorAnalyzer(); print(a.analyze('test text'))"
```

### Deployment
```bash
# Deploy to Hugging Face Spaces (already configured as git remote)
git add .
git commit -m "Update: description"
git push

# Space rebuilds automatically after push
# View at: https://huggingface.co/spaces/YOUR_USERNAME/madrid-content-analyzer
```

## Architecture

### Data Flow Pipeline

The application follows this automated pipeline every 6 hours:

1. **Background Scheduler** (`app.py:34-42`) → Triggers fetch every 6 hours using APScheduler
2. **Fetch Content** (`schedulers/background_tasks.py`) → Orchestrates the entire pipeline
3. **RSS Fetcher** (`fetchers/rss_fetcher.py`) → Fetches from Madrid RSS feed, parses HTML to text, deduplicates
4. **Store Content** (`storage/repository.py`) → Stores in DuckDB using content hash for deduplication
5. **Analyze Clarity** (`analyzers/analyzer_wrapper.py`) → Calls Aclarador on each new item
6. **Store Analysis** (`storage/repository.py`) → Saves clarity scores and metrics
7. **Display** (`app.py`) → Gradio UI shows results in real-time

### Database Schema (DuckDB)

Location: `/data/madrid.duckdb` (persistent on HF Spaces)

5 tables created in `config/database.py:31-123`:
- `content_sources` - RSS feeds and API sources
- `content_items` - Fetched content with metadata, deduped by `url` and `content_hash`
- `clarity_analyses` - Aclarador analysis results (scores, suggestions, jargon, etc.)
- `analysis_history` - Time-series trends
- `fetch_logs` - Audit trail of all fetch operations

### Aclarador Integration Point

**Critical file**: `analyzers/analyzer_wrapper.py`

This is where you integrate your Aclarador code. The file contains:
- Three commented examples for different Aclarador APIs (function-based, class-based, config-based)
- A placeholder analyzer that returns fake scores for testing
- Helper methods `_map_result()` and `_get_default_result()`

**Expected output format** from `analyze()` method:
```python
{
    'overall_score': float,           # 0-100
    'readability_score': float,       # 0-100
    'complexity_score': float,        # 0-100
    'sentence_stats': dict,           # Optional JSON stats
    'vocabulary_stats': dict,         # Optional JSON stats
    'readability_metrics': dict,      # Optional (e.g., Fernandez-Huerta)
    'grammar_stats': dict,            # Optional
    'jargon_count': int,
    'jargon_words': list,             # List of jargon terms found
    'long_sentences_count': int,
    'suggestions': list               # List of improvement suggestions
}
```

### Module Structure

- **app.py** (609 lines) - Main Gradio application with 4 tabs (Dashboard, Browse, Analytics, Settings). Defines all UI callbacks and starts background scheduler.
- **config/database.py** - DuckDB connection singleton (`get_connection()`), schema initialization, uses `/data/` for persistence on HF Spaces
- **storage/repository.py** - Data access layer with methods: `get_statistics()`, `search_content()`, `insert_content()`, `insert_analysis()`, `get_low_clarity_items()`, etc.
- **fetchers/rss_fetcher.py** - RSS parser using feedparser, HTML-to-text conversion with BeautifulSoup, SHA256 hashing for deduplication
- **schedulers/background_tasks.py** - Main pipeline orchestration in `fetch_and_analyze_content()`. Handles errors gracefully and logs all operations.
- **analyzers/analyzer_wrapper.py** - Aclarador integration wrapper (currently uses placeholder)
- **utils/logger.py** - Logging configuration

## Common Tasks

### Integrating Real Aclarador

1. Copy your Aclarador code to `analyzers/aclarador/`
2. Edit `analyzers/analyzer_wrapper.py`:
   - Uncomment one of the three integration patterns (lines 14-94)
   - Import your Aclarador module
   - Update `_map_result()` to match your Aclarador's output format
   - Delete or comment out the placeholder class (lines 99-151)
3. Add Aclarador dependencies to `requirements.txt`
4. Test locally with: `python -c "from analyzers.analyzer_wrapper import AclaradorAnalyzer; a=AclaradorAnalyzer(); print(a.analyze('test'))"`

### Changing Fetch Frequency

Edit `app.py:38` - change `hours=6` to desired interval (1, 3, 6, 12, 24)

### Adding New Data Sources

1. Create new fetcher in `fetchers/` (follow pattern from `rss_fetcher.py`)
2. Add source to database in `config/database.py:136-141`
3. Update `schedulers/background_tasks.py:55-60` to handle new source_type

### Modifying UI

Gradio interface is in `app.py`:
- Dashboard tab: lines 452-489
- Browse Content tab: lines 494-529
- Analytics tab: lines 534-558
- Settings tab: lines 563-587

### Database Queries

All queries go through `ContentRepository` in `storage/repository.py`. Never query DuckDB directly - use repository methods to maintain abstraction.

## Deployment Notes

**Hugging Face Spaces specific**:
- Database MUST be in `/data/` directory for persistence (see `config/database.py:11-13`)
- Background scheduler starts automatically on app launch (`app.py:34-42`)
- App listens on `0.0.0.0:7860` (required for HF Spaces)
- First fetch can be triggered manually via Settings tab

**After deployment**:
- Space builds in 2-5 minutes
- Initial database is empty - trigger manual fetch via Settings tab
- After first fetch, automatic fetches run every 6 hours
- Monitor logs via HF Space interface: App files → Logs

## Important Constraints

- **DuckDB path**: Always use `/data/madrid.duckdb` for persistence on HF Spaces
- **Deduplication**: Content is deduplicated by both `url` and `content_hash` (SHA256 of content text)
- **Error handling**: All fetcher and analyzer errors are caught and logged but don't stop the pipeline
- **Memory**: Free tier HF Spaces have limited RAM - fetch is limited to 100 items per run (see `schedulers/background_tasks.py:57`)
- **Scheduler**: APScheduler runs in-process - space restarts will reset schedule but database persists

## Troubleshooting

**No data appearing**: Trigger manual fetch in Settings tab, wait 1-2 minutes, refresh Dashboard

**Import errors on HF Spaces**: Ensure all `__init__.py` files exist and Aclarador dependencies are in `requirements.txt`

**Database not persisting**: Verify `DB_PATH` uses `/data/` directory in `config/database.py:13`

**Scheduler not running**: Check logs for scheduler initialization message at `app.py:43`

**Analysis failing**: Check `analyzer_wrapper.py` output format matches expected schema, review logs in Settings tab
