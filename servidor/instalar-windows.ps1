# Snotes Server en Windows: se abre solo al iniciar sesión, sin ventanas, y guarda las notas en tu carpeta.
#
# En la carpeta que contiene este archivo y snotes_server.py, abre PowerShell y escribe:
#   powershell -ExecutionPolicy Bypass -File .\instalar-windows.ps1
#
# Necesita Python 3 (python.org o Microsoft Store). Queda instalado solo para tu cuenta, en
# %LOCALAPPDATA%\Snotes Server, y las notas en la carpeta que elijas (de serie, snotes-data en tu carpeta personal). La
# contraseña se guarda en un archivo que solo puede leer tu cuenta. Pide permiso de administrador una sola vez, para
# abrir el servidor a la red de casa en el cortafuegos de Windows.
#
#   -Datos <carpeta>   dónde guardar las notas
#   -Puerto <número>   de serie, 8787
#   -Quitar            deja de abrirse y borra lo instalado (las notas no se tocan)
#
# Para actualizarlo, vuelve a ejecutarlo con el snotes_server.py nuevo al lado y pulsa Intro cuando pregunte por la
# contraseña.
#
# Secret Studios · Desarrollado por MrSecret · © 2026 Secret Studios
param(
  [string]$Datos = (Join-Path $env:USERPROFILE 'snotes-data'),
  [ValidateRange(1024, 65535)][int]$Puerto = 8787,
  [switch]$Quitar
)
$ErrorActionPreference = 'Stop'
$tarea = 'Snotes Server'
$destino = Join-Path $env:LOCALAPPDATA 'Snotes Server'
$propios = @('snotes_server.py', 'arrancar.pyw', 'clave.txt', 'servidor.log', 'servidor.log.1')
$reglas = @(
  @{ Nombre = 'Snotes Server'; Protocolo = 'TCP'; Puerto = $Puerto },
  @{ Nombre = 'Snotes Server (búsqueda)'; Protocolo = 'UDP'; Puerto = 47820 }
)

# Abierto con clic derecho › «Ejecutar con PowerShell», la ventana se cerraría sin dejar leer el final.
function Exit-Script([int]$codigo) {
  try {
    $padre = (Get-CimInstance Win32_Process -Filter "ProcessId=$PID").ParentProcessId
    if ((Get-Process -Id $padre -ErrorAction Stop).ProcessName -eq 'explorer') { Read-Host 'Pulsa Intro para cerrar' | Out-Null }
  } catch {}
  exit $codigo
}

# Una orden de PowerShell con permiso de administrador (Windows pregunta). Devuelve si se hizo.
function Invoke-ComoAdministrador([string]$orden) {
  try {
    $p = Start-Process powershell.exe -Verb RunAs -Wait -PassThru -WindowStyle Hidden `
      -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', $orden)
    return $p.ExitCode -eq 0
  } catch { return $false }
}
# PowerShell también cierra una cadena con las comillas tipográficas simples (‘ ’ ‚ ‛): se doblan todas.
function ConvertTo-Literal([string]$s) { "'" + ($s -replace "['\u2018\u2019\u201A\u201B]", '$0$0') + "'" }

function Stop-Servidor {
  if (Get-ScheduledTask -TaskName $tarea -ErrorAction SilentlyContinue) {
    Stop-ScheduledTask -TaskName $tarea -ErrorAction SilentlyContinue
    Unregister-ScheduledTask -TaskName $tarea -Confirm:$false
  }
}

if ($Quitar) {
  Stop-Servidor
  # Solo lo que pone este archivo; las notas (estén donde estén) no se tocan.
  foreach ($f in $propios) {
    $r = Join-Path $destino $f
    if (Test-Path -LiteralPath $r) { Remove-Item -LiteralPath $r -Force }
  }
  if ((Test-Path -LiteralPath $destino) -and -not (Get-ChildItem -LiteralPath $destino -Force)) {
    Remove-Item -LiteralPath $destino -Force
  }
  $hay = @($reglas | Where-Object { Get-NetFirewallRule -DisplayName $_.Nombre -ErrorAction SilentlyContinue })
  if ($hay.Count -gt 0) {
    Write-Host 'Windows te pedirá permiso para quitar las reglas del cortafuegos de Snotes Server. Pulsa «Sí».'
    $orden = ($hay | ForEach-Object { 'Remove-NetFirewallRule -DisplayName ' + (ConvertTo-Literal $_.Nombre) }) -join '; '
    if (-not (Invoke-ComoAdministrador $orden)) {
      Write-Host 'Las reglas siguen: se quitan en «Firewall de Windows Defender con seguridad avanzada» › «Reglas de entrada».'
    }
  }
  Write-Host 'Snotes Server ya no se abre al iniciar sesión. Tus notas siguen en su carpeta.'
  Exit-Script 0
}

$origen = Join-Path $PSScriptRoot 'snotes_server.py'
if (-not (Test-Path -LiteralPath $origen)) {
  Write-Host 'No encuentro snotes_server.py. Pon este archivo en la misma carpeta que snotes_server.py.'
  Exit-Script 1
}

# La carpeta de las notas, completa (una ruta relativa sería relativa a la carpeta del servidor, no a esta) y sin
# barra al final (en la orden de la tarea, «\"» rompería las comillas).
$Datos = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Datos).TrimEnd('\')
if ($Datos -match '^[A-Za-z]:$') { $Datos += '\.' }
if ($Datos.StartsWith($destino, [StringComparison]::OrdinalIgnoreCase)) {
  Write-Host "Las notas no pueden ir dentro de $destino. Elige otra carpeta con -Datos."
  Exit-Script 1
}

# Python 3: el lanzador «py» o, si no está, python.exe. Se usa pythonw.exe, que no abre ninguna ventana.
$python = $null
foreach ($orden in @(@('py', '-3'), @('python'))) {
  $exe = Get-Command $orden[0] -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
  if (-not $exe) { continue }
  $argumentos = @($orden | Select-Object -Skip 1) + @('-c', 'import sys; print(sys.version_info[0], sys.executable)')
  $salida = & $exe.Source @argumentos 2>$null
  if ($LASTEXITCODE -eq 0 -and $salida -match '^3 (.+)$') { $python = $Matches[1].Trim(); break }
}
if (-not $python) {
  Write-Host 'Falta Python 3. Instálalo desde https://www.python.org/downloads/ o desde la Microsoft Store.'
  Write-Host 'Después cierra esta ventana, abre PowerShell de nuevo y vuelve a pegar la orden de la guía.'
  Exit-Script 1
}
$pythonw = Join-Path (Split-Path -Parent $python) 'pythonw.exe'
if (-not (Test-Path -LiteralPath $pythonw)) { Write-Host "No encuentro $pythonw junto a Python. Instala Python desde https://www.python.org/downloads/ y vuelve a pegar la orden de la guía."; Exit-Script 1 }

# Contraseña del servidor: nueva (no la de Windows), al menos 12 caracteres, escrita dos veces y sin que se vea.
function Read-Clave([string]$texto) {
  $s = Read-Host $texto -AsSecureString
  $b = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($s)
  try { [Runtime.InteropServices.Marshal]::PtrToStringBSTR($b).Trim() } finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($b) }
}
$archivoClave = Join-Path $destino 'clave.txt'
$hayClave = (Test-Path -LiteralPath $archivoClave) -and ((Get-Item -LiteralPath $archivoClave).Length -ge 12)
$clave = $null
Write-Host ''
if ($hayClave) {
  $nueva = Read-Clave 'Ya hay una contraseña guardada. Pulsa Intro para conservarla o escribe una nueva'
  if ($nueva) { $clave = $nueva }
} else {
  Write-Host 'Elige una contraseña nueva para el servidor (no la de Windows). Apúntala: la escribirás en Snotes.'
  $clave = Read-Clave 'Contraseña del servidor (12 caracteres o más; una frase va bien)'
}
while ($null -ne $clave) {
  if ($clave.Length -lt 12) { Write-Host 'Es demasiado corta: usa al menos 12 caracteres.' }
  elseif ((Read-Clave 'Escríbela otra vez') -ne $clave) { Write-Host 'No coinciden. Vuelve a probar.' }
  else { break }
  $clave = Read-Clave 'Contraseña del servidor (12 caracteres o más; una frase va bien)'
}

Stop-Servidor
New-Item -ItemType Directory -Force -Path $destino | Out-Null
New-Item -ItemType Directory -Force -Path $Datos | Out-Null
Copy-Item -LiteralPath $origen -Destination (Join-Path $destino 'snotes_server.py') -Force

# La clave, en un archivo que solo puede leer y cambiar tu cuenta (sin heredar permisos de la carpeta).
if ($null -ne $clave) {
  if (Test-Path -LiteralPath $archivoClave) { Remove-Item -LiteralPath $archivoClave -Force }
  New-Item -ItemType File -Path $archivoClave | Out-Null
  & icacls.exe $archivoClave /inheritance:r /grant:r "*$([Security.Principal.WindowsIdentity]::GetCurrent().User.Value):(R,W,D)" | Out-Null
  if ($LASTEXITCODE -ne 0) { Remove-Item -LiteralPath $archivoClave -Force; Write-Host 'No he podido proteger el archivo de la contraseña.'; Exit-Script 1 }
  [IO.File]::WriteAllText($archivoClave, $clave, (New-Object Text.UTF8Encoding $false))
  $clave = $null
  if ($hayClave) { Write-Host 'Contraseña cambiada: cámbiala también en Snotes, en cada dispositivo.' }
}

# Arranque sin consola: lee la clave del archivo (así no aparece en la lista de procesos) y anota lo que pasa en
# servidor.log, junto a él.
$arranque = @'
import os, runpy, sys
from pathlib import Path

here = Path(__file__).resolve().parent
log = here / "servidor.log"
if log.exists() and log.stat().st_size > 1_000_000:
    log.replace(here / "servidor.log.1")
sys.stdout = sys.stderr = open(log, "a", encoding="utf-8", buffering=1)
os.environ["SNOTES_PASSWORD"] = (here / "clave.txt").read_text(encoding="utf-8").strip()
sys.argv = [str(here / "snotes_server.py")] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
'@
[IO.File]::WriteAllText((Join-Path $destino 'arrancar.pyw'), $arranque, (New-Object Text.UTF8Encoding $false))

# Cortafuegos, antes de arrancar: los dos puertos, solo en redes privadas, solo desde la red local y solo para Python
# (salvo el de la Microsoft Store, que Windows ejecuta desde otra ruta). Si las reglas ya están y son para este
# Python, no se pregunta nada.
$programa = if ($pythonw -like '*\WindowsApps\*') { $null } else { $pythonw }
$cambiar = @($reglas | Where-Object {
    $r = Get-NetFirewallRule -DisplayName $_.Nombre -ErrorAction SilentlyContinue
    if (-not $r) { return $true }
    # Con otro -Puerto, la regla antigua dejaría el nuevo cerrado.
    $puerto = [string]$_.Puerto
    if (@(($r | Get-NetFirewallPortFilter).LocalPort | Where-Object { $_ -ne $puerto }).Count -gt 0) { return $true }
    # Una regla con ese nombre hecha a mano para otras redes o desde cualquier dirección se rehace como debe.
    if (@($r | Where-Object { [string]$_.Profile -ne 'Private' }).Count -gt 0) { return $true }
    if (@(($r | Get-NetFirewallAddressFilter).RemoteAddress | Where-Object { $_ -ne 'LocalSubnet' }).Count -gt 0) {
      return $true
    }
    $actual = ($r | Get-NetFirewallApplicationFilter).Program
    return ($programa -and $actual -ne $programa)
  })
$cortafuegos = $true
if ($cambiar.Count -gt 0) {
  Write-Host ''
  Write-Host 'Ahora Windows preguntará si «Windows PowerShell» puede hacer cambios en el dispositivo. Pulsa «Sí»: así tus'
  Write-Host 'otros dispositivos llegan al servidor, solo en la red de casa.'
  $orden = ($cambiar | ForEach-Object {
      $n = ConvertTo-Literal $_.Nombre
      $p = if ($programa) { ' -Program ' + (ConvertTo-Literal $programa) } else { '' }
      "Remove-NetFirewallRule -DisplayName $n -ErrorAction SilentlyContinue; New-NetFirewallRule -DisplayName $n -Direction Inbound -Protocol $($_.Protocolo) -LocalPort $($_.Puerto) -RemoteAddress LocalSubnet -Action Allow -Profile Private$p | Out-Null"
    }) -join '; '
  $cortafuegos = Invoke-ComoAdministrador $orden
}

$log = Join-Path $destino 'servidor.log'
$desde = if (Test-Path -LiteralPath $log) { (Get-Item -LiteralPath $log).Length } else { 0 }
$accion = New-ScheduledTaskAction -Execute $pythonw -WorkingDirectory $destino `
  -Argument ('"{0}" --data "{1}" --port {2}' -f (Join-Path $destino 'arrancar.pyw'), $Datos, $Puerto)
$inicio = New-ScheduledTaskTrigger -AtLogOn -User "$env:USERDOMAIN\$env:USERNAME"
$ajustes = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
  -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
$quien = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $tarea -Description 'Snotes Server: sincroniza Snotes en tu red local.' `
  -Action $accion -Trigger $inicio -Settings $ajustes -Principal $quien | Out-Null
Start-ScheduledTask -TaskName $tarea
Write-Host ''
Write-Host 'Arrancando el servidor (tarda unos segundos)…'

# Se espera a que el servidor diga que está listo (o por qué no) en lo nuevo de servidor.log.
$direccion = $null; $error1 = $null
for ($i = 0; $i -lt 30 -and -not $direccion -and -not $error1; $i++) {
  Start-Sleep -Milliseconds 500
  if (-not (Test-Path -LiteralPath $log)) { continue }
  $fs = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite')
  try {
    $fs.Position = [Math]::Min($desde, $fs.Length)
    $nuevo = (New-Object IO.StreamReader($fs, [Text.Encoding]::UTF8)).ReadToEnd()
  } finally { $fs.Dispose() }
  if ($nuevo -match 'listo: (http\S+)') { $direccion = $Matches[1] }
  elseif ($nuevo -match '(?m)^(Error: .+|.*Traceback.*)$') { $error1 = $Matches[1] }
}

Write-Host ''
if ($direccion -and -not $cortafuegos) {
  # Sin permiso del cortafuegos, lo primero que se lee no es «Listo».
  Write-Host 'Casi listo: no se ha dado permiso, así que tus otros dispositivos no llegarán al servidor. Vuelve a pegar'
  Write-Host 'la misma orden de la guía y pulsa «Sí» cuando Windows pregunte.'
  Write-Host "Snotes Server está en marcha en $direccion y se abrirá solo cada vez que inicies sesión."
  Write-Host "Las notas se guardan en $Datos."
} elseif ($direccion) {
  Write-Host "Listo: Snotes Server está en marcha en $direccion y se abrirá solo cada vez que inicies sesión."
  Write-Host "Las notas se guardan en $Datos."
} else {
  Write-Host 'Snotes Server no ha arrancado.'
  if ($error1) { Write-Host $error1 }
  Write-Host "Para ver qué ha pasado, pega: Get-Content ""$log"" -Tail 5"
  Write-Host 'y busca el mensaje en «Problemas frecuentes» de la guía.'
  Exit-Script 1
}
# Solo las redes por las que de verdad hay tráfico (no un adaptador virtual o desconectado).
$sinTrafico = @('NoTraffic', 'Disconnected')
$publicas = @(Get-NetConnectionProfile -ErrorAction SilentlyContinue | Where-Object {
    $_.NetworkCategory -eq 'Public' -and
    ($_.IPv4Connectivity -notin $sinTrafico -or $_.IPv6Connectivity -notin $sinTrafico)
  })
foreach ($r in $publicas) {
  Write-Host "La red «$($r.Name)» está como «pública» y Windows esconde el servidor en ella. Si es la de casa,"
  Write-Host 'cámbiala en Configuración › Red e Internet › tu wifi o Ethernet › «Red privada».'
}
Write-Host 'En Snotes: Ajustes › Sincronización › Conexiones › Servidor › «Configurar» › «Buscar».'
Write-Host 'Usuario: snotes. Contraseña: la del servidor.'
Exit-Script 0
