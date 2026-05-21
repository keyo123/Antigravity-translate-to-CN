import re

def search_around_keywords():
    with open("main.js", "r", encoding="utf-8") as f:
        content = f.read()
        
    keywords = [
        "Zoom Level",
        "Theme Mode",
        "Font Size",
        "API Key",
        "Proxy Settings",
        "Reset App",
        "Enable Browser",
        "Telemetry",
        "Run in background",
        "Default Model",
        "Select a model",
        "Proxy Host",
        "Proxy Port",
        "Bypass",
        "Version",
        "Reset all",
        "Clear cache",
        "Check for Updates",
        "Developer Tools",
        "Keep computer awake",
        "Tab speed",
        "Gitignore",
        "Remote Control",
        "Security warning",
        "Sandbox",
        "Model Name",
        "Default model for new conversations",
        "Select a model using the model selector",
        "Custom Model Provider",
        "Custom Model Name"
    ]
    
    found_literals = set()
    
    for kw in keywords:
        print(f"\n==================== KEYWORD: {kw} ====================")
        # Find all occurrences of the keyword
        for match in re.finditer(re.escape(kw), content):
            start_pos = match.start()
            # Extract a window of 2500 chars around the keyword
            window_start = max(0, start_pos - 1200)
            window_end = min(len(content), start_pos + 1200)
            window_text = content[window_start:window_end]
            
            # Find string literals in this window
            literals = re.findall(r'"([^"\n\\]*(?:\\.[^"\n\\]*)*)"|\'([^\'\n\\]*(?:\\.[^\'\n\\]*)*)\'|`([^`\\]*(?:\\.[^`\\]*)*)`', window_text)
            
            for lit in literals:
                val = next((item for item in lit if item), "").strip()
                if val and len(val) >= 2:
                    # Clean up formatting
                    val_clean = val.replace('\\n', ' ').replace('\\t', ' ').strip()
                    if len(val_clean) > 2 and not val_clean.startswith('/') and not val_clean.startswith('<'):
                        # Keep strings that have spaces or are settings/UI keys
                        if ' ' in val_clean or val_clean.istitle() or any(x in val_clean.lower() for x in ["theme", "font", "model", "proxy", "app", "version", "update", "reset", "clear", "cache", "key", "token", "telemetry", "general", "account"]):
                            # Exclude obviously raw CSS or React-internal strings
                            if not any(x in val_clean for x in ["React.", "useContext", "border-", "flex ", "opacity-", "cursor-"]):
                                found_literals.add(val_clean)
                            
    # Print sorted results
    print("\n=== EXTRACTED UI CANDIDATES ===")
    for item in sorted(list(found_literals)):
        print(item)
        
    with open("extracted_ui_strings.txt", "w", encoding="utf-8") as out:
        for item in sorted(list(found_literals)):
            out.write(item + "\n")

if __name__ == "__main__":
    search_around_keywords()
