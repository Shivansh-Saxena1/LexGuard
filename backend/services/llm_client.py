"""LLM Client - Mistral via OpenRouter"""
import json
import logging
import os
import re
from typing import Optional

logger = logging.getLogger(__name__)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODEL = "openrouter/free"


class LLMClient:
    def __init__(self):
        self.client = None
        self.model = OPENROUTER_MODEL
        self._available = False
        self._init_client()

    def _init_client(self):
        try:
            from openai import OpenAI
            api_key = OPENROUTER_API_KEY or ""
            if not api_key:
                logger.warning("OPENROUTER_API_KEY not set. LLM analysis disabled.")
                self._available = False
                return

            self.client = OpenAI(
                base_url=OPENROUTER_BASE_URL,
                api_key=api_key,
                default_headers={
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "LexGuard V3",
                },
            )
            self._available = True
            logger.info("✅ OpenRouter LLM client initialized.")
        except Exception as e:
            logger.warning(f"Could not initialize LLM client: {e}")
            self._available = False

    @property
    def is_available(self) -> bool:
        return self._available

    def _get_content(self, response) -> Optional[str]:
        """Safely extract content from OpenAI response."""
        content = response.choices[0].message.content
        if content is None:
            return None
        return str(content)

    def analyze_clause(self, clause_text: str, context: str = "") -> Optional[dict]:
        if not self._available or not self.client:
            return None
        prompt = f"""Analyze this Indian contract clause for risk:
{clause_text}

Return ONLY this JSON (no other text):
{{"risk_level":"LOW/MEDIUM/HIGH/CRITICAL","risk_score":0-100,"category":"LIABILITY|INDEMNITY|TERMINATION|PAYMENT|IP|CONFIDENTIALITY|WARRANTY|COMPLIANCE|DISPUTE|GENERAL","explanation":"brief","recommendation":"brief","flags":["flag1"],"plain_english":"brief","one_sided":true/false}}"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=8000,
            )
            content = self._get_content(response)
            if content is None:
                logger.warning("LLM returned None content for analyze_clause")
                return None
            return self._parse_json_response(content)
        except Exception as e:
            logger.error(f"LLM analyze_clause error: {e}")
            return None

    def generate_summary(self, text: str) -> Optional[str]:
        if not self._available or not self.client:
            return None
        prompt = f"""Summarize this contract in 2-3 sentences, highlighting key risks for an Indian business:
---
{text[:3000]}
---
Return only the summary text, no JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=300,
            )
            content = self._get_content(response)
            if content is None:
                logger.warning("LLM returned None content for generate_summary")
                return None
            return content.strip()
        except Exception as e:
            logger.error(f"LLM generate_summary error: {e}")
            return None

    def compare_clauses(self, clause1: str, clause2: str) -> Optional[dict]:
        if not self._available or not self.client:
            return None
        prompt = f"""Compare these two contract clauses and identify differences:
Clause A: {clause1}
Clause B: {clause2}

Return JSON: {{"differences": ["diff1", "diff2"], "risk_impact": "LOW/MEDIUM/HIGH/CRITICAL", "recommendation": "text"}}
Return ONLY valid JSON."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3,
                max_tokens=500,
            )
            content = self._get_content(response)
            if content is None:
                logger.warning("LLM returned None content for compare_clauses")
                return None
            return self._parse_json_response(content)
        except Exception as e:
            logger.error(f"LLM compare_clauses error: {e}")
            return None

    def _parse_json_response(self, content: str) -> Optional[dict]:
        """Parse JSON from LLM response, handling markdown code blocks."""
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            pass

        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", content, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass

        logger.warning(f"Could not parse LLM JSON response: {content[:200]}")
        return None


_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    global _client
    if _client is None:
        _client = LLMClient()
    return _client