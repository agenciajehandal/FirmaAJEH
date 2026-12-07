# Instala la Firma 6 en Outlook clasico como "Firma6", con las imagenes en el
# equipo (Firma6_archivos). Outlook las incrusta en cada correo, asi que
# funciona sin que el sitio de Netlify este publicado.
#
#   powershell -ExecutionPolicy Bypass -File instalar-outlook.ps1
#
# Antes: python generar-firma6.py   (si se cambio algo)
# Despues: reiniciar Outlook y elegir "Firma6" en Insertar > Firma.

$ErrorActionPreference = 'Stop'
$aqui = Split-Path -Parent $MyInvocation.MyCommand.Path
$destino = Join-Path $env:APPDATA 'Microsoft\Signatures'
$archivos = Join-Path $destino 'Firma6_archivos'

New-Item -ItemType Directory -Force $archivos | Out-Null
Copy-Item (Join-Path $aqui 'outlook\Firma6-local.htm') (Join-Path $destino 'Firma6.htm') -Force
Copy-Item (Join-Path $aqui 'outlook\Firma6.txt') (Join-Path $destino 'Firma6.txt') -Force
Get-ChildItem $aqui -File | Where-Object { $_.Name -like 'firma6-*' } |
    ForEach-Object { Copy-Item $_.FullName (Join-Path $archivos $_.Name) -Force }

$n = (Get-ChildItem $archivos -File).Count
Write-Output "Firma6 instalada en $destino ($n imagenes en Firma6_archivos)"
