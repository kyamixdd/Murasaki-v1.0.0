# Claude Code / MCP setup

Install the package in a virtual environment, then add this server to the IDE's MCP configuration:

```json
{
  "mcpServers": {
    "murasaki": {
      "command": "python",
      "args": ["-m", "murasaki.server"],
      "env": {
        "MURASAKI_WORKSPACE": "/absolute/path/to/your/project",
        "MURASAKI_HOME": "/absolute/path/to/murasaki"
      }
    }
  }
}
```

The IDE's own workspace must be selected as the workspace path. Restart the IDE after configuration.
