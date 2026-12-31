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


## Code signing policy

**Version 1.0.0 is unsigned.** We are seeking approval from SignPath Foundation. The following attribution will apply only to releases signed through that program.

> Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org/).

[Luka Beradze](https://github.com/Luka-Beradze) is the maintainer, committer, reviewer and signing approver. External changes require review. Contributors with repository or signing access must use multi-factor authentication. Every release submitted for signing requires manual approval after review of the source, build and test results. Only the project's own installer is submitted. Third-party tools keep their upstream signatures and licenses.

## Privacy policy

The app runs locally and includes no analytics or developer-operated backend. The local server keeps current job details in memory and writes downloaded media to your PC. On startup it contacts GitHub if required tools are missing. Manually updating yt-dlp also contacts GitHub. When you request media, yt-dlp contacts YouTube and its content hosts. Those services receive your IP address and request details, including the requested media identifier for YouTube. See the [GitHub privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement) and [Google privacy policy](https://policies.google.com/privacy). Your browser and third-party tools may retain their own local history or caches.

## License

Project code is available under the [MIT License](LICENSE). Third-party components remain under their respective licenses.
