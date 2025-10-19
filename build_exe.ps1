Param(
    [switch]$Clean
)

# Stop on error
$ErrorActionPreference = 'Stop'

Write-Host "=== CipherMorph build script ===" -ForegroundColor Cyan

# Check python
python --version | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Error "Python no está disponible en el PATH. Instale Python 3.10+"
}

if ($Clean) {
    Write-Host "Limpiando directorios previos..."
    Remove-Item -Recurse -Force dist, build, *.spec -ErrorAction SilentlyContinue
}

Write-Host "Instalando dependencias de build (PyInstaller, Pillow)..."
python -m pip install --upgrade pip > $null
python -m pip install pyinstaller pillow > $null

Write-Host "Generando icono..."
python tools/make_icon.py

Write-Host "Empaquetando .exe..." -ForegroundColor Yellow
$addData = "assets\\ciphermorph.ico;assets"
python -m PyInstaller run_ciphermorph.py `
  --name CipherMorph `
  --noconsole `
  --onefile `
  --icon assets/ciphermorph.ico `
  --add-data $addData

Write-Host "Listo. Archivo generado en: dist\\CipherMorph.exe" -ForegroundColor Green
