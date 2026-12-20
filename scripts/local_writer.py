"""Optional on-runner fallback. No page content or API keys enter the shell."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import urllib.request
import time

ROOT=Path(os.environ.get("RUNNER_TEMP","/tmp"))/"tall-writer"
FILES = [
    ("engine.zip","https://github.com/ggml-org/llama.cpp/releases/download/b6500/llama-b6500-bin-ubuntu-x64.zip","716803084e565fe779bc2d01ea576c418be141f8fabac97509bc6d7c3cd786b2"),
    ("model.gguf","https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf","6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e")
]
process = None
disabled = False


def start():
    global process, disabled
    if disabled:
        raise RuntimeError("unavailable")
    disabled=True
    ROOT.mkdir(exist_ok=True)
    for name,url,digest in FILES:
        path=ROOT/name
        if not path.exists():
            subprocess.run(["curl","--retry","1","-fsSL","--max-time","100",url,"-o",path],check=True)
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
                raise ValueError("checksum mismatch for "+name)
    subprocess.run(["unzip","-oq","engine.zip"],cwd=ROOT,check=True)
    server=next(ROOT.rglob("llama-server"))
    process=subprocess.Popen([server,"--host","127.0.0.1","--port","47389","-m",ROOT/"model.gguf","-c","2048","-t","3"],
        env={"LD_LIBRARY_PATH":str(server.parent),"PATH":os.environ["PATH"]},cwd=ROOT,stderr=subprocess.DEVNULL)
    for _ in range(45):
        if process.poll() is not None:
            raise RuntimeError("writer failed")
        try:
            with urllib.request.urlopen("http://127.0.0.1:47389/health",timeout=2) as reply:
                if json.load(reply).get("status")=="ok":
                    return
        except OSError:
            time.sleep(1)
    raise RuntimeError("writer startup timeout")


def generate(payload):
    if process is None:
        start()
    payload=dict(payload,model="local",temperature=0,seed=23)
    req=urllib.request.Request("http://127.0.0.1:47389/v1/chat/completions",json.dumps(payload).encode(),
                               {"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=40) as f:
        return json.load(f)
