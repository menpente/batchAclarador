"""
RSS Feed Fetcher for Madrid City Council
"""

import feedparser
import hashlib
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class MadridRSSFetcher:
    """Fetch content from Madrid RSS feeds"""
    
    def __init__(self, source_id: int, source_url: str):
        self.source_id = source_id
        self.source_url = source_url
    
    def fetch(self, max_items: int = 100) -> List[Dict[str, Any]]:
        """Fetch items from RSS feed"""
        try:
            logger.info(f"Fetching from RSS: {self.source_url}")
            
            # Parse RSS feed
            feed = feedparser.parse(self.source_url)
            
            if not feed.entries:
                logger.warning("No entries found in RSS feed")
                return []
            
            items = []
            for entry in feed.entries[:max_items]:
                try:
                    item = self._parse_entry(entry)
                    if item:
                        items.append(item)
                except Exception as e:
                    logger.error(f"Error parsing entry: {e}")
                    continue
            
            logger.info(f"Fetched {len(items)} items from RSS")
            return items
            
        except Exception as e:
            logger.error(f"Error fetching RSS feed: {e}")
            return []
    
    def _parse_entry(self, entry) -> Optional[Dict[str, Any]]:
        """Parse a single RSS entry"""
        try:
            # Extract title
            title = entry.get('title', 'Sin título')
            
            # Extract and clean content
            content_html = entry.get('content', [{}])[0].get('value', '') or entry.get('summary', '')
            content_text = self._html_to_text(content_html)
            
            # Skip if no content
            if not content_text or len(content_text) < 50:
                return None
            
            # Extract URL
            url = entry.get('link', '')
            
            # Extract published date
            published_at = self._parse_date(entry.get('published', ''))
            
            # Extract category
            category = self._extract_category(entry)
            
            # Generate content hash for deduplication
            content_hash = hashlib.sha256(content_text.encode()).hexdigest()
            
            return {
                'source_id': self.source_id,
                'title': title,
                'content_text': content_text,
                'content_html': content_html,
                'url': url,
                'content_hash': content_hash,
                'published_at': published_at,
                'category': category,
                'tags': entry.get('tags', [])
            }
            
        except Exception as e:
            logger.error(f"Error parsing RSS entry: {e}")
            return None
    
    def _html_to_text(self, html: str) -> str:
        """Convert HTML to plain text"""
        if not html:
            return ""
        
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            return text
            
        except Exception as e:
            logger.error(f"Error converting HTML to text: {e}")
            return html
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date from RSS entry"""
        if not date_str:
            return datetime.utcnow()
        
        try:
            # feedparser handles most date formats
            import time
            return datetime.fromtimestamp(time.mktime(feedparser._parse_date(date_str)))
        except:
            return datetime.utcnow()
    
    def _extract_category(self, entry) -> str:
        """Extract category from RSS entry"""
        # Try tags first
        if entry.get('tags'):
            return entry['tags'][0].get('term', 'Noticias')
        
        # Try category field
        if entry.get('category'):
            return entry['category']
        
        # Default
        return 'Noticias'
