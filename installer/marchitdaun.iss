; Script Inno Setup per il Convertitore in Markdown.
; Compila con:  ISCC.exe installer\marchitdaun.iss
; Produce:      installer\Output\ConvertitoreMarkdown-Setup-<versione>.exe
;
; Prerequisito: aver gia' costruito l'app con build_exe.bat
; (deve esistere la cartella dist\ConvertitoreMarkdown).

#define MyAppName "Convertitore in Markdown"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Peorthyr"
#define MyAppURL "https://github.com/peorthyr/marchitdaun"
#define MyAppExeName "ConvertitoreMarkdown.exe"

[Setup]
AppId={{8F3A1C2E-5B47-4D9A-9E21-7C6F0A3B12D4}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={autopf}\Convertitore Markdown
DefaultGroupName=Convertitore Markdown
DisableProgramGroupPage=yes
; Installazione per-utente: non richiede diritti di amministratore.
PrivilegesRequired=lowest
LicenseFile=..\LICENSE
OutputDir=Output
OutputBaseFilename=ConvertitoreMarkdown-Setup-{#MyAppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\ConvertitoreMarkdown\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Disinstalla {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent
