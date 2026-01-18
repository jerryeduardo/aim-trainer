[Setup]
AppName=Aim Trainer
AppVersion=1.0
DefaultDirName={pf}\Aim Trainer
DefaultGroupName=Aim Trainer
LanguageDetectionMethod=uilanguage

[Languages]
Name: "portuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Files]
Source: "dist\aim-trainer.exe"; DestDir: "{app}"; Flags: ignoreversion

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"; Flags: unchecked

[Icons]
Name: "{group}\Aim Trainer"; Filename: "{app}\aim-trainer.exe"; IconFilename: "{app}\aim-trainer.exe"
Name: "{commondesktop}\Aim Trainer"; Filename: "{app}\aim-trainer.exe"; IconFilename: "{app}\aim-trainer.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\aim-trainer.exe"; Description: "Executar Aim Trainer"; Flags: nowait postinstall skipifsilent