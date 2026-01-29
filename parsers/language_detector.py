"""
Language detection module for CodeGuardian.
Identifies programming language from file extension and content analysis.
"""

from pathlib import Path
from typing import Optional

# Extension to language mapping
EXTENSION_MAP = {
    '.py': 'python',
    '.js': 'javascript',
    '.jsx': 'javascript',
    '.ts': 'typescript',
    '.tsx': 'typescript',
    '.java': 'java',
    '.go': 'go',
    '.rs': 'rust',
    '.cpp': 'cpp',
    '.cc': 'cpp',
    '.cxx': 'cpp',
    '.c': 'c',
    '.h': 'c',
    '.cs': 'csharp',
    '.rb': 'ruby',
    '.php': 'php',
    '.swift': 'swift',
    '.kt': 'kotlin',
    '.scala': 'scala',
}

# Language display names
LANGUAGE_NAMES = {
    'python': 'Python',
    'javascript': 'JavaScript',
    'typescript': 'TypeScript',
    'java': 'Java',
    'go': 'Go',
    'rust': 'Rust',
    'cpp': 'C++',
    'c': 'C',
    'csharp': 'C#',
    'ruby': 'Ruby',
    'php': 'PHP',
    'swift': 'Swift',
    'kotlin': 'Kotlin',
    'scala': 'Scala',
}

def detect_language(file_path: str) -> Optional[str]:
    """
    Detect programming language from file extension.
    
    Args:
        file_path: Path to the source file
        
    Returns:
        Language identifier (e.g., 'python', 'javascript') or None if unknown
    """
    path = Path(file_path)
    extension = path.suffix.lower()
    return EXTENSION_MAP.get(extension)

def get_language_name(language: str) -> str:
    """
    Get human-readable language name.
    
    Args:
        language: Language identifier (e.g., 'python')
        
    Returns:
        Display name (e.g., 'Python')
    """
    return LANGUAGE_NAMES.get(language, language.title())

def is_supported(file_path: str) -> bool:
    """
    Check if file language is supported.
    
    Args:
        file_path: Path to check
        
    Returns:
        True if language is supported
    """
    return detect_language(file_path) is not None
