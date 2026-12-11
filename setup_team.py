#!/usr/bin/env python3
"""Einmal-Einrichtung des Clip-Teams: installiert alles und lädt die Modelle vorab.

  python setup_team.py            # Standard
  python setup_team.py --no-3d    # ohne Blender (nur 2D-Thumbnails)
"""
import shutil, subprocess, sys, argparse

def run(cmd):
    print("→", " ".join(cmd)); return subprocess.run(cmd).returncode == 0

ap = argparse.ArgumentParser(); ap.add_argument("--no-3d", action="store_true"); ap.add_argument("--llm", default="qwen3:8b")
a = ap.parse_args()
ok = {}
ok["Python-Pakete"] = run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"])
if not a.no_3d:
    ok["Blender (bpy)"] = run([sys.executable, "-m", "pip", "install", "-q", "bpy"])
ok["FFmpeg"] = shutil.which("ffmpeg") is not None
if not ok["FFmpeg"]:
    print("FFmpeg fehlt. Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg | Linux: apt install ffmpeg")
print("→ lade Modelle vorab (Whisper, YOLO) …")
ok["Modelle"] = run([sys.executable, "-c",
    "from faster_whisper import WhisperModel; WhisperModel('small');"
    "from ultralytics import YOLO; YOLO('models/yolo11n.pt' if __import__('os').path.exists('models/yolo11n.pt') else 'yolo11n.pt');"
    "YOLO('models/yolo11n-pose.pt' if __import__('os').path.exists('models/yolo11n-pose.pt') else 'yolo11n-pose.pt')"])
if shutil.which("ollama"):
    ok[f"Ollama-Modell {a.llm}"] = run(["ollama", "pull", a.llm])
else:
    print("Ollama nicht gefunden (optional): https://ollama.com – danach: ollama pull", a.llm)
print("\nErgebnis:"); [print(f"  {'✅' if v else '❌'} {k}") for k, v in ok.items()]
