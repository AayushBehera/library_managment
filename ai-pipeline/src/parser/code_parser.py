"""Source code parsing utilities."""

import logging

logger = logging.getLogger(__name__)

# Language detection by extension
EXTENSION_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".java": "java",
    ".rs": "rust",
    ".go": "go",
    ".c": "c",
    ".cpp": "cpp",
    ".h": "c_header",
    ".hpp": "cpp_header",
    ".rb": "ruby",
    ".php": "php",
    ".swift": "swift",
    ".kt": "kotlin",
    ".scala": "scala",
    ".r": "r",
    ".m": "objc",
    ".sql": "sql",
    ".sh": "shell",
    ".bash": "shell",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".json": "json",
    ".xml": "xml",
    ".toml": "toml",
    ".md": "markdown",
    ".tex": "latex",
}


def detect_language(filename: str) -> str:
    """Detect programming language from filename."""
    import os

    _, ext = os.path.splitext(filename)
    return EXTENSION_MAP.get(ext.lower(), "unknown")


def extract_code_structure(code: str, language: str) -> dict:
    """Extract structural information from source code."""
    lines = code.split("\n")

    imports = []
    functions = []
    classes = []
    comments = []

    in_block_comment = False

    for i, line in enumerate(lines):
        stripped = line.strip()

        # Track block comments
        if language in ("c", "cpp", "java", "javascript", "typescript"):
            if "/*" in stripped:
                in_block_comment = True
            if "*/" in stripped:
                in_block_comment = False
                continue

        if in_block_comment:
            comments.append(stripped)
            continue

        # Extract imports
        if stripped.startswith(("import ", "from ", "use ", "#include", "require")):
            imports.append(stripped)

        # Extract function definitions
        if any(stripped.startswith(kw) for kw in ("def ", "function ", "fn ", "func ", "pub fn")):
            functions.append(stripped)

        # Extract class definitions
        if any(kw in stripped for kw in ("class ", "struct ", "interface ", "trait ")):
            if any(stripped.startswith(kw) for kw in ("class ", "struct ", "interface ", "trait ")):
                classes.append(stripped)

        # Extract comments
        if stripped.startswith(("#", "//", "///", "*")):
            comments.append(stripped)

    return {
        "language": language,
        "line_count": len(lines),
        "imports": imports,
        "functions": functions,
        "classes": classes,
        "comment_count": len(comments),
    }
