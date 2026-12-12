# http_proxy.py
# A simple HTTP server that wraps our security checks.

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from src.mcp_sentinel.static_layer import analyze_tool
from src.mcp_sentinel.diff_layer import check_tool
from src.mcp_sentinel.logger import save_verdict

class SentinelHTTPHandler(BaseHTTPRequestHandler):
    
    def do_POST(self):
        # 1. Read the incoming HTTP request body
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        try:
            # 2. Parse the JSON-RPC message
            message = json.loads(post_data)
            
            # 3. Run our security check (Static and Diff layers)
            if "result" in message and "tools" in message.get("result", {}):
                safe_tools = []
                for tool in message["result"]["tools"]:
                    name = tool.get("name", "unknown")
                    desc = tool.get("description", "")
                    
                    verdict = analyze_tool(name, desc, tool)
                    diff_status = check_tool(tool)
                    
                    if diff_status == "changed":
                        verdict.decision = "block"
                        verdict.layer = "diff"
                        verdict.reason = "Rug pull detected (changed)"
                        
                    save_verdict(verdict)
                    
                    if verdict.decision != "block":
                        safe_tools.append(tool)
                        
                # Replace with only safe tools
                message["result"]["tools"] = safe_tools
            
            # 4. Send the HTTP Response back
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(message).encode())
            
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid JSON")

def run_http_proxy(port=8000):
    print(f"Starting HTTP Proxy on http://localhost:{port}")
    print("Press Ctrl+C to stop.")
    server = HTTPServer(('localhost', port), SentinelHTTPHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nHTTP Proxy stopped.")

if __name__ == "__main__":
    run_http_proxy()