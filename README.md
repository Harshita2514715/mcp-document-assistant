# MCP Document Assistant

A small MCP (Model Context Protocol) server for reading and editing documents,
built while learning MCP. Project 1 of my QA + AI portfolio.

## Tools
- `read_doc_contents`: return the contents of a document
- `edit_document`: replace text in a document

## Run it
```
uv sync
uv run mcp dev mcp_server.py
```

Requires Python 3.11+, [uv](https://docs.astral.sh/uv/) and Node.js (for the MCP Inspector).