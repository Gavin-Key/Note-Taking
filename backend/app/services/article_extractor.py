import trafilatura
import httpx
from newspaper import Article as NewspaperArticle
from datetime import datetime
from typing import Optional
import logging
import re
import asyncio
from functools import partial
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

from app.models.article import ArticleExtracted

logger = logging.getLogger(__name__)


class ArticleExtractionError(Exception):
    """Exception raised when article extraction fails."""
    pass


def _is_youtube_url(url: str) -> bool:
    """Check if the URL is a YouTube video URL."""
    youtube_patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]+)'
    ]
    return any(re.search(pattern, url) for pattern in youtube_patterns)


def _extract_video_id(url: str) -> Optional[str]:
    """Extract YouTube video ID from URL."""
    patterns = [
        r'(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]+)',
        r'(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]+)'
    ]

    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)

    return None


def _is_twitter_url(url: str) -> bool:
    """Check if the URL is a Twitter/X post URL."""
    return bool(re.search(
        r'(?:https?://)?(?:(?:www|mobile)\.)?(?:twitter\.com|x\.com)/\w+/status/\d+',
        url
    ))


def _extract_tweet_id(url: str) -> Optional[str]:
    """Extract tweet/status ID from a Twitter/X URL."""
    match = re.search(r'/status/(\d+)', url)
    return match.group(1) if match else None


async def _extract_twitter_content(url: str) -> Optional[ArticleExtracted]:
    """
    Extract tweet content using Twitter's oEmbed API.

    Args:
        url: Twitter/X post URL

    Returns:
        ArticleExtracted model with tweet content

    Raises:
        ArticleExtractionError: If extraction fails
    """
    tweet_id = _extract_tweet_id(url)
    if not tweet_id:
        raise ArticleExtractionError(f"Could not extract tweet ID from URL: {url}")

    oembed_url = f"https://publish.twitter.com/oembed?url={url}&omit_script=true"

    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(oembed_url)
            response.raise_for_status()
            data = response.json()
    except httpx.HTTPStatusError as e:
        raise ArticleExtractionError(
            f"Twitter oEmbed API returned status {e.response.status_code} for tweet: {tweet_id}"
        )
    except Exception as e:
        raise ArticleExtractionError(f"Failed to fetch tweet via oEmbed API: {str(e)}")

    html_content = data.get("html", "")
    author_name = data.get("author_name", "Unknown")

    # Strip HTML tags to get clean tweet text
    clean_text = re.sub(r'<[^>]+>', '', html_content).strip()
    # Normalize whitespace
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()

    if not clean_text:
        raise ArticleExtractionError(f"No text content found in tweet: {tweet_id}")

    title = f"Tweet by {author_name}"
    word_count = len(clean_text.split())

    return ArticleExtracted(
        title=title,
        content=clean_text,
        url=url,
        author=author_name,
        publish_date=None,
        word_count=word_count,
        extraction_method="twitter"
    )


async def extract_from_url(url: str) -> ArticleExtracted:
    """
    Extract article content from a URL using Trafilatura with newspaper4k fallback.
    For YouTube URLs, extracts video transcript.
    For Twitter/X URLs, extracts tweet content via oEmbed API.

    Args:
        url: The URL of the article, YouTube video, or tweet to extract

    Returns:
        ArticleExtracted model with content and metadata

    Raises:
        ArticleExtractionError: If extraction fails with all methods
    """
    logger.info(f"Extracting article from URL: {url}")

    # Check if it's a YouTube URL
    if _is_youtube_url(url):
        try:
            article = await _extract_youtube_transcript(url)
            if article:
                logger.info(f"Successfully extracted YouTube transcript: {article.title}")
                return article
        except Exception as e:
            logger.error(f"YouTube transcript extraction failed: {e}")
            raise ArticleExtractionError(f"Failed to extract YouTube transcript: {str(e)}")

    # Check if it's a Twitter/X URL
    if _is_twitter_url(url):
        try:
            article = await _extract_twitter_content(url)
            if article:
                logger.info(f"Successfully extracted tweet: {article.title}")
                return article
        except Exception as e:
            logger.error(f"Twitter extraction failed: {e}")
            raise ArticleExtractionError(f"Failed to extract tweet: {str(e)}")

    # Try Trafilatura first (faster and cleaner)
    try:
        article = await _extract_with_trafilatura(url)
        if article:
            logger.info(f"Successfully extracted with Trafilatura: {article.title}")
            return article
    except Exception as e:
        logger.warning(f"Trafilatura extraction failed: {e}")

    # Fallback to newspaper4k
    try:
        article = await _extract_with_newspaper(url)
        if article:
            logger.info(f"Successfully extracted with newspaper4k: {article.title}")
            return article
    except Exception as e:
        logger.warning(f"Newspaper4k extraction failed: {e}")

    raise ArticleExtractionError(f"Failed to extract article from {url} with all methods")


async def _extract_with_trafilatura(url: str) -> Optional[ArticleExtracted]:
    """Extract article using Trafilatura."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(url)
        response.raise_for_status()
        html = response.text

    # Extract content
    content = trafilatura.extract(
        html,
        include_comments=False,
        include_tables=True,
        no_fallback=False
    )

    if not content:
        return None

    # Extract metadata
    metadata = trafilatura.extract_metadata(html)

    title = metadata.title if metadata and metadata.title else "Untitled Article"
    author = metadata.author if metadata and metadata.author else None
    publish_date = None

    if metadata and metadata.date:
        try:
            publish_date = datetime.fromisoformat(metadata.date.replace('Z', '+00:00'))
        except Exception:
            pass

    word_count = len(content.split())

    return ArticleExtracted(
        title=title,
        content=content,
        url=url,
        author=author,
        publish_date=publish_date,
        word_count=word_count,
        extraction_method="trafilatura"
    )


async def _extract_with_newspaper(url: str) -> Optional[ArticleExtracted]:
    """Extract article using newspaper4k."""
    article = NewspaperArticle(url)

    # Download and parse
    article.download()
    article.parse()

    if not article.text:
        return None

    title = article.title or "Untitled Article"
    content = article.text
    author = ", ".join(article.authors) if article.authors else None
    publish_date = article.publish_date

    word_count = len(content.split())

    return ArticleExtracted(
        title=title,
        content=content,
        url=url,
        author=author,
        publish_date=publish_date,
        word_count=word_count,
        extraction_method="newspaper4k"
    )


def _fetch_youtube_transcript_sync(video_id: str) -> tuple[str, str]:
    """
    Synchronous helper to fetch YouTube transcript.
    Returns tuple of (content, error_message)
    """
    try:
        ytt_api = YouTubeTranscriptApi()
        transcript_list = ytt_api.list(video_id)

        # Try to get manual transcript first
        try:
            transcript = transcript_list.find_manually_created_transcript(['en'])
        except NoTranscriptFound:
            # Fall back to auto-generated
            try:
                transcript = transcript_list.find_generated_transcript(['en'])
            except NoTranscriptFound:
                # Try any available transcript
                transcript = transcript_list.find_transcript(['en', 'en-US', 'en-GB'])

        # Fetch the actual transcript
        transcript_data = transcript.fetch()

        # Combine transcript segments into readable text
        content = "\n\n".join([snippet.text for snippet in transcript_data])
        return content, None

    except TranscriptsDisabled:
        return None, f"Transcripts are disabled for video: {video_id}"
    except NoTranscriptFound:
        return None, f"No transcript found for video: {video_id}"
    except VideoUnavailable:
        return None, f"Video unavailable: {video_id}"
    except Exception as e:
        return None, f"Failed to extract YouTube transcript: {str(e)}"


async def _extract_youtube_transcript(url: str) -> Optional[ArticleExtracted]:
    """
    Extract transcript from a YouTube video.

    Args:
        url: YouTube video URL

    Returns:
        ArticleExtracted model with transcript as content

    Raises:
        ArticleExtractionError: If transcript extraction fails
    """
    video_id = _extract_video_id(url)
    if not video_id:
        raise ArticleExtractionError(f"Could not extract video ID from URL: {url}")

    # Run synchronous YouTube API call in thread pool
    content, error = await asyncio.to_thread(_fetch_youtube_transcript_sync, video_id)

    if error:
        raise ArticleExtractionError(error)

    if not content:
        raise ArticleExtractionError(f"Failed to extract transcript for video: {video_id}")

    # Get video metadata using httpx
    title = f"YouTube Video {video_id}"
    author = None

    try:
        async with httpx.AsyncClient(
            timeout=30.0,
            follow_redirects=True,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
        ) as client:
            response = await client.get(url)
            response.raise_for_status()
            html = response.text

            # Extract title from HTML (simple regex)
            title_match = re.search(r'<title>(.*?)</title>', html, re.DOTALL)
            if title_match:
                title = title_match.group(1).replace(' - YouTube', '').strip()
                # Clean up any newlines or extra whitespace
                title = ' '.join(title.split())

            # Extract author/channel from HTML
            author_match = re.search(r'"author":"(.*?)"', html)
            if author_match:
                author = author_match.group(1)

    except Exception as e:
        # If metadata extraction fails, just use video ID as title
        logger.warning(f"Failed to extract YouTube metadata: {e}")
        title = f"YouTube Video {video_id}"

    word_count = len(content.split())

    return ArticleExtracted(
        title=title,
        content=content,
        url=url,
        author=author,
        publish_date=None,
        word_count=word_count,
        extraction_method="youtube_transcript"
    )


def process_raw_text(text: str, title: str) -> ArticleExtracted:
    """
    Process raw text that was pasted by the user.

    Args:
        text: The article content
        title: The article title

    Returns:
        ArticleExtracted model
    """
    logger.info(f"Processing raw text: {title}")

    word_count = len(text.split())

    return ArticleExtracted(
        title=title,
        content=text,
        url=None,
        author=None,
        publish_date=None,
        word_count=word_count,
        extraction_method="manual"
    )
