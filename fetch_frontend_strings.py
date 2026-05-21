import os
import subprocess
import re
import urllib.request
import ssl
import time

LS_PATH = os.path.expandvars(r'%LOCALAPPDATA%\Programs\antigravity\resources\bin\language_server.exe')

def run_and_fetch():
    if not os.path.exists(LS_PATH):
        print(f"[-] Error: {LS_PATH} not found.")
        return
        
    print(f"[*] Spawning language_server from {LS_PATH}...")
    args = [
        LS_PATH,
        '--standalone',
        '--subclient_type', 'hub',
        '--override_ide_name', 'antigravity',
        '--override_user_agent_name', 'antigravity',
        '--override_ide_version', '1.0.0',
        '--https_server_port', '0',
        '--csrf_token', 'test_token',
        '--app_data_dir', 'antigravity'
    ]
    
    # Start the process with stdin closed
    proc = subprocess.Popen(
        args, 
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, 
        stderr=subprocess.STDOUT, 
        text=True, 
        bufsize=1
    )
    
    proc.stdin.close()
    
    port = None
    protocol = "http"
    start_time = time.time()
    while time.time() - start_time < 15:
        line = proc.stdout.readline()
        if not line:
            break
        cleaned = line.strip()
        print(f"[LS] {cleaned}")
        
        m = re.search(r'listening on \w+ port at (\d+) for HTTP$', cleaned, re.IGNORECASE)
        if m:
            port = int(m.group(1))
            protocol = "http"
            print(f"[+] Found HTTP port: {port}")
            break
            
        m2 = re.search(r'listening on \w+ port at (\d+) for HTTPS$', cleaned, re.IGNORECASE)
        if m2:
            port = int(m2.group(1))
            protocol = "https"
            print(f"[+] Found HTTPS port: {port}")
            break
            
    if not port:
        print("[-] Error: Could not determine HTTP/HTTPS port.")
        proc.kill()
        return

    # Wait a bit for server to fully initialize
    print("[*] Waiting for server to initialize UI...")
    for _ in range(12):
        line = proc.stdout.readline()
        if line:
            print(f"[LS] {line.strip()}")
        time.sleep(0.5)

    # Try fetching via found protocol
    url = f"{protocol}://127.0.0.1:{port}/"
    print(f"[*] Fetching {url}...")
    
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    
    try:
        req = urllib.request.Request(url)
        req.add_header('X-Csrf-Token', 'test_token')
        with urllib.request.urlopen(req, context=ctx, timeout=5) as response:
            html = response.read().decode('utf-8')
            print(f"[+] Fetched HTML successfully ({len(html)} bytes).")
            
            with open("fetched_index.html", "w", encoding="utf-8") as f:
                f.write(html)
                
            scripts = re.findall(r'src=["\']([^"\']+\.js)["\']', html)
            print(f"[+] Found script files: {scripts}")
            
            for script in scripts:
                script_url = script
                if not script.startswith('http'):
                    script_url = f"{protocol}://127.0.0.1:{port}{script}"
                
                print(f"[*] Fetching JS file: {script_url}")
                try:
                    js_req = urllib.request.Request(script_url)
                    js_req.add_header('X-Csrf-Token', 'test_token')
                    with urllib.request.urlopen(js_req, context=ctx, timeout=5) as js_resp:
                        js_code = js_resp.read().decode('utf-8')
                        filename = os.path.basename(script)
                        if not filename.endswith('.js'):
                            filename = "bundle.js"
                        with open(filename, "w", encoding="utf-8") as js_file:
                            js_file.write(js_code)
                        print(f"    [+] Saved {filename} ({len(js_code)} bytes)")
                except Exception as e:
                    print(f"    [-] Error fetching JS {script_url}: {e}")
                    
    except Exception as e:
        print(f"[-] Error fetching: {e}")
    finally:
        print("[*] Terminating language_server...")
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
        print("[+] Terminated.")

if __name__ == "__main__":
    run_and_fetch()
