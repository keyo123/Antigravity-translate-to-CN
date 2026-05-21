@echo off
cd /d "c:\Users\24212\.gemini\antigravity\scratch\translate_antigravity"
echo Waiting for agent response to complete...
timeout /t 3 /nobreak > nul

echo Killing Antigravity processes...
taskkill /F /IM Antigravity.exe > nul 2>&1
taskkill /F /IM language_server.exe > nul 2>&1

echo Waiting for files to unlock...
timeout /t 2 /nobreak > nul

echo Running translation...
python translate.py > translation_log.txt 2>&1

echo Restarting Antigravity...
start "" "%LOCALAPPDATA%\Programs\antigravity\Antigravity.exe"
