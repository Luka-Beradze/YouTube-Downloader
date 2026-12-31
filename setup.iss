[Setup]
VersionInfoProductName=YouTube Downloader
VersionInfoProductVersion=1.0.0.0
VersionInfoVersion=1.0.0.0
AppId=LukaBeradze.YouTubeDownloader
AppName=YouTube Downloader
AppVersion=1.0.0
AppPublisher=Luka Beradze
DefaultDirName={localappdata}\Programs\YouTubeDownloader
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=output
OutputBaseFilename=YouTubeDownloader-Setup
SetupIconFile=app.ico
UninstallDisplayIcon={app}\YouTubeDownloader.exe
WizardStyle=modern
DisableProgramGroupPage=yes
Compression=lzma2
SolidCompression=yes
[Files]
Source: "dist\YouTubeDownloader\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Icons]
Name: "{userdesktop}\YouTube Downloader"; Filename: "{app}\YouTubeDownloader.exe"
Name: "{userprograms}\YouTube Downloader"; Filename: "{app}\YouTubeDownloader.exe"
[Run]
Filename: "{app}\YouTubeDownloader.exe"; Description: "Launch YouTube Downloader"; Flags: postinstall nowait skipifsilent
[UninstallDelete]
Type: files; Name: "{localappdata}\YouTubeDownloader\tools\*.exe"
Type: dirifempty; Name: "{localappdata}\YouTubeDownloader\tools"
Type: dirifempty; Name: "{localappdata}\YouTubeDownloader"
