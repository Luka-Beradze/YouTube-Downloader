# YouTube Downloader

A Windows app that opens in your default browser. Paste a YouTube link, choose MP4 or MP3, then select **Download**. For a playlist, tick **Download entire playlist** first.

## Install on Windows 10 or 11 (x64)

1. Download [YouTubeDownloader-Setup.exe](https://github.com/Luka-Beradze/YouTube-Downloader/releases/latest/download/YouTubeDownloader-Setup.exe) from [Releases](https://github.com/Luka-Beradze/YouTube-Downloader/releases). The source archives are for developers.
2. Run the installer under your own Windows account. The installer is unsigned. You can compare its SHA-256 hash with the checksum in the release.
3. Open **YouTube Downloader** from the desktop or Start menu. Allow time for the first setup, which needs internet access. You can start when the page says **Ready for a link**.

The installer includes the Python runtime and local server. On launch, the app checks its private tools folder and PATH for yt-dlp, FFmpeg with FFprobe, and either Deno or Node.js. Missing tools are downloaded from the GitHub releases of [yt-dlp](https://github.com/yt-dlp/yt-dlp), [Gyan's FFmpeg builds](https://github.com/GyanD/codexffmpeg) and [Deno](https://github.com/denoland/deno). Each download is checked against GitHub's SHA-256 digest. Third-party tools retain their respective licenses.

## Using the app

- Choose best available MP4 or cap the resolution at 1080p, 720p or 480p. Actual quality depends on the source. MP3 creates a separate audio file.
- Find files in %USERPROFILE%\Downloads\YouTube or click **Open Downloads / YouTube**.
- One job runs at a time. You can close the tab during a download. Reopen the shortcut to see progress. Keep the computer awake and connected.
- The server listens only on 127.0.0.1 at port 18738. It exits after five idle minutes without page activity. No Windows service or manual server startup is needed.
- Use **Update yt-dlp** if YouTube changes break extraction. The app keeps downloaded tools in %LOCALAPPDATA%\YouTubeDownloader\tools and leaves system installations alone. If setup fails, check access to GitHub and click **Retry setup**.
- Uninstall through Windows Settings under Apps. Your saved videos and audio remain in Downloads.

Only download content you have permission to save. Private, restricted or sign-in-only videos may fail.

## Build from source

On Windows x64 with Python 3.12 and Inno Setup 6 installed, run these commands in PowerShell from the repository root.

    python -m pip install pyinstaller
    python test_app.py --clean
    .\build.ps1

The clean test downloads the dependencies into a temporary folder, checks reuse, and processes a locally generated test clip. The installer appears in output\YouTubeDownloader-Setup.exe. Run python app.py to develop without packaging.
