from __future__ import annotations

import re


_re_many_spaces = re.compile(r"[ \t\u00A0]{2,}")
_re_many_newlines = re.compile(r"\n{3,}")
_re_hyphen_linebreak = re.compile(r"(\w)-\n(\w)")
_re_linebreak_between_words = re.compile(r"(?<!\n)\n(?!\n)")


def clean_resume_text(raw_text: str) -> str:
    """
    Normalize resume text to improve downstream LLM quality.
    - Fix hyphenated line breaks: 'man-\nager' -> 'manager'
    - Convert single newlines inside paragraphs to spaces
    - Collapse excessive whitespace
    """
    text = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n")
    text = _re_hyphen_linebreak.sub(r"\1\2", text)
    text = _re_linebreak_between_words.sub(" ", text)
    text = _re_many_spaces.sub(" ", text)
    text = _re_many_newlines.sub("\n\n", text)
    return text.strip()


def truncate_text(text: str, max_chars: int = 6000) -> str:
    if max_chars <= 0:
        return ""
    text = text or ""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "…"


def prepare_resume_text(raw_text: str, max_chars: int = 6000) -> str:
    return truncate_text(clean_resume_text(raw_text), max_chars=max_chars)
