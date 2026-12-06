# proxy.py
# The middleman. Intercepts traffic, runs security checks, and blocks bad tools.

import asyncio
import sys
import json
from src.mcp_sentinel.static_layer import analyze_tool
from src.mcp_sentinel.diff_layer import check_tool
from src.mcp_sentinel.logger import save_verdict

class Proxy:
    def __init__(self, server_command):
        self.server_command = server_command
        self.server = None

    async def start_server(self):
        # Launches the MCP server as a background process
        self.server = await asyncio.create_subprocess_exec(
            *self.server_command,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )

    async def client_to_server(self):
        # Listens for messages from the AI, and forwards them to the server
        while True:
            line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not line:
                break
            self.server.stdin.write(line.encode())
            await self.server.stdin.drain()

    async def server_to_client(self):
        # Listens for replies from the server, checks them, and sends to the AI
        while True:
            line = await self.server.stdout.readline()
            if not line:
                break

            try:
                # Convert the text reply into a Python dictionary
                message = json.loads(line)
                # Run our security checkpoint
                message = self.check_tools(message) 
                # Convert it back to text
                line = (json.dumps(message) + "\n").encode()
            except json.JSONDecodeError:
                pass

            # Send the message to the AI
            sys.stdout.write(line.decode())
            sys.stdout.flush()

    def check_tools(self, message):
        # If the message is not a tool list, just pass it through
        if "result" not in message or "tools" not in message["result"]:
            return message 

        print("\n[PROXY] Intercepted tools/list response!", file=sys.stderr)
        safe_tools = []

        # Loop through every tool the server sent
        for tool in message["result"]["tools"]:
            # If it's safe, keep it. If not, it gets dropped.
            if self.is_safe(tool):
                safe_tools.append(tool)

        # Replace the server's list with only our safe tools
        message["result"]["tools"] = safe_tools
        return message

    def is_safe(self, tool):
        name = tool.get("name", "unknown")
        desc = tool.get("description", "")

        # 1. Check for hidden Unicode (Static Layer)
        verdict = analyze_tool(name, desc, tool)
        
        # 2. Check for Rug Pulls (Diff Layer)
        diff_status = check_tool(tool)

        # 3. If the diff layer caught a change, update the verdict
        if diff_status == "changed":
            verdict.decision = "block"
            verdict.layer = "diff"
            verdict.reason = "Rug pull detected (changed)"

        # 4. NOW we log the final, true decision to the GUI
        save_verdict(verdict)

        # 5. Return True (allow) or False (block)
        if verdict.decision == "block":
            print(f"[BLOCKED] '{name}'", file=sys.stderr)
            return False
        else:
            print(f"[ALLOWED] '{name}'", file=sys.stderr)
            return True

    async def run(self):
        await self.start_server()
        await asyncio.gather(
            self.client_to_server(),
            self.server_to_client(),
        )

if __name__ == "__main__":
    command = [sys.executable, "docker/servers/benign/dummy_server.py"]
    p = Proxy(command)
    try:
        asyncio.run(p.run())
    except KeyboardInterrupt:
        print("\nProxy stopped.")