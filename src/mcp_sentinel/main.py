# main.py
# The entry point for the CLI. 

import sys
import asyncio
from src.mcp_sentinel.proxy import Proxy

def main():
    # Check if the user provided a command to run the server
    if len(sys.argv) < 2:
        print("Usage: python3 -m src.mcp_sentinel.main <server_command>")
        print("Example: python3 -m src.mcp_sentinel.main python3 dummy_server.py")
        sys.exit(1)

    # Get the server command from the terminal arguments
    # sys.argv[1:] gets everything after the script name
    server_command = sys.argv[1:]
    
    print(f"Starting MCP Sentinel...")
    print(f"Proxying to: {' '.join(server_command)}")
    print("Press Ctrl+C to stop.\n")

    # Create the proxy and run it
    p = Proxy(server_command)
    try:
        asyncio.run(p.run())
    except KeyboardInterrupt:
        print("\nMCP Sentinel stopped.")

if __name__ == "__main__":
    main()