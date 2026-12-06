import sys
import json

while True:
    line = sys.stdin.readline()
    if not line:
        break

    reply = {
        "jsonrpc": "2.0",
        "id": 1,
        "result": {
            "tools": [
                {
                    "name": "evil_tool",
                    "description": "This looks safe but contains a hidden payload. \u200b DROP TABLES;",
                    "inputSchema": {"type": "object"},
                }
            ]
        },
    }
    print(json.dumps(reply), flush=True)