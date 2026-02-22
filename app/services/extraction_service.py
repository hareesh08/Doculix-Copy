"""
Data extraction service for OCR processing.
Implements hybrid extraction: regex preprocessing with LLM fallback.
"""
import re
import json
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import httpx
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic

from app.core.config import settings
from app.core.security import decrypt_secret
from app.models.api_key import APIProvider

logger = logging.getLogger(__name__)


class ExtractionService:
    """Service for extracting structured data from OCR text"""
    
    def __init__(self):
        self._api_key_index = 0  # For round-robin selection
    
    def apply_regex_extraction(
        self, 
        text: str, 
        keywords: List[str],
        regex_patterns: Optional[Dict[str, List[str]]] = None
    ) -> Tuple[Dict[str, str], Dict[str, float]]:
        """
        Apply regex patterns to extract fields from text.
        
        Args:
            text: OCR extracted text
            keywords: List of field names to extract
            regex_patterns: Optional dict mapping field names to list of regex patterns.
                          If not provided, uses generic keyword matching.
            
        Returns:
            Tuple of (extracted_fields, confidence_scores)
        """
        extracted_fields = {}
        confidence_scores = {}
        
        # Normalize text for better matching
        text_lower = text.lower()
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Check if user provided patterns for this keyword
            if regex_patterns and keyword_lower in regex_patterns:
                patterns = regex_patterns[keyword_lower]
                
                for pattern in patterns:
                    try:
                        match = re.search(pattern, text_lower, re.IGNORECASE | re.MULTILINE)
                        if match:
                            # Extract first group if exists, otherwise full match
                            value = match.group(1).strip() if match.lastindex else match.group(0).strip()
                            extracted_fields[keyword] = value
                            # Higher confidence for earlier patterns (more specific)
                            confidence_scores[keyword] = 0.9 - (patterns.index(pattern) * 0.1)
                            break
                    except Exception as e:
                        logger.warning(f"Regex pattern failed for {keyword}: {e}")
                        continue
            else:
                # Generic pattern: look for "keyword: value" format
                generic_pattern = rf"{re.escape(keyword_lower)}[\s:]*([^\n]+)"
                try:
                    match = re.search(generic_pattern, text_lower, re.IGNORECASE)
                    if match:
                        value = match.group(1).strip()
                        extracted_fields[keyword] = value
                        confidence_scores[keyword] = 0.6  # Lower confidence for generic match
                except Exception as e:
                    logger.warning(f"Generic regex failed for {keyword}: {e}")
        
        return extracted_fields, confidence_scores
    
    async def extract_with_llm(
        self,
        text: str,
        keywords: List[str],
        missing_fields: List[str],
        api_keys: List[Dict]
    ) -> Tuple[Dict[str, str], Dict[str, float]]:
        """
        Use LLM to extract fields not found by regex.
        
        Args:
            text: OCR extracted text
            keywords: All keywords to extract
            missing_fields: Fields not found by regex
            api_keys: List of available API keys with provider info
            
        Returns:
            Tuple of (extracted_fields, confidence_scores)
        """
        if not api_keys:
            logger.warning("No API keys available for LLM extraction")
            return {}, {}
        
        if not missing_fields:
            return {}, {}
        
        # Select API key using round-robin
        api_key_info = self._select_api_key(api_keys)
        if not api_key_info:
            logger.error("Failed to select API key")
            return {}, {}
        
        try:
            # Extract based on provider
            if api_key_info["provider"] == APIProvider.OPENAI:
                return await self._extract_with_openai(text, missing_fields, api_key_info["api_key"])
            elif api_key_info["provider"] == APIProvider.ANTHROPIC:
                return await self._extract_with_anthropic(text, missing_fields, api_key_info["api_key"])
            elif api_key_info["provider"] == APIProvider.CUSTOM:
                return await self._extract_with_custom(
                    text, missing_fields, api_key_info["api_key"], api_key_info["endpoint_url"]
                )
            else:
                logger.error(f"Unknown provider: {api_key_info['provider']}")
                return {}, {}
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            return {}, {}
    
    def _select_api_key(self, api_keys: List[Dict]) -> Optional[Dict]:
        """
        Select an API key using round-robin strategy.
        
        Args:
            api_keys: List of API key dictionaries
            
        Returns:
            Selected API key info or None
        """
        if not api_keys:
            return None
        
        # Filter active keys
        active_keys = [k for k in api_keys if k.get("is_active", True)]
        if not active_keys:
            return None
        
        # Round-robin selection
        selected = active_keys[self._api_key_index % len(active_keys)]
        self._api_key_index += 1
        
        return selected
    
    async def _extract_with_openai(
        self, text: str, fields: List[str], api_key: str
    ) -> Tuple[Dict[str, str], Dict[str, float]]:
        """Extract fields using OpenAI API"""
        client = AsyncOpenAI(api_key=api_key)
        
        prompt = self._build_extraction_prompt(text, fields)
        
        try:
            response = await client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a data extraction assistant. Extract the requested fields from the provided text and return them as JSON."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            extracted = self._parse_llm_response(content, fields)
            
            # Assign confidence scores based on LLM extraction
            confidence_scores = {field: 0.8 for field in extracted.keys()}
            
            return extracted, confidence_scores
        except Exception as e:
            logger.error(f"OpenAI extraction failed: {e}")
            raise
    
    async def _extract_with_anthropic(
        self, text: str, fields: List[str], api_key: str
    ) -> Tuple[Dict[str, str], Dict[str, float]]:
        """Extract fields using Anthropic API"""
        client = AsyncAnthropic(api_key=api_key)
        
        prompt = self._build_extraction_prompt(text, fields)
        
        try:
            response = await client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            content = response.content[0].text
            extracted = self._parse_llm_response(content, fields)
            
            # Assign confidence scores
            confidence_scores = {field: 0.8 for field in extracted.keys()}
            
            return extracted, confidence_scores
        except Exception as e:
            logger.error(f"Anthropic extraction failed: {e}")
            raise
    
    async def _extract_with_custom(
        self, text: str, fields: List[str], api_key: str, endpoint_url: str
    ) -> Tuple[Dict[str, str], Dict[str, float]]:
        """Extract fields using custom endpoint"""
        prompt = self._build_extraction_prompt(text, fields)
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    endpoint_url,
                    json={
                        "prompt": prompt,
                        "temperature": 0.1,
                        "max_tokens": 500
                    },
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    }
                )
                response.raise_for_status()
                
                data = response.json()
                # Assume custom endpoint returns {"response": "..."} or {"text": "..."}
                content = data.get("response") or data.get("text") or data.get("content", "")
                
                extracted = self._parse_llm_response(content, fields)
                confidence_scores = {field: 0.8 for field in extracted.keys()}
                
                return extracted, confidence_scores
        except Exception as e:
            logger.error(f"Custom endpoint extraction failed: {e}")
            raise
    
    def _build_extraction_prompt(self, text: str, fields: List[str]) -> str:
        """Build prompt for LLM extraction"""
        fields_str = ", ".join(fields)
        
        prompt = f"""Extract the following fields from the text below: {fields_str}

Text:
{text[:2000]}  # Limit text length

Return the extracted data as a JSON object with the field names as keys. If a field is not found, omit it from the response.
Example format: {{"field1": "value1", "field2": "value2"}}

Only return the JSON object, no additional text."""
        
        return prompt
    
    def _parse_llm_response(self, content: str, expected_fields: List[str]) -> Dict[str, str]:
        """Parse LLM response and extract JSON data"""
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{[^}]+\}', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                data = json.loads(json_str)
                
                # Filter to only expected fields
                extracted = {
                    field: str(data[field])
                    for field in expected_fields
                    if field in data and data[field]
                }
                return extracted
            else:
                logger.warning("No JSON found in LLM response")
                return {}
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            return {}
        except Exception as e:
            logger.error(f"Error parsing LLM response: {e}")
            return {}
    
    def calculate_confidence_scores(
        self,
        regex_fields: Dict[str, str],
        regex_scores: Dict[str, float],
        llm_fields: Dict[str, str],
        llm_scores: Dict[str, float]
    ) -> Dict[str, float]:
        """
        Combine confidence scores from regex and LLM extraction.
        
        Args:
            regex_fields: Fields extracted by regex
            regex_scores: Confidence scores from regex
            llm_fields: Fields extracted by LLM
            llm_scores: Confidence scores from LLM
            
        Returns:
            Combined confidence scores
        """
        combined_scores = {}
        
        # Add regex scores
        combined_scores.update(regex_scores)
        
        # Add LLM scores (only for fields not found by regex)
        for field, score in llm_scores.items():
            if field not in combined_scores:
                combined_scores[field] = score
        
        return combined_scores


# Singleton instance
extraction_service = ExtractionService()
