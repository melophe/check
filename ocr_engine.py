"""
OCR engine module
Fast OCR using Windows OCR API.
"""
import re
import asyncio
import io
from PIL import Image

# Windows OCR API
import winocr


def extract_text(image: Image.Image) -> str:
    """Extract text from image using Windows OCR API.

    Args:
        image: PIL Image object.

    Returns:
        Extracted and cleaned text.
    """
    # Run async processing synchronously
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        raw_text = loop.run_until_complete(_async_ocr(image))
    finally:
        loop.close()

    # Clean text
    text = clean_text(raw_text)

    return text


async def _async_ocr(image: Image.Image) -> str:
    """Run OCR asynchronously."""
    # Windows OCR (Japanese)
    result = await winocr.recognize_pil(image, 'ja')
    return result.text


def clean_text(text: str) -> str:
    """Clean OCR result text."""

    # Convert full-width space to half-width
    text = text.replace('\u3000', ' ')

    # Remove spaces between Japanese characters
    jp_chars = r'[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF\u3001-\u3003\u300C-\u300F\uFF01-\uFF5E]'

    # Repeatedly remove spaces between Japanese characters
    prev_text = ""
    while prev_text != text:
        prev_text = text
        text = re.sub(f'({jp_chars})\\s+({jp_chars})', r'\1\2', text)

    # Fix single character spacing pattern (e.g., "あ い う" → "あいう")
    text = re.sub(r'(\S)\s(\S)\s(\S)\s(\S)', r'\1\2\3\4', text)

    # Remove isolated middle dots and spaces
    text = re.sub(r'\s*・\s*', '', text)

    # Remove spaces between numbers and Japanese characters
    text = re.sub(r'(\d)\s+([ぁ-んァ-ン一-龥])', r'\1\2', text)
    text = re.sub(r'([ぁ-んァ-ン一-龥])\s+(\d)', r'\1\2', text)

    # Reduce consecutive blank lines to one
    text = re.sub(r'\n{3,}', '\n\n', text)

    # Strip whitespace from each line
    lines = [line.strip() for line in text.split('\n')]

    # Remove empty lines
    lines = [line for line in lines if line]

    text = '\n'.join(lines)

    # Strip leading/trailing whitespace
    text = text.strip()

    return text
