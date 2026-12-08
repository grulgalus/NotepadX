$ErrorActionPreference = 'Stop'

$editorDir = $PSScriptRoot
$rustManifest = Join-Path $editorDir 'rust\Cargo.toml'
$cargoCommand = Get-Command cargo -ErrorAction SilentlyContinue
if (-not $cargoCommand) {
    throw 'Cargo was not found. Install the Rust toolchain before building the editor.'
}

& $cargoCommand.Source build --release --manifest-path $rustManifest
if ($LASTEXITCODE -ne 0) {
    throw 'Rust scanner build failed.'
}

$python = Join-Path $editorDir '.venv\Scripts\python.exe'

if (-not (Test-Path $python)) {
    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCommand) {
        throw 'Python was not found. Install Python and run this script again.'
    }
    $python = $pythonCommand.Source
}

& $python -c 'import lupa' *> $null
if ($LASTEXITCODE -ne 0) {
    throw "Lupa is not installed for $python. Install it with: `"$python`" -m pip install -r `"$editorDir\requirements.txt`""
}

& $python -m PyInstaller --version *> $null
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller is not installed for $python. Install it with: `"$python`" -m pip install pyinstaller"
}

Push-Location $editorDir
try {
    & $python -m PyInstaller `
        --noconfirm `
        --clean `
        --onefile `
        --windowed `
        --name NotepadX `
        --specpath .\build `
        --icon .\text_editor.ico `
        --collect-all lupa `
        --add-data '.\text_editor.ico;.' `
        --add-binary '.\rust\target\release\paged_scanner.dll;rust' `
        .\text_editor.py

    if ($LASTEXITCODE -ne 0) {
        throw 'PyInstaller failed to build NotepadX.exe.'
    }
}
finally {
    Pop-Location
}

Write-Host "Built: $(Join-Path $editorDir 'dist\NotepadX.exe')"
