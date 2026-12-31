"""Resolve Windows tools without changing the user's PATH."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

BIN = Path(os.environ["LOCALAPPDATA"]) / "YouTubeDownloader" / "tools"
PACKAGES = {
    "yt-dlp": ("yt-dlp/yt-dlp", r"yt-dlp\.exe", ["yt-dlp"]),
    "ffmpeg": ("GyanD/codexffmpeg", r"ffmpeg-[\d.]+-essentials_build\.zip", ["ffmpeg", "ffprobe"]),
    "deno": ("denoland/deno", r"deno-x86_64-pc-windows-msvc\.zip", ["deno"]),
}


def probe(path, name):
    if not path.is_file():
        return False
    try:
        flag = "-version" if name.startswith("ff") else "--version"
        result = subprocess.run([str(path), flag], capture_output=True, timeout=20,
                                creationflags=subprocess.CREATE_NO_WINDOW)
        if result.returncode:
            return False
        version = result.stdout.decode(errors="replace").strip()
        if name == "yt-dlp":
            return version[:10] >= "2025.11.12" and version[:1].isdigit()
        if name in ("node", "deno"):
            match = re.search(r"(\d+)\.(\d+)", version)
            return bool(match and tuple(map(int, match.groups())) >=
                        ((22, 0) if name == "node" else (2, 3)))
        return version.startswith(name + " version")
    except (OSError, subprocess.TimeoutExpired):
        return False


def find(name):
    exe = name + ".exe"
    options = [BIN / exe]
    found = shutil.which(exe)
    if found:
        options.append(Path(found))
    for path in options:
        if probe(path, name):
            return path
    return None


def fetch(package, report):
    repo, pattern, names = PACKAGES[package]
    report("Checking release for " + package)
    url = "https://api.github.com/repos/" + repo + "/releases/latest"
    with urllib.request.urlopen(url, timeout=30) as response:
        assets = json.load(response)["assets"]
    asset = next((a for a in assets if re.fullmatch(pattern, a["name"])), None)
    if not asset or not (asset.get("digest") or "").startswith("sha256:"):
        raise RuntimeError("No verified Windows download available for " + package)
    BIN.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=BIN) as tmp:
        archive = Path(tmp) / "package"
        digest = hashlib.sha256()
        report("Downloading " + package)
        with urllib.request.urlopen(asset["browser_download_url"], timeout=90) as r, archive.open("wb") as f:
            while chunk := r.read(1024 * 1024):
                digest.update(chunk)
                f.write(chunk)
                report(f"Downloading {package} · {f.tell() * 100 // asset['size']}%")
        if "sha256:" + digest.hexdigest() != asset["digest"]:
            raise RuntimeError("Checksum mismatch for " + package)
        report("Installing " + package)
        if package == "yt-dlp":
            archive.rename(Path(tmp) / "yt-dlp.exe")
        else:
            with zipfile.ZipFile(archive) as z:
                for name in names:
                    member = next(x for x in z.namelist() if x.split("/")[-1] == name + ".exe")
                    with z.open(member) as src, (Path(tmp) / (name + ".exe")).open("wb") as dst:
                        shutil.copyfileobj(src, dst)
        for name in names:
            if not probe(Path(tmp) / (name + ".exe"), name):
                raise RuntimeError(name + " failed its version check")
        for name in names:
            exe = name + ".exe"
            os.replace(Path(tmp) / exe, BIN / exe)
    return BIN / (package + ".exe")


def resolve(report, update=False):
    report("Checking installed tools…")
    yt = (not update and find("yt-dlp")) or fetch("yt-dlp", report)
    ff = find("ffmpeg")
    if not ff or not probe(ff.with_name("ffprobe.exe"), "ffprobe"):
        ff = fetch("ffmpeg", report)
    js = find("deno") or find("node") or fetch("deno", report)
    return str(yt), str(ff.parent), js.stem.lower() + ":" + str(js)
