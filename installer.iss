[Setup]
AppId={{8F4B9A21-4D3C-4E91-9A10-DEEPBLUE2026}
AppName=DEEP BLUE
AppVersion=1.0.0
AppVerName=DEEP BLUE — Ambient Ocean Glass System Monitor
AppPublisher=DeepBlueLabs
DefaultDirName={autopf}\DEEP BLUE
DefaultGroupName=DEEP BLUE
AllowNoIcons=yes
OutputDir=C:\DEEP_BLUE\installer_output
OutputBaseFilename=DEEP_BLUE_Windows_Setup
SetupIconFile=C:\DEEP_BLUE\assets\icons\deep_blue.ico
UninstallDisplayIcon={app}\DEEP_BLUE.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "C:\DEEP_BLUE\dist\DEEP_BLUE\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\DEEP BLUE"; Filename: "{app}\DEEP_BLUE.exe"
Name: "{group}\Uninstall DEEP BLUE"; Filename: "{uninstallexe}"
Name: "{autodesktop}\DEEP BLUE"; Filename: "{app}\DEEP_BLUE.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\DEEP_BLUE.exe"; Description: "{cm:LaunchProgram,DEEP BLUE}"; Flags: nowait postinstall skipifsilent runascurrentuser