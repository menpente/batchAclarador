"""
Data repository for accessing Parquet storage
All data access goes through this layer
"""

import logging
import pandas as pd
import json
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from config.database import (
    CONTENT_ITEMS_PATH,
    CLARITY_ANALYSES_PATH,
    FETCH_LOGS_PATH,
    SOURCES_CONFIG_PATH,
    get_sources
)

logger = logging.getLogger(__name__)


class ContentRepository:
    """Repository for content and analysis data"""

    def __init__(self):
        pass

    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        try:
            # Read parquet files
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)
            df_logs = pd.read_parquet(FETCH_LOGS_PATH)

            # Total and analyzed items
            total = len(df_content)
            analyzed = len(df_content[df_content['is_processed'] == True])

            # Average clarity score
            avg_clarity = df_analyses['overall_score'].mean() if len(df_analyses) > 0 else 0
            avg_clarity = avg_clarity if pd.notna(avg_clarity) else 0

            # Last successful fetch
            success_logs = df_logs[df_logs['status'] == 'success']
            if len(success_logs) > 0:
                last_fetch = success_logs['fetch_end'].max()
                last_fetch_str = pd.to_datetime(last_fetch).strftime('%Y-%m-%d %H:%M') if pd.notna(last_fetch) else 'Never'
            else:
                last_fetch_str = 'Never'

            # Date range of content
            if len(df_content) > 0:
                min_date = pd.to_datetime(df_content['published_at']).min()
                max_date = pd.to_datetime(df_content['published_at']).max()
                date_range_str = f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
            else:
                date_range_str = "No content yet"

            return {
                'total_items': int(total),
                'analyzed_items': int(analyzed),
                'avg_clarity': float(avg_clarity),
                'last_fetch': last_fetch_str,
                'date_range': date_range_str
            }

        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            import traceback
            traceback.print_exc()
            return {
                'total_items': 0,
                'analyzed_items': 0,
                'avg_clarity': 0,
                'last_fetch': 'Never',
                'date_range': 'No content yet'
            }

    def search_content(
        self,
        days: int = 7,
        category: Optional[str] = None,
        min_clarity: float = 0,
        max_clarity: float = 100,
        search_text: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Search and filter content"""
        try:
            # Read data
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

            # Merge content with analyses
            df = df_content.merge(
                df_analyses[['content_hash', 'overall_score']],
                on='content_hash',
                how='left'
            )

            # Filter by date
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            df['published_at'] = pd.to_datetime(df['published_at'])
            df = df[df['published_at'] >= cutoff_date]

            # Filter by category
            if category and category != "All":
                df = df[df['category'] == category]

            # Filter by clarity score
            if min_clarity > 0 or max_clarity < 100:
                df = df[
                    (df['overall_score'] >= min_clarity) &
                    (df['overall_score'] <= max_clarity)
                ]

            # Filter by search text
            if search_text:
                mask = (
                    df['title'].str.contains(search_text, case=False, na=False) |
                    df['content_text'].str.contains(search_text, case=False, na=False)
                )
                df = df[mask]

            # Sort and limit
            df = df.sort_values('published_at', ascending=False).head(limit)

            # Convert to list of dicts
            results = []
            for _, row in df.iterrows():
                results.append({
                    'url': row['url'],
                    'title': row['title'],
                    'published_at': row['published_at'],
                    'category': row.get('category', ''),
                    'clarity_score': row.get('overall_score', 0) or 0
                })

            return results

        except Exception as e:
            logger.error(f"Error searching content: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_content_by_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Get content item by URL"""
        try:
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

            # Find content by URL
            content_row = df_content[df_content['url'] == url]
            if content_row.empty:
                return None

            content_row = content_row.iloc[0]

            # Get analysis if available
            analysis_row = df_analyses[df_analyses['content_hash'] == content_row['content_hash']]
            if not analysis_row.empty:
                analysis_row = analysis_row.iloc[0]
                clarity_score = analysis_row.get('overall_score', 0)
                readability_score = analysis_row.get('readability_score', 0)
                complexity_score = analysis_row.get('complexity_score', 0)
                suggestions = analysis_row.get('suggestions', [])
            else:
                clarity_score = 0
                readability_score = 0
                complexity_score = 0
                suggestions = []

            return {
                'url': content_row['url'],
                'title': content_row['title'],
                'content_text': content_row['content_text'],
                'published_at': content_row['published_at'],
                'category': content_row.get('category', ''),
                'clarity_score': clarity_score,
                'readability_score': readability_score,
                'complexity_score': complexity_score,
                'suggestions': suggestions
            }

        except Exception as e:
            logger.error(f"Error getting content by URL: {e}")
            return None

    def get_low_clarity_items(self, threshold: float = 50) -> List[Dict[str, Any]]:
        """Get items below clarity threshold"""
        try:
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

            # Merge and filter
            df = df_content.merge(
                df_analyses[['content_hash', 'overall_score', 'suggestions']],
                on='content_hash',
                how='inner'
            )

            df = df[df['overall_score'] < threshold]
            df = df.sort_values('overall_score').head(100)

            results = []
            for _, row in df.iterrows():
                results.append({
                    'url': row['url'],
                    'title': row['title'],
                    'published_at': row['published_at'],
                    'category': row.get('category', ''),
                    'clarity_score': row['overall_score'],
                    'issues': row.get('suggestions', [])
                })

            return results

        except Exception as e:
            logger.error(f"Error getting low clarity items: {e}")
            return []

    def get_fetch_logs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent fetch logs"""
        try:
            df_logs = pd.read_parquet(FETCH_LOGS_PATH)
            sources = get_sources()
            source_map = {s['id']: s['source_name'] for s in sources}

            # Sort by fetch_start descending and limit
            df_logs = df_logs.sort_values('fetch_start', ascending=False).head(limit)

            results = []
            for _, row in df_logs.iterrows():
                results.append({
                    'fetch_start': row['fetch_start'],
                    'fetch_end': row['fetch_end'],
                    'items_fetched': row['items_fetched'],
                    'items_new': row['items_new'],
                    'status': row['status'],
                    'source_name': source_map.get(row['source_id'], 'Unknown')
                })

            return results

        except Exception as e:
            logger.error(f"Error getting fetch logs: {e}")
            return []

    def insert_content(self, content_data: Dict[str, Any]) -> bool:
        """Insert new content item (append to parquet)"""
        try:
            # Read existing data
            df_existing = pd.read_parquet(CONTENT_ITEMS_PATH)

            # Check if already exists
            if content_data['url'] in df_existing['url'].values:
                logger.info(f"Content already exists: {content_data['url']}")
                return False

            if content_data['content_hash'] in df_existing['content_hash'].values:
                logger.info(f"Content with same hash already exists")
                return False

            # Create new row
            new_row = {
                'url': content_data['url'],
                'content_hash': content_data['content_hash'],
                'source_id': content_data['source_id'],
                'title': content_data['title'],
                'content_text': content_data['content_text'],
                'content_html': content_data.get('content_html', ''),
                'published_at': content_data['published_at'],
                'fetched_at': datetime.utcnow(),
                'category': content_data.get('category', ''),
                'tags': str(content_data.get('tags', [])),  # Convert to string for parquet
                'is_processed': False,
                'processing_error': None
            }

            # Append and save
            df_new = pd.concat([df_existing, pd.DataFrame([new_row])], ignore_index=True)
            df_new.to_parquet(CONTENT_ITEMS_PATH, index=False)

            logger.info(f"Inserted content: {content_data['title']}")
            return True

        except Exception as e:
            logger.error(f"Error inserting content: {e}")
            import traceback
            traceback.print_exc()
            return False

    def insert_analysis(self, content_hash: str, analysis_data: Dict[str, Any]) -> bool:
        """Insert analysis results (append to parquet)"""
        try:
            # Read existing data
            df_existing = pd.read_parquet(CLARITY_ANALYSES_PATH)

            # Create new row
            new_row = {
                'content_hash': content_hash,
                'overall_score': analysis_data['overall_score'],
                'readability_score': analysis_data['readability_score'],
                'complexity_score': analysis_data['complexity_score'],
                'sentence_stats': str(analysis_data.get('sentence_stats', {})),
                'vocabulary_stats': str(analysis_data.get('vocabulary_stats', {})),
                'readability_metrics': str(analysis_data.get('readability_metrics', {})),
                'grammar_stats': str(analysis_data.get('grammar_stats', {})),
                'jargon_count': analysis_data['jargon_count'],
                'jargon_words': str(analysis_data['jargon_words']),
                'long_sentences_count': analysis_data['long_sentences_count'],
                'suggestions': str(analysis_data['suggestions']),
                'analyzer_version': 'groq-1.0',
                'analysis_date': datetime.utcnow(),
                'processing_time_ms': analysis_data.get('processing_time_ms', 0)
            }

            # Append and save
            df_new = pd.concat([df_existing, pd.DataFrame([new_row])], ignore_index=True)
            df_new.to_parquet(CLARITY_ANALYSES_PATH, index=False)

            # Mark content as processed
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_content.loc[df_content['content_hash'] == content_hash, 'is_processed'] = True
            df_content.to_parquet(CONTENT_ITEMS_PATH, index=False)

            logger.info(f"Inserted analysis for content_hash: {content_hash}")
            return True

        except Exception as e:
            logger.error(f"Error inserting analysis: {e}")
            import traceback
            traceback.print_exc()
            return False

    def log_fetch(self, source_id: int, fetch_start: datetime, fetch_end: datetime,
                  items_fetched: int, items_new: int, status: str, error_message: str = None) -> bool:
        """Log a fetch operation"""
        try:
            df_existing = pd.read_parquet(FETCH_LOGS_PATH)

            new_row = {
                'source_id': source_id,
                'fetch_start': fetch_start,
                'fetch_end': fetch_end,
                'items_fetched': items_fetched,
                'items_new': items_new,
                'items_updated': 0,
                'items_failed': 0,
                'status': status,
                'error_message': error_message or ''
            }

            df_new = pd.concat([df_existing, pd.DataFrame([new_row])], ignore_index=True)
            df_new.to_parquet(FETCH_LOGS_PATH, index=False)

            return True

        except Exception as e:
            logger.error(f"Error logging fetch: {e}")
            return False
