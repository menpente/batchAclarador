"""
Background tasks for fetching and analyzing content
"""

import logging
from datetime import datetime
from config.database import get_sources
from fetchers.rss_fetcher import MadridRSSFetcher
from analyzers.analyzer_wrapper import AclaradorAnalyzer
from storage.repository import ContentRepository

logger = logging.getLogger(__name__)


def fetch_and_analyze_content():
    """
    Main background task that:
    1. Fetches new content from sources
    2. Analyzes it with Aclarador
    3. Stores results in parquet files
    """
    logger.info("=" * 60)
    logger.info("Starting content fetch and analysis")
    logger.info("=" * 60)

    repo = ContentRepository()
    analyzer = AclaradorAnalyzer()

    try:
        # Get active sources from JSON config
        sources = [s for s in get_sources() if s.get('is_active', True)]

        logger.info(f"Found {len(sources)} active sources")

        total_fetched = 0
        total_new = 0
        total_analyzed = 0

        # Process each source
        for source in sources:
            source_id = source['id']
            source_type = source['source_type']
            source_name = source['source_name']
            source_url = source['source_url']

            logger.info(f"Processing source: {source_name}")

            # Start fetch log
            fetch_start = datetime.utcnow()

            try:
                # Fetch content
                if source_type == 'RSS':
                    fetcher = MadridRSSFetcher(source_id, source_url)
                    items = fetcher.fetch(max_items=100)
                else:
                    logger.warning(f"Unsupported source type: {source_type}")
                    continue

                logger.info(f"Fetched {len(items)} items from {source_name}")
                total_fetched += len(items)

                # Insert new items
                new_count = 0
                for item in items:
                    try:
                        # Insert content (repository handles deduplication)
                        if repo.insert_content(item):
                            new_count += 1
                            total_new += 1

                            # Analyze immediately
                            try:
                                logger.info(f"Analyzing: {item['title'][:50]}...")
                                analysis_result = analyzer.analyze(
                                    item['content_text'],
                                    item['title']
                                )

                                # Store analysis (use content_hash as key)
                                if repo.insert_analysis(item['content_hash'], analysis_result):
                                    total_analyzed += 1
                                    logger.info(f"  → Score: {analysis_result['overall_score']:.1f}")
                                else:
                                    logger.error("Failed to store analysis")

                            except Exception as e:
                                logger.error(f"Error analyzing item: {e}")
                                import traceback
                                traceback.print_exc()
                                # Continue with next item

                    except Exception as e:
                        logger.error(f"Error processing item: {e}")
                        continue

                logger.info(f"Inserted {new_count} new items from {source_name}")

                # Log fetch results
                fetch_end = datetime.utcnow()
                repo.log_fetch(
                    source_id=source_id,
                    fetch_start=fetch_start,
                    fetch_end=fetch_end,
                    items_fetched=len(items),
                    items_new=new_count,
                    status='success'
                )

            except Exception as e:
                logger.error(f"Error processing source {source_name}: {e}")
                import traceback
                traceback.print_exc()

                # Log failed fetch
                fetch_end = datetime.utcnow()
                repo.log_fetch(
                    source_id=source_id,
                    fetch_start=fetch_start,
                    fetch_end=fetch_end,
                    items_fetched=0,
                    items_new=0,
                    status='failed',
                    error_message=str(e)
                )
                continue

        # Summary
        logger.info("=" * 60)
        logger.info("Content fetch and analysis complete!")
        logger.info(f"  Total fetched: {total_fetched}")
        logger.info(f"  New items: {total_new}")
        logger.info(f"  Analyzed: {total_analyzed}")
        logger.info("=" * 60)

        return {
            'success': True,
            'fetched': total_fetched,
            'new': total_new,
            'analyzed': total_analyzed
        }

    except Exception as e:
        logger.error(f"Error in fetch_and_analyze_content: {e}")
        import traceback
        traceback.print_exc()
        return {
            'success': False,
            'error': str(e)
        }
