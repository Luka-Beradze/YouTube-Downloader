$ErrorActionPreference = 'Stop'
python -m PyInstaller --clean --noconfirm --windowed --onedir --icon app.ico --add-data "index.html;." --name YouTubeDownloader app.py
if ($LASTEXITCODE) { throw "PyInstaller failed" }
$compiler = Join-Path ([Environment]::GetFolderPath("ProgramFilesX86")) "Inno Setup 6\ISCC.exe"
if (!(Test-Path $compiler)) { $compiler = (Get-Command iscc.exe).Source }
& $compiler setup.iss
if ($LASTEXITCODE) { throw "Installer compilation failed" }
