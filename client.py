import asyncio
import os
from dotenv import load_dotenv

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_groq import ChatGroq
from langchain.agents import create_agent

load_dotenv()

async def main():
    try:
        # Validate API Key
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            raise ValueError("GROQ_API_KEY not found in environment")

        # Initialize MCP Client
        client = MultiServerMCPClient(
            {
                "math": {
                    "command": "python",
                    "args": ["mathserver.py"],
                    "transport": "stdio",
                },
                # Remove this if not used OR actually use it
                "weather": {
                    "url": "http://localhost:8000/mcp",
                    "transport": "streamable-http",
                }
            }
        )

        # Load tools
        tools = await client.get_tools()
        if not tools:
            raise RuntimeError("No tools loaded from MCP servers")

        print(f"Loaded {len(tools)} tools")

        # Initialize model
        model = ChatGroq(model="llama-3.3-70b-versatile")

        # Create agent
        agent = create_agent(model, tools)

        # Invoke agent (FIXED INPUT FORMAT)
        response = await agent.ainvoke(
            {"messages": [{"role": "user", "content": "What is 12345 * 67890?"}]}
        )

        weather_response = await agent.ainvoke(
            {"messages": [{"role": "user", "content": "What is the weather in New York?"}]}
        )

        print("Final Response:", response["messages"][-1].content)
        print("Weather Response:", weather_response["messages"][-1].content)

    except Exception as e:
        print("ERROR:", str(e))


if __name__ == "__main__":
    asyncio.run(main())

# from langchain_mcp_adapters.client import MultiServerMCPClient
# from langchain_groq import ChatGroq
# from dotenv import load_dotenv
# import asyncio
# import os
# import re

# load_dotenv()

# async def main():
#     client = MultiServerMCPClient({
#         "math": {
#             "command": "python",
#             "args": ["mathserver.py"],
#             "transport": "stdio"
#         },
#         "weather": {
#             "url": "http://localhost:8000/mcp",
#             "transport": "streamable-http"
#         }
#     })

#     try:
#         tools = await client.get_tools()
#         tool_map = {tool.name: tool for tool in tools}
#         print("Loaded tools:", list(tool_map.keys()))
#     except Exception as e:
#         print("Error loading tools:", e)
#         return

#     model = ChatGroq(
#         model="llama-3.1-8b-instant",
#         api_key=os.getenv("GROQ_API_KEY")
#     )

#     user_query = "What is 12345 * 67890?"

#     # 🔹 Step 1: Ask model what to do
#     prompt = f"""
#                 You are a tool-using assistant.

#                 Available tools:
#                 - add(a, b)
#                 - multiply(a, b)
#                 - get_weather(city)

#                 If a math operation is required, respond STRICTLY in this format:
#                 TOOL: tool_name
#                 ARGS: a=..., b=...

#                 User Query: {user_query}
#             """

#     response = await model.ainvoke(prompt)
#     output = response.content.strip()

#     print("\nModel Decision:\n", output)

#     # 🔹 Step 2: Parse tool call
#     tool_match = re.search(r"TOOL:\s*(\w+)", output)
#     args_match = re.search(r"ARGS:\s*(.*)", output)

#     if not tool_match or not args_match:
#         print("Failed to parse tool call.")
#         return

#     tool_name = tool_match.group(1)
#     args_str = args_match.group(1)

#     # Convert args string to dict
#     args = {}
#     for pair in args_str.split(","):
#         key, value = pair.split("=")
#         args[key.strip()] = int(value.strip())

#     # 🔹 Step 3: Execute tool
#     if tool_name not in tool_map:
#         print(f"Tool {tool_name} not found")
#         return

#     tool = tool_map[tool_name]
#     result = await tool.ainvoke(args)

#     print("\nTool Execution Result:", result)

#     # 🔹 Step 4: Final response generation
#     final_prompt = f"""
#                         User asked: {user_query}

#                         Tool used: {tool_name}
#                         Tool result: {result}

#                         Provide final answer.
#                     """

#     final_response = await model.ainvoke(final_prompt)

#     print("\nFinal Answer:", final_response.content)


# asyncio.run(main())