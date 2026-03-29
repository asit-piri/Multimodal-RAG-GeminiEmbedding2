import re
import os
import logging

logger = logging.getLogger(__name__)


def extract_keywords_from_filename(filename: str) -> str:
    """Extract meaningful keywords from a filename.
    'proejct for students hindi.mp4' -> 'project for students hindi'
    'w&l hindi.mp4' -> 'w l hindi work learn'
    """
    name = os.path.splitext(filename)[0]

    # Replace common separators with spaces
    name = re.sub(r"[_\-\.&+]", " ", name)

    # Remove non-alphanumeric (keep spaces)
    name = re.sub(r"[^a-zA-Z0-9\s]", " ", name)

    # Normalize whitespace
    name = re.sub(r"\s+", " ", name).strip().lower()

    # Expand common abbreviations
    expansions = {
        "w&l": "work and learn",
        "w l": "work and learn",
        "wl": "work and learn",
        "proj": "project",
        "dev": "development",
        "eng": "engineering english",
        "intro": "introduction",
        "tut": "tutorial",
        "ep": "episode",
        "pt": "part",
        "lec": "lecture",
        "hw": "homework",
    }

    expanded = name
    for abbr, full in expansions.items():
        expanded = re.sub(r"\b" + re.escape(abbr) + r"\b", full, expanded)

    return expanded


def build_rich_description(
    filename: str,
    source_type: str,
    description: str = "",
    tags: str = "",
) -> str:
    """Build a rich, searchable text description for a media file."""
    keywords = extract_keywords_from_filename(filename)

    parts = []

    # Type label
    type_label = source_type.capitalize()
    parts.append(f"This is a {type_label} file named '{filename}'.")

    # Extracted keywords
    parts.append(f"Keywords from filename: {keywords}.")

    # User-provided description
    if description.strip():
        parts.append(f"Description: {description.strip()}")

    # User-provided tags
    if tags.strip():
        parts.append(f"Tags: {tags.strip()}")

    # Language detection from filename
    lang_hints = {
        "hindi": "This content is in Hindi language.",
        "english": "This content is in English language.",
        "urdu": "This content is in Urdu language.",
        "spanish": "This content is in Spanish language.",
        "french": "This content is in French language.",
    }
    lower_name = filename.lower()
    for lang, hint in lang_hints.items():
        if lang in lower_name:
            parts.append(hint)

    return " ".join(parts)
