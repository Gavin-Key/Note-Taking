import httpx
import json
import logging
import re
from typing import Dict, List, Tuple, Optional

from app.config import settings

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """Exception raised when LLM service encounters an error."""
    pass


class OllamaService:
    """Service for interacting with Ollama API."""

    def __init__(self):
        self.base_url = settings.OLLAMA_URL
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT
        logger.info(f"LLM Service initialized: URL={self.base_url}, Model={self.model}, Timeout={self.timeout}")

    async def _generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate text using Ollama API.

        Args:
            prompt: The user prompt
            system_prompt: Optional system prompt for context

        Returns:
            Generated text from the model
        """
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        if system_prompt:
            payload["system"] = system_prompt

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                logger.info(f"Sending request to Ollama: URL={url}, Model={self.model}")
                logger.debug(f"Request payload: {payload}")

                response = await client.post(url, json=payload)
                response.raise_for_status()

                result = response.json()
                logger.info(f"Ollama response received successfully")
                return result.get("response", "")

        except httpx.TimeoutException:
            logger.error("Ollama request timed out")
            raise LLMServiceError("LLM request timed out")
        except httpx.HTTPStatusError as e:
            logger.error(f"Ollama HTTP status error: {e.response.status_code} - {e.response.text}")
            raise LLMServiceError(f"LLM service error: {e}")
        except httpx.HTTPError as e:
            logger.error(f"Ollama HTTP error: {e}")
            raise LLMServiceError(f"LLM service error: {e}")
        except Exception as e:
            logger.error(f"Unexpected error calling Ollama: {e}")
            raise LLMServiceError(f"Unexpected LLM error: {e}")

    async def extract_notes(self, article_text: str, title: str) -> Tuple[str, List[str], str]:
        """
        Extract notes from an article using the LLM.

        Args:
            article_text: The full article content
            title: The article title

        Returns:
            Tuple of (summary, key_points, detailed_notes)
        """
        system_prompt = (
            "You are a helpful assistant that extracts important information from articles. "
            "Your goal is to create comprehensive, well-organized notes."
        )

        prompt = f"""Extract the most important information from this article titled "{title}".

Article content:
{article_text}

Please provide:

1. SUMMARY: A brief 2-3 sentence summary of the main points

2. KEY POINTS & NOTABLE QUOTES: 5-10 bullet points of the most important takeaways and notable quotes. Include specific language and phrasing from the article for points that are particularly salient, using quotation marks around direct quotes.

3. DETAILED NOTES: Important details, concepts, or information worth remembering

Format your response exactly as follows:

## Summary
[Your 2-3 sentence summary here]

## Key Points & Notable Quotes
- [Key point 1]
- "Notable quote from the article" — context or significance
- [etc.]

## Notes
[Detailed notes in paragraph form or organized sections]
"""

        logger.info(f"Extracting notes for article: {title}")
        response = await self._generate(prompt, system_prompt)

        # Parse the response
        summary, key_points, detailed_notes = self._parse_notes_response(response)

        logger.info(f"Successfully extracted notes with {len(key_points)} key points")
        return summary, key_points, detailed_notes

    def _parse_notes_response(self, response: str) -> Tuple[str, List[str], str]:
        """Parse the LLM response into structured components."""
        lines = response.strip().split('\n')

        summary = ""
        key_points = []
        detailed_notes = ""

        current_section = None

        for line in lines:
            line = line.strip()

            if line.startswith("## Summary"):
                current_section = "summary"
                continue
            elif line.startswith("## Key Points") or line.startswith("## Key Points & Notable Quotes"):
                current_section = "key_points"
                continue
            elif line.startswith("## Notes") or line.startswith("## Detailed Notes"):
                current_section = "notes"
                continue

            if current_section == "summary" and line:
                summary += line + " "
            elif current_section == "key_points" and line.startswith("-"):
                # Remove leading dash and whitespace
                key_points.append(line[1:].strip())
            elif current_section == "notes" and line:
                detailed_notes += line + "\n"

        # Fallback: if parsing failed, use the entire response
        if not summary and not key_points and not detailed_notes:
            summary = response[:200] + "..." if len(response) > 200 else response
            key_points = ["See detailed notes for information"]
            detailed_notes = response

        return summary.strip(), key_points, detailed_notes.strip()

    async def extract_topics(self, article_text: str, title: str, existing_tags: Optional[List[str]] = None) -> List[str]:
        """
        Extract topic tags from an article.

        Args:
            article_text: The full article content
            title: The article title
            existing_tags: Optional list of tags already used in the system

        Returns:
            List of 2-5 topic strings
        """
        system_prompt = (
            "You are a helpful assistant that extracts specific, differentiating topic tags from articles. "
            "Focus on what makes each article unique — the specific techniques, applications, arguments, "
            "or subject matter — rather than broad umbrella categories."
        )

        existing_tags_section = ""
        if existing_tags:
            existing_tags_section = f"""
Here are tags already used in the system. PREFER reusing these when they fit, but create new tags when the article covers genuinely new topics:
{', '.join(existing_tags)}
"""

        prompt = f"""Extract 3-5 specific topic tags for this article titled "{title}".

Article content:
{article_text[:2000]}...

IMPORTANT RULES:
- Avoid broad/generic tags like "AI", "Technology", "Machine Learning", or "Science" — assume the reader already knows the general domain.
- Instead, tag the SPECIFIC subject matter: the techniques, tools, applications, debates, people, or domains discussed.
- Tags should help distinguish THIS article from other articles in the same broad field.
- Prefer concrete nouns and specific concepts over abstract categories.

Examples of GOOD vs BAD tags:
- BAD:  AI, Machine Learning, Technology
  GOOD: Retrieval-Augmented Generation, Vector Databases, Document Search
- BAD:  AI, Language Models, Research
  GOOD: Chain-of-Thought Prompting, Reasoning Benchmarks, GPT-4 Evaluation
- BAD:  Web Development, JavaScript, Frontend
  GOOD: React Server Components, Streaming SSR, Next.js App Router
- BAD:  AI, Ethics, Society
  GOOD: AI Regulation, Copyright Law, Training Data Licensing
{existing_tags_section}
Respond with NOTHING but a comma-separated list of tags. No introduction, no explanation, no numbering. Example response format:
Tag One, Tag Two, Tag Three"""

        logger.info(f"Extracting topics for article: {title}")
        response = await self._generate(prompt, system_prompt)

        # Clean preamble: if the LLM added introductory text before the tags,
        # take only the part after the last colon on the first line, or the last
        # non-empty line (models sometimes put tags on a separate line).
        cleaned = response.strip()

        # Strip numbered list prefixes (e.g. "1. Tag, 2. Tag")
        cleaned = re.sub(r'\d+\.\s*', '', cleaned)

        # If response has multiple lines, the tags are likely on the last
        # non-empty line (preamble on earlier lines)
        lines = [l.strip() for l in cleaned.splitlines() if l.strip()]
        if lines:
            # Pick the line with the most commas — that's the tag list
            cleaned = max(lines, key=lambda l: l.count(','))

        # If line still contains a colon (e.g. "Here are the tags: A, B, C"),
        # take the part after the last colon
        if ':' in cleaned:
            cleaned = cleaned.rsplit(':', 1)[-1].strip()

        # Parse comma-separated topics
        topics = [t.strip().strip('-').strip('*').strip() for t in cleaned.split(',')]
        topics = [t for t in topics if t and len(t) > 1 and len(t) <= 60][:settings.MAX_TOPICS_PER_NOTE]

        # Fallback if no topics extracted
        if not topics:
            topics = ["General"]

        logger.info(f"Extracted topics: {topics}")
        return topics


# Global service instance
ollama_service = OllamaService()
