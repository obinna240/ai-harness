"""
This is our file system tools: read, write, lists, delete all bounded to the workspace directory.
The workspace directory is a safe place to read and write files.
The workspace directory is defined in the harness/config.py file. 
"""

from pathlib import Path
from harness.tools.registry import tool

WORKSPACE = Path("./workspace").resolve()
WORKSPACE.mkdir(parents=True, exist_ok=True)  # Ensure the workspace directory exists

def _resolve_path(filename: str) -> Path:
    """Resolve the given filename to a path within the workspace."""
    path = WORKSPACE / filename
    if not path.resolve().is_relative_to(WORKSPACE):
        raise ValueError("Access denied: Attempt to access outside the workspace.")
    return path

@tool
def read(path: str) -> str:
    """Read a text file or extract text from a PDF in the workspace."""
    file_path = _resolve_path(path)
    if not file_path.exists():
        return f"error: file '{path}' does not exist."

    if file_path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            return "error: PDF reading requires pypdf. Install project dependencies with 'pip install -r requirements.txt'."

        try:
            reader = PdfReader(str(file_path))
            return "\n\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:
            return f"error: could not read PDF '{path}': {exc}"

    return file_path.read_text(encoding="utf-8")
    

@tool
def write(path: str, content: str) -> str:
    """Write content to a file in the workspace."""
    file_path = _resolve_path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)  # Ensure the parent directory exists
    
    with open(file_path, 'w') as f:
        f.write(content)
    return f"File '{path}' written successfully. {len(content)} bytes written to {path}." 

@tool
def list_files(path: str = ".") -> str:
    file_path = _resolve_path(path)
    if not file_path.is_dir:
        return f"error: path '{path}' does not exist and is not a directory."
    
    """List all files in the workspace."""
    files = [str(p.relative_to(WORKSPACE)) for p in WORKSPACE.rglob('*') if p.is_file()]
    return "\n".join(files) if files else "No files found in the workspace."

@tool
def delete(path: str) -> str:
    """Delete a file in the workspace."""
    file_path = _resolve_path(path)
    if not file_path.exists():
        return f"error: file '{path}' does not exist."
    
    file_path.unlink()
    return f"File '{path}' deleted successfully."


@tool
def delete_all() -> str:
    """Delete all files in the workspace."""
    for file_path in WORKSPACE.rglob('*'):
        if file_path.is_file():
            file_path.unlink()
    return "All files in the workspace have been deleted."

@tool
def mkdir(path: str) -> str:
    """Create a directory in the workspace."""
    dir_path = _resolve_path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return f"Directory '{path}' created successfully."
