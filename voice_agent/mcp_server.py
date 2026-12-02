"""
MCP server exposing file operations (read, write, list) as tools.
Run standalone: python mcp_server.py
"""
from pathlib import Path
from mcp.server.mcpserver import MCPServer as FastMCP

mcp = FastMCP("voice-agent-files")

PROJECT_ROOT = None  # set via set_project tool


@mcp.tool()
def set_project(path: str) -> str:
    """Select the project folder all other file tools operate in."""
    global PROJECT_ROOT
    p = Path(path).expanduser().resolve()
    if not p.is_dir():
        return f"Error: {p} is not a valid folder."
    PROJECT_ROOT = p
    return f"Project set to {p}"


@mcp.tool()
def list_files(max_files: int = 40) -> str:
    """List files in the selected project folder."""
    if PROJECT_ROOT is None:
        return "Error: no project folder selected. Call set_project first."
    ignore = {".git", "node_modules", "venv", "__pycache__", ".venv"}
    files = []
    for p in sorted(PROJECT_ROOT.rglob("*")):
        if any(part in ignore for part in p.parts):
            continue
        if p.is_file():
            files.append(str(p.relative_to(PROJECT_ROOT)))
        if len(files) >= max_files:
            break
    return "\n".join(files) if files else "No files found."


@mcp.tool()
def read_file(filename: str) -> str:
    """Read and return the content of a file in the project folder."""
    if PROJECT_ROOT is None:
        return "Error: no project folder selected."
    target = (PROJECT_ROOT / filename).resolve()
    if not str(target).startswith(str(PROJECT_ROOT)):
        return "Error: file is outside the project folder."
    if not target.exists():
        return f"Error: {filename} not found."
    return target.read_text(encoding="utf-8", errors="replace")


@mcp.tool()
def write_file(filename: str, content: str) -> str:
    """Write content to a file in the project folder, overwriting it."""
    if PROJECT_ROOT is None:
        return "Error: no project folder selected."
    target = (PROJECT_ROOT / filename).resolve()
    if not str(target).startswith(str(PROJECT_ROOT)):
        return "Error: file is outside the project folder."
    target.write_text(content, encoding="utf-8")
    return f"Written {filename} ({len(content)} chars)."

@mcp.tool()
def run_command(command: str, timeout: int = 30) -> str:
    """Run a shell command inside the project folder and return its output."""
    import subprocess

    if PROJECT_ROOT is None:
        return "Error: no project folder selected."
    try:
        result = subprocess.run(
            command, cwd=PROJECT_ROOT, shell=True,
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout}s."
    output = (result.stdout or "") + (result.stderr or "")
    status = "SUCCESS" if result.returncode == 0 else f"FAILED (exit {result.returncode})"
    return f"{status}\n{output.strip()[:2000]}"


@mcp.tool()
def git_backup(filename: str) -> str:
    """Commit the current state of a file to Git before editing it."""
    import subprocess

    if PROJECT_ROOT is None:
        return "Error: no project folder selected."

    def run(args):
        return subprocess.run(["git", "-C", str(PROJECT_ROOT)] + args, capture_output=True, text=True)

    run(["add", filename])
    result = run(["commit", "-m", f"Auto-backup before edit: {filename}"])
    combined = (result.stdout + result.stderr).lower()
    if result.returncode != 0 and "nothing to commit" not in combined and "no changes added" not in combined:
        return f"Backup failed: {result.stderr.strip()}"
    return f"Backed up {filename}."

if __name__ == "__main__":
    mcp.run()