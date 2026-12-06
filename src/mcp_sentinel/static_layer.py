# static_layer.py
# Checks tool descriptions for hidden, invisible characters.

from .models import Finding, Verdict

# A list of invisible "bad" Unicode characters attackers use
BAD_CHARS = [
    "\u200b",  # Zero-width space
    "\u200c",  # Zero-width non-joiner
    "\u200d",  # Zero-width joiner
    "\u202a",  # Left-to-right embedding
    "\u202e",  # Right-to-left override
]

def check_hidden_unicode(text):
    # Loop through every single character in the text
    for char in text:
        # If the character is in our bad list, flag it
        if char in BAD_CHARS:
            return True
        # Check for the invisible TAG block (often used to hide text from humans)
        if 0xE0000 <= ord(char) <= 0xE007F:
            return True
    return False

def analyze_tool(name, description, schema):
    # Start by assuming the tool is safe
    verdict = Verdict(name, "allow", "static", "Clean")
    
    # If we find hidden characters, change the verdict to block
    if check_hidden_unicode(description):
        finding = Finding("hidden_unicode", "high", "Hidden characters found in description")
        verdict.add_finding(finding)
        verdict.decision = "block"
        verdict.reason = "Hidden Unicode detected"
        
    # NOTE: We don't save to the log here anymore. 
    # The proxy will save it after it also checks the diff layer.
    return verdict