@echo off
setlocal
title Steam Studio - One Click Installer
set "APP=%LOCALAPPDATA%\SteamStudio"
set "ZIP=%TEMP%\steam-studio-main.zip"
set "EXTRACT=%TEMP%\steam-studio-install"
echo.
echo  STEAM STUDIO INSTALLER
echo  ---------------------
echo.
where py >nul 2>nul
if errorlevel 1 (
  echo Python 3 is required. Install Python from https://www.python.org/downloads/ and enable "Add Python to PATH".
  pause
  exit /b 1
)
echo Downloading the latest Steam Studio files...
powershell -NoProfile -ExecutionPolicy Bypass -Command "try { Invoke-WebRequest -UseBasicParsing 'https://github.com/plantsvszomb398-glitch/plugins/archive/refs/heads/main.zip' -OutFile '%ZIP%'; if (!(Test-Path '%ZIP%')) { throw 'Download failed' } } catch { Write-Error $_; exit 1 }"
if errorlevel 1 goto :error
if exist "%EXTRACT%" rmdir /s /q "%EXTRACT%"
mkdir "%EXTRACT%"
echo Extracting files...
powershell -NoProfile -ExecutionPolicy Bypass -Command "Expand-Archive -LiteralPath '%ZIP%' -DestinationPath '%EXTRACT%' -Force; $src=Join-Path '%EXTRACT%' 'plugins-main'; if (!(Test-Path (Join-Path $src 'steam_studio.py'))) { throw 'The downloaded package is missing steam_studio.py' }; New-Item -ItemType Directory -Force -Path '%APP%' | Out-Null; Copy-Item -Path (Join-Path $src '*') -Destination '%APP%' -Recurse -Force"
if errorlevel 1 goto :error
echo Installing Python packages...
py -3 -m pip install --upgrade pip
if errorlevel 1 goto :error
py -3 -m pip install -r "%APP%\requirements.txt"
if errorlevel 1 goto :error
echo Creating desktop shortcut...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop') + '\Steam Studio.lnk'); $s.TargetPath=(Get-Command py).Source; $s.Arguments='-3w "' + '%APP%\steam_studio.py' + '"'; $s.WorkingDirectory='%APP%'; $s.Save()"
echo Launching Steam Studio...
start "" py -3 "%APP%\steam_studio.py"
echo.
echo Steam Studio installed in %APP%
echo A Steam Studio shortcut was added to your desktop.
del "%ZIP%" >nul 2>nul
rmdir /s /q "%EXTRACT%" >nul 2>nul
exit /b 0
:error
echo.
echo Installation did not finish. Review the error above.
pause
exit /b 1
