import asyncio
import os

from anthropic import Anthropic
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")
claude = Anthropic()  # reads ANTHROPIC_API_KEY from .env


async def main():
    # Start our MCP server as a subprocess and talk to it over stdio
    params = StdioServerParameters(command="uv", args=["run", "mcp_server.py"])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Ask the server which tools it has, in the format Claude expects
            listed = await session.list_tools()
            tools = [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.inputSchema,
                }
                for t in listed.tools
            ]
            print("Connected. Tools:", [t["name"] for t in tools])
            print("Type 'exit' to quit.")

            messages = []
            while True:
                user_text = input("\nYou: ").strip()
                if user_text.lower() in {"exit", "quit"}:
                    break
                messages.append({"role": "user", "content": user_text})

                # Loop until Claude gives a final answer (it may call tools first)
                while True:
                    response = claude.messages.create(
                        model=MODEL,
                        max_tokens=1000,
                        messages=messages,
                        tools=tools,
                    )
                    messages.append({"role": "assistant", "content": response.content})

                    if response.stop_reason != "tool_use":
                        text = "".join(b.text for b in response.content if b.type == "text")
                        print("\nClaude:", text)
                        break

                    results = []
                    for block in response.content:
                        if block.type == "tool_use":
                            print(f"[calling {block.name} with {block.input}]")
                            result = await session.call_tool(block.name, block.input)
                            text = "".join(c.text for c in result.content if c.type == "text")
                            results.append(
                                {
                                    "type": "tool_result",
                                    "tool_use_id": block.id,
                                    "content": text,
                                    "is_error": bool(result.isError),
                                }
                            )
                    messages.append({"role": "user", "content": results})


if __name__ == "__main__":
    asyncio.run(main())