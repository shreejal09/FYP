# gui.py
# The Cyber-Ops Dashboard for MCP Sentinel.

import tkinter as tk
import json
import os

# Hacker Aesthetic Colors
BG = "#0a0a0a"      # Pitch black
GREEN = "#00ff41"   # Matrix green
RED = "#ff003c"     # Alert red
GRAY = "#888888"    # For the live stats
CYAN = "#00ffff"    # For the FYP Metrics

def update_feed():
    box.config(state="normal")
    box.delete(1.0, tk.END)
    
    # 1. ASCII Header
    box.insert(tk.END, ">> MCP_SENTINEL :: LIVE_AUDIT_STREAM <<\n", "header")
    box.insert(tk.END, "=" * 85 + "\n\n")
    
    # 2. Display FYP Metrics
    if os.path.exists("logs/metrics.json"):
        try:
            with open("logs/metrics.json", "r") as f:
                metrics = json.load(f)
                base = metrics["baseline"]
                sent = metrics["sentinel"]
                
                box.insert(tk.END, "--- FYP EVALUATION METRICS ---\n", "metric_header")
                box.insert(tk.END, f"Static Baseline F1: {base['f1']:.2f}  |  Sentinel F1: {sent['f1']:.2f}\n", "metric")
                box.insert(tk.END, f"Sentinel Precision: {sent['precision']:.2f}  |  Sentinel Recall: {sent['recall']:.2f}\n", "metric")
                box.insert(tk.END, f"Sentinel FPR: {sent['fpr']:.2f}  |  Sentinel FDR: {sent['fdr']:.2f}\n", "metric")
                box.insert(tk.END, "-" * 85 + "\n\n")
        except:
            box.insert(tk.END, "--- FYP EVALUATION METRICS ---\n", "metric_header")
            box.insert(tk.END, "Waiting for evaluate.py to generate metrics...\n", "metric")
            box.insert(tk.END, "-" * 85 + "\n\n")

    # 3. Read logs to calculate Live Stats
    scanned = blocked = allowed = 0
    logs_to_display = []

    if os.path.exists("logs/audit.log"):
        with open("logs/audit.log", "r") as f:
            for line in f:
                try:
                    data = json.loads(line)
                    scanned += 1
                    if data.get("decision", "").upper() == "BLOCK":
                        blocked += 1
                        logs_to_display.append((data, "block"))
                    else:
                        allowed += 1
                        logs_to_display.append((data, "allow"))
                except:
                    pass

    # 4. Display Live Stats
    stats = f"LIVE STATS :: SCANNED: {scanned} | ALLOWED: {allowed} | BLOCKED: {blocked}\n"
    box.insert(tk.END, stats, "stats")
    box.insert(tk.END, "-" * 85 + "\n\n")

    # 5. Display the live audit logs
    for data, tag in logs_to_display:
        time_str = data.get("time", "")[11:19]
        tool = data.get("tool", "")
        decision = data.get("decision", "").upper()
        reason = data.get("reason", "")
        
        log_line = f"[{time_str}] TOOL: {tool:<15} | STATUS: {decision:<5} | REASON: {reason}\n"
        box.insert(tk.END, log_line, tag)

    box.see(tk.END)
    box.config(state="disabled")
    
    # 6. Auto-refresh every 1 second
    root.after(1000, update_feed)

# --- Setup Window ---
root = tk.Tk()
root.title("MCP_SENTINEL // ROOT_ACCESS")
root.geometry("950x600")
root.configure(bg=BG)

# --- Setup Text Box ---
box = tk.Text(root, bg=BG, fg=GREEN, font=("Courier New", 12), bd=0, highlightthickness=0, padx=15, pady=15)
box.pack(fill=tk.BOTH, expand=True)

# --- Styling ---
box.tag_config("header", foreground=GREEN, font=("Courier New", 14, "bold"))
box.tag_config("allow", foreground=GREEN)
box.tag_config("block", foreground=RED, font=("Courier New", 12, "bold"))
box.tag_config("stats", foreground=GRAY, font=("Courier New", 12, "bold"))
box.tag_config("metric_header", foreground=CYAN, font=("Courier New", 12, "bold"))
box.tag_config("metric", foreground=CYAN)

# Start the loop
update_feed()
# Start the loop
update_feed()

try:
    root.mainloop()
except KeyboardInterrupt:
    print("\nMCP Sentinel GUI closed safely.")