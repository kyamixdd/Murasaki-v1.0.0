# IDE compatibility notes

I keep the core integration portable by exposing an MCP server and CLI. An IDE can use Murasaki when it can connect to an MCP server or launch a local process and pass tool calls through.

I do not claim that one installable native plugin works in every IDE. Native extension APIs and MCP support vary by editor and version. For environments without MCP support, I would build a thin IDE-specific adapter that calls the same CLI or local service.

Before treating an IDE as supported, I verify:
1. The client can start the configured server.
2. The client lists the Murasaki tools.
3. The workspace path resolves to the intended project.
4. A read-only inspection works.
5. A test task completes and returns evidence.
6. Restarting the IDE preserves the configuration.

The examples in `integrations/` are starting points. I check the editor's current configuration format before using them because client settings can change between releases.
