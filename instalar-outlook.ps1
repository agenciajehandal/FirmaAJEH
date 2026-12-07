# Instala la Firma 6 en Outlook clasico como "Firma6".
#
#   powershell -ExecutionPolicy Bypass -File instalar-outlook.ps1          (remota)
#   powershell -ExecutionPolicy Bypass -File instalar-outlook.ps1 -Local   (local)
#
# Remota (la normal): las imagenes se cargan de firmacorreoageh.netlify.app; el
# correo pesa poco y se ven en Gmail. Local: imagenes en Firma6_archivos; solo
# sirve si Outlook las incrusta (en este equipo NO lo hacia: salian como
# file:/// y Gmail las mostraba rotas).
#
# Antes: python generar-firma6.py   (si se cambio algo)
# Despues: reiniciar Outlook y elegir "Firma6" en Insertar > Firma.

param([switch]$Local)
$ErrorActionPreference = 'Stop'
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$destino = Join-Path $env:APPDATA 'Microsoft\Signatures'
$archivos = Join-Path $destino 'Firma6_archivos'

Copy-Item (Join-Path $aqui 'outlook\Firma6.txt') (Join-Path $destino 'Firma6.txt') -Force
if ($Local) {
    New-Item -ItemType Directory -Force $archivos | Out-Null
    Copy-Item (Join-Path $aqui 'outlook\Firma6-local.htm') (Join-Path $destino 'Firma6.htm') -Force
    Get-ChildItem $aqui -File | Where-Object { $_.Name -like 'firma6-*' } |
        ForEach-Object { Copy-Item $_.FullName (Join-Path $archivos $_.Name) -Force }
    $n = (Get-ChildItem $archivos -File).Count
    Write-Output "Firma6 (local) instalada en $destino ($n imagenes en Firma6_archivos)"
} else {
    Copy-Item (Join-Path $aqui 'outlook\Firma6.htm') (Join-Path $destino 'Firma6.htm') -Force
    Write-Output "Firma6 (remota, imagenes en Netlify) instalada en $destino"
}
