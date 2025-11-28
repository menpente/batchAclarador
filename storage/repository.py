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
                date_col = 'file_created_at' if 'file_created_at' in df_content.columns else 'fetched_at'
                if date_col in df_content.columns:
                    min_date = pd.to_datetime(df_content[date_col]).min()
                    max_date = pd.to_datetime(df_content[date_col]).max()
                    date_range_str = f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
                else:
                    date_range_str = "No dates available"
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
        folder_id: Optional[str] = None,
        mime_type: Optional[str] = None,
        owner_email: Optional[str] = None,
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
            date_col = 'file_created_at' if 'file_created_at' in df.columns else 'fetched_at'
            if date_col in df.columns:
                cutoff_date = datetime.utcnow() - timedelta(days=days)
                df[date_col] = pd.to_datetime(df[date_col])
                df = df[df[date_col] >= cutoff_date]

            # Filter by folder
            if folder_id:
                df = df[df['drive_folder_id'] == folder_id]

            # Filter by MIME type
            if mime_type:
                df = df[df['mime_type'] == mime_type]

            # Filter by owner
            if owner_email:
                df = df[df['owner_email'] == owner_email]

            # Filter by clarity score
            if min_clarity > 0 or max_clarity < 100:
                df = df[
                    (df['overall_score'] >= min_clarity) &
                    (df['overall_score'] <= max_clarity)
                ]

            # Filter by search text
            if search_text:
                file_name_col = 'file_name' if 'file_name' in df.columns else 'title'
                mask = (
                    df[file_name_col].str.contains(search_text, case=False, na=False) |
                    df['content_text'].str.contains(search_text, case=False, na=False)
                )
                df = df[mask]

            # Sort and limit
            sort_col = date_col if date_col in df.columns else 'fetched_at'
            df = df.sort_values(sort_col, ascending=False).head(limit)

            # Convert to list of dicts
            results = []
            for _, row in df.iterrows():
                file_name = row.get('file_name', row.get('title', 'Unknown'))
                date_field = row.get(date_col, row.get('fetched_at', datetime.utcnow()))
                results.append({
                    'file_id': row.get('file_id', ''),
                    'file_name': file_name,
                    'mime_type': row.get('mime_type', ''),
                    'folder_id': row.get('drive_folder_id', ''),
                    'date': date_field,
                    'owner_email': row.get('owner_email', ''),
                    'clarity_score': row.get('overall_score', 0) or 0
                })

            return results

        except Exception as e:
            logger.error(f"Error searching content: {e}")
            import traceback
            traceback.print_exc()
            return []

    def get_file_analysis(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get file analysis by file ID"""
        try:
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

            # Find content by file_id
            content_row = df_content[df_content['file_id'] == file_id]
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
                'file_id': content_row.get('file_id', ''),
                'file_name': content_row.get('file_name', 'Unknown'),
                'content_text': content_row.get('content_text', ''),
                'mime_type': content_row.get('mime_type', ''),
                'folder_id': content_row.get('drive_folder_id', ''),
                'file_created_at': content_row.get('file_created_at', None),
                'file_modified_at': content_row.get('file_modified_at', None),
                'owner_email': content_row.get('owner_email', ''),
                'clarity_score': clarity_score,
                'readability_score': readability_score,
                'complexity_score': complexity_score,
                'suggestions': suggestions
            }

        except Exception as e:
            logger.error(f"Error getting file analysis: {e}")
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
                    'file_id': row.get('file_id', ''),
                    'file_name': row.get('file_name', row.get('title', 'Unknown')),
                    'date': row.get('file_created_at', row.get('fetched_at', datetime.utcnow())),
                    'folder_id': row.get('drive_folder_id', ''),
                    'mime_type': row.get('mime_type', ''),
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

            # Check if already exists by file_id
            file_id = content_data.get('file_id')
            if file_id and 'file_id' in df_existing.columns:
                if file_id in df_existing['file_id'].values:
                    logger.info(f"File already exists: {file_id}")
                    return False

            # Check by content hash
            if content_data.get('content_hash') in df_existing['content_hash'].values:
                logger.info(f"Content with same hash already exists")
                return False

            # Create new row
            new_row = {
                'file_id': content_data.get('file_id', ''),
                'content_hash': content_data['content_hash'],
                'drive_folder_id': content_data.get('drive_folder_id', ''),
                'drive_folder_name': content_data.get('drive_folder_name', ''),
                'file_name': content_data.get('file_name', content_data.get('title', 'Unknown')),
                'mime_type': content_data.get('mime_type', ''),
                'file_size': content_data.get('file_size', 0),
                'owner_email': content_data.get('owner_email', ''),
                'file_created_at': content_data.get('file_created_at', datetime.utcnow()),
                'file_modified_at': content_data.get('file_modified_at', datetime.utcnow()),
                'fetched_at': datetime.utcnow(),
                'content_text': content_data.get('content_text', ''),
                'category': content_data.get('category', ''),
                'is_processed': False,
                'processing_error': None
            }

            # Append and save
            df_new = pd.concat([df_existing, pd.DataFrame([new_row])], ignore_index=True)
            df_new.to_parquet(CONTENT_ITEMS_PATH, index=False)

            logger.info(f"Inserted content: {new_row['file_name']}")
            return True

        except Exception as e:
            logger.error(f"Error inserting content: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_files_by_folder(self, folder_id: str) -> List[Dict[str, Any]]:
        """Get all files in a folder"""
        try:
            df_content = pd.read_parquet(CONTENT_ITEMS_PATH)
            df_analyses = pd.read_parquet(CLARITY_ANALYSES_PATH)

            # Filter by folder
            folder_files = df_content[df_content['drive_folder_id'] == folder_id]

            # Merge with analyses
            df = folder_files.merge(
                df_analyses[['content_hash', 'overall_score']],
                on='content_hash',
                how='left'
            )

            results = []
            for _, row in df.iterrows():
                results.append({
                    'file_id': row.get('file_id', ''),
                    'file_name': row.get('file_name', 'Unknown'),
                    'mime_type': row.get('mime_type', ''),
                    'file_size': row.get('file_size', 0),
                    'owner_email': row.get('owner_email', ''),
                    'file_created_at': row.get('file_created_at', None),
                    'file_modified_at': row.get('file_modified_at', None),
                    'clarity_score': row.get('overall_score', None),
                    'is_processed': row.get('is_processed', False)
                })

            return results

        except Exception as e:
            logger.error(f"Error getting files by folder: {e}")
            return []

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
