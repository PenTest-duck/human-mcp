# Human MCP

<a href="https://cursor.com/en-US/install-mcp?name=human-mcp&config=eyJjb21tYW5kIjoidXYgcnVuIC0tZGlyZWN0b3J5IC9Vc2Vycy9wZW50ZXN0LWR1Y2svRGVza3RvcC9odW1hbi1tY3AgcHl0aG9uIG1haW4ucHkifQ%3D%3D"><img src="https://cursor.com/deeplink/mcp-install-dark.svg" alt="Add human-mcp MCP server to Cursor" height="32" /></a>

A human-in-the-loop MCP server for coding agents. Enables AI assistants to ask questions and delegate tasks to human developers via a simple popup interface.

## Tools

### `ask`
Ask the human developer a question when you need clarification, preferences, or more details.

### `delegate`
Request the human to perform an action you cannot do yourself (e.g., setting env vars, cloud setup, difficult installations).

## Installation

### Prerequisites

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (recommended) or pip

### Setup

```bash
cd /Users/pentest-duck/Desktop/human-mcp
uv sync
```

---

## Cursor Configuration

Add to your Cursor MCP settings file:

**macOS**: `~/.cursor/mcp.json`  
**Windows**: `%USERPROFILE%\.cursor\mcp.json`

```json
{
  "mcpServers": {
    "human-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/Users/pentest-duck/Desktop/human-mcp",
        "python",
        "main.py"
      ]
    }
  }
}
```

After adding, restart Cursor or reload the MCP servers.

---

## Windsurf Configuration

Add to your Windsurf MCP settings file:

**macOS**: `~/.codeium/windsurf/mcp_config.json`  
**Windows**: `%USERPROFILE%\.codeium\windsurf\mcp_config.json`

```json
{
  "mcpServers": {
    "human-mcp": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "/Users/pentest-duck/Desktop/human-mcp",
        "python",
        "main.py"
      ]
    }
  }
}
```

After adding, restart Windsurf or reload the MCP servers.

---

## Usage

Once configured, the AI assistant can use:

- **`ask`**: Opens a popup asking you a question. Type your answer and submit.
- **`delegate`**: Opens a popup describing a task for you to complete. Perform the task, then describe the result.

The popup appears on top of other windows. Submit with the button or `Ctrl+Enter`.