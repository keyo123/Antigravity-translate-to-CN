import os
import re

LS_PATH = os.path.expandvars(r'%LOCALAPPDATA%\Programs\antigravity\resources\bin\language_server.exe')

keywords = [
    b"Zoom Level",
    b"Default Model",
    b"Proxy Settings",
    b"Reset App"
]

def clean_string(s):
    # Keep only printable ascii or common punctuation
    return "".join(c for c in s if 32 <= ord(c) < 127)

def extract_around(data, index, window=4000):
    start = max(0, index - window)
    end = min(len(data), index + window)
    chunk = data[start:end]
    
    # Find all sequences of printable ASCII chars of length >= 4
    ascii_strings = re.findall(rb'[ -~]{4,}', chunk)
    print(f"\n=== Found near index {index} ===")
    seen = set()
    for s in ascii_strings:
        decoded = s.decode('ascii', errors='ignore').strip()
        if decoded and len(decoded) > 3 and decoded not in seen:
            # Let's filter out obviously non-text strings if they are too random, but keep UI-like text
            if any(k.decode('ascii') in decoded for k in keywords) or len(decoded.split()) > 1 or decoded.replace('_', '').isalnum():
                print(decoded)
                seen.add(decoded)

if __name__ == "__main__":
    if not os.path.exists(LS_PATH):
        print(f"Error: {LS_PATH} does not exist.")
        exit(1)
        
    print(f"Reading {LS_PATH}...")
    with open(LS_PATH, 'rb') as f:
        data = f.read()
        
    for kw in keywords:
        print(f"\nSearching for keyword: {kw.decode('ascii')}")
        idx = 0
        while True:
            idx = data.find(kw, idx)
            if idx == -1:
                break
            print(f"Match found at offset {idx}")
            extract_around(data, idx)
            idx += len(kw)
