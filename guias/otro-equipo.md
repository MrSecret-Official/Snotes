# Servidor Snotes en otro equipo de casa

No necesitas una Raspberry Pi: el servidor Snotes funciona en cualquier ordenador con Python 3.9 o superior. Esta guía
explica cómo montarlo en un ordenador con Linux, con Windows o con macOS, o dentro de Docker, y cómo dejarlo arrancando
solo.

**¿Qué equipo es?** [Windows (la vía rápida, 10 minutos)](#windows-la-vía-rápida) · [Mac](#macos) ·
[Linux](#linux-debian-ubuntu-linux-mint-y-parecidos) · [NAS o Docker](#docker)

Si no sabes qué es sincronizar o el cifrado de extremo a extremo, mira primero [el índice de las guías](README.md).

## Antes de elegir equipo

El servidor solo funciona mientras el ordenador está encendido y despierto. Si el ordenador se suspende o se apaga,
tus dispositivos no podrán sincronizar hasta que vuelva (tus notas siguen en ellos, no se pierde nada).

- Un ordenador que ya está siempre encendido (un servidor casero, un mini PC, un NAS con Docker) es ideal.
- Un portátil que cierras a menudo es mala idea: el servidor desaparece cada vez que se suspende.
- Un ordenador de sobremesa encendido todo el día gasta bastante más luz que una Raspberry Pi.

Qué es cada cosa:

- **Python**: el lenguaje en el que está hecho el servidor. Hay que tenerlo instalado.
- **Terminal**: la ventana donde se escriben órdenes. En Windows, PowerShell; en Mac, Terminal; en Linux, la
  terminal de tu escritorio.
- **Docker**: un programa que ejecuta otros programas en una caja aislada, con todo lo que necesitan dentro.
- **Cortafuegos (firewall)**: la parte del sistema que decide qué conexiones de otros dispositivos se aceptan.

El servidor usa dos puertos (dos «puertas» numeradas del equipo):

- `8787` (TCP): por aquí habla Snotes con el servidor.
- `47820` (UDP): por aquí responde cuando pulsas «Buscar» en Snotes.

## Linux (Debian, Ubuntu, Linux Mint y parecidos)

En Linux con systemd se usa el mismo instalador que en la Raspberry Pi, y hace exactamente lo mismo: crea el usuario
`snotes`, instala el servidor en `/opt/snotes`, guarda los datos en `/var/lib/snotes` y lo deja arrancando solo.

1. Abre una terminal.
2. Comprueba que tienes Python 3.9 o superior:

   ```bash
   python3 --version
   ```

   Deberías ver algo como `Python 3.12.3`. Si dice que no existe, instálalo con `sudo apt install python3`.

3. Comprueba que tienes `curl`, el programa para descargar archivos:

   ```bash
   curl --version
   ```

   Si dice que no existe, instálalo:

   ```bash
   sudo apt install curl
   ```

4. Copia esta orden, que va en una sola línea, pégala y pulsa Intro. Descarga el instalador de la última versión de
   Snotes y lo ejecuta:

   ```bash
   cd ~ && curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/snotes-servidor.sh && sudo bash snotes-servidor.sh
   ```

   La orden también está en Snotes, con un botón para copiarla: en «Ajustes › Sincronización › Conexiones ›
   Servidor», junto a «Montar un servidor Snotes», pulsa «Cómo» y después «Copiar la orden». Si la estás viendo en
   el móvil, pulsa «Enviar la orden» y mándatela por correo o mensaje.

   Si algo sale mal:

   - **Una línea que empieza por `curl:`**: no se ha descargado y no se ha ejecutado nada. Vuelve a pegar la orden;
     si sale otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).
   - **`El instalador está incompleto o dañado. Descárgalo de nuevo y repite.`**: el archivo ha llegado mal y no se
     ha instalado nada. Vuelve a pegar la orden.

   Para comprobar el instalador antes de ejecutarlo, sigue
   [Comprobar el instalador antes de ejecutarlo](raspberry-pi.md#comprobar-el-instalador-antes-de-ejecutarlo).

5. Primero `sudo` puede pedirte la contraseña de tu usuario de Linux, la de siempre. Después el instalador te pedirá
   la contraseña del servidor, con `Elige la contraseña del servidor (12 caracteres o más):`, y que la repitas: al
   menos 12 caracteres, sin comillas ni barras invertidas. Lo más cómodo son letras, números y guiones. Son dos
   contraseñas distintas.
6. Al terminar verás `Snotes Server está en marcha (1.3.0).` (con la versión que toque) y, debajo, la dirección,
   por ejemplo `http://192.168.1.50:8787/dav/`. Apúntala.
7. Comprueba que está activo:

   ```bash
   sudo systemctl status snotes
   ```

   Debe decir `active (running)`. Pulsa `q` para salir.

Ya arranca solo cada vez que enciendes el equipo. Para actualizarlo, pega la misma orden del paso 4. Para copias de
los datos, cambiar la contraseña o desinstalarlo, todo funciona igual que en la Raspberry: mira esos apartados en la
[guía de la Raspberry Pi](raspberry-pi.md#actualizar-el-servidor).

### Si tienes el cortafuegos activado

Ubuntu y Linux Mint traen el cortafuegos `ufw` desactivado de serie. Si lo has activado, abre los dos puertos:

```bash
sudo ufw allow 8787/tcp
```

```bash
sudo ufw allow 47820/udp
```

En Fedora y otros con `firewalld`:

```bash
sudo firewall-cmd --permanent --add-port=8787/tcp --add-port=47820/udp
```

```bash
sudo firewall-cmd --reload
```

### Que no se suspenda

En la configuración de energía de tu escritorio, desactiva la suspensión automática cuando esté enchufado.

## Windows, la vía rápida

Un solo archivo lo deja todo hecho: instala el servidor para tu cuenta, guarda la contraseña en un archivo que solo tú
puedes leer, lo deja abriéndose solo al iniciar sesión, sin ventanas, y lo abre a la red de casa. Unos 10 minutos.

1. Instala Python 3, como se explica en [Instalar Python](#instalar-python). Si ya lo tienes, sigue.
2. Abre PowerShell: pulsa la tecla de Windows, escribe `PowerShell` y abre «Windows PowerShell». No hace falta
   abrirlo como administrador.
3. Copia esta orden, que va en una sola línea, pégala y pulsa Intro. Crea la carpeta `SnotesServer` en tu carpeta
   personal, descarga en ella el servidor y su instalador, y lo ejecuta:

   ```powershell
   New-Item -ItemType Directory -Force $HOME\SnotesServer | Out-Null; cd $HOME\SnotesServer; curl.exe -fsSL --remote-name-all https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/snotes_server.py https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/instalar-windows.ps1; if ($LASTEXITCODE -eq 0) { powershell -ExecutionPolicy Bypass -File .\instalar-windows.ps1 }
   ```

   Si ves una línea que empieza por `curl:`, algún archivo no se ha descargado y no se ha ejecutado nada. Vuelve a
   pegar la orden; si sale otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).

4. Elige la contraseña del servidor. Es una contraseña nueva, solo para el servidor: no pongas la de Windows. Al
   menos 12 caracteres; una frase va bien. Mientras la escribes solo verás asteriscos. Pulsa Intro, escríbela otra
   vez y pulsa Intro. Apúntala: la escribirás en Snotes, en cada dispositivo.
5. Windows te preguntará si quieres permitir que «Windows PowerShell» haga cambios en el dispositivo. Pulsa «Sí»: es
   solo para abrir el servidor a tu red de casa (en redes privadas). Si tu cuenta no es de administrador, quien lo sea
   tendrá que escribir su contraseña.
6. Al terminar verás `Listo: Snotes Server está en marcha en http://…:8787/dav/`, con la dirección de tu equipo, por
   ejemplo `http://192.168.1.50:8787/dav/`. Apúntala por si «Buscar» no lo encuentra. Si empieza por «Casi listo», no
   diste permiso en el paso anterior: vuelve a pegar la orden y pulsa «Sí».
7. Comprueba que tu red es privada ([Tu red tiene que ser «privada»](#tu-red-tiene-que-ser-privada)) y que Windows no
   se suspende ([Que Windows no se suspenda](#que-windows-no-se-suspenda)).
8. Conecta Snotes, como se explica en [Conectar Snotes](#conectar-snotes).

El servidor se abre al iniciar sesión en Windows, no antes: deja la sesión iniciada (puedes bloquear la pantalla). Sus
datos se guardan en la carpeta `snotes-data` de tu carpeta personal.

### Si ya lo montaste a mano con esta guía

Para seguir con los datos que ya tienes, añade `-Datos $HOME\SnotesServer\datos` al final de la orden, dentro de la
llave, justo detrás de `.\instalar-windows.ps1`. Queda así:

```powershell
New-Item -ItemType Directory -Force $HOME\SnotesServer | Out-Null; cd $HOME\SnotesServer; curl.exe -fsSL --remote-name-all https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/snotes_server.py https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/instalar-windows.ps1; if ($LASTEXITCODE -eq 0) { powershell -ExecutionPolicy Bypass -File .\instalar-windows.ps1 -Datos $HOME\SnotesServer\datos }
```

Si creaste la tarea del Programador de tareas con otro nombre, deshabilítala o bórrala (clic derecho › «Deshabilitar»
o «Eliminar»): si no, habría dos servidores peleando por el mismo puerto. Si se llamaba «Snotes Server», se sustituye
sola.

**Para actualizarlo**, vuelve a pegar la misma orden. Cuando diga `Ya hay una contraseña guardada. Pulsa Intro para
conservarla o escribe una nueva`, pulsa Intro.

**Para quitarlo**, pega esta orden. Deja de abrirse al iniciar sesión, borra lo instalado y, si pulsas «Sí» cuando
Windows pida permiso, quita las reglas del cortafuegos. Tus datos no se tocan.

```powershell
powershell -ExecutionPolicy Bypass -File $HOME\SnotesServer\instalar-windows.ps1 -Quitar
```

**Si algo falla**, mira las últimas líneas del registro del servidor:

```powershell
Get-Content "$env:LOCALAPPDATA\Snotes Server\servidor.log" -Tail 5
```

Si está en marcha, verás la línea `INFO Snotes Server … listo: http://…:8787/dav/`. Si no, busca el mensaje en
[Problemas frecuentes](problemas.md).

## Windows, a mano

Solo si prefieres hacerlo paso a paso; [la vía rápida](#windows-la-vía-rápida) hace lo mismo.

### Instalar Python

1. Abre el navegador y entra en `https://www.python.org/downloads/`.
2. Descarga el instalador de Python para Windows.
3. Ábrelo. Si aparece la casilla para añadir Python al PATH, márcala.
4. Termina la instalación con las opciones de serie.
5. Abre PowerShell: pulsa la tecla de Windows, escribe `PowerShell` y abre «Windows PowerShell».
6. Comprueba que Python funciona:

   ```powershell
   py --version
   ```

   Deberías ver algo como `Python 3.13.1`. Si dice que no reconoce `py`, cierra PowerShell, vuelve a abrirlo y
   prueba otra vez; si sigue igual, reinicia el ordenador.

   Si en lugar de la versión te hace preguntas en inglés (por ejemplo, si quieres instalar Python ahora), contesta
   que sí a cada una: escribe `y` y pulsa Intro. Cuando termine, vuelve a escribir `py --version`.

Si venías de la [vía rápida](#windows-la-vía-rápida), vuelve a su paso 2.

### Descargar el servidor

1. Crea una carpeta para el servidor dentro de tu carpeta personal:

   ```powershell
   mkdir $HOME\SnotesServer
   ```

2. Entra en ella:

   ```powershell
   cd $HOME\SnotesServer
   ```

3. Descarga el programa. Escribe `curl.exe`, con el `.exe`: en PowerShell, `curl` a secas es otra cosa.

   ```powershell
   curl.exe -fsSLO https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/snotes_server.py
   ```

   Si ves una línea que empieza por `curl:`, algún archivo no se ha descargado. Vuelve a pegar la orden; si sale
   otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).

4. Comprueba que está completo:

   ```powershell
   py snotes_server.py --version
   ```

   Deberías ver `Snotes Server` y su versión, por ejemplo `Snotes Server 1.3.0`.

### Probarlo a mano

1. Escribe la contraseña del servidor en una variable (cámbiala por la tuya; al menos 12 caracteres: desde la versión
   1.2.2, con menos el servidor no arranca). Usa solo letras sin tildes, números y guiones: te evitará problemas al
   dejarlo arrancando solo.

   ```powershell
   $env:SNOTES_PASSWORD = 'limon-tortuga-faro-27-nube'
   ```

2. Arranca el servidor, con los datos en la carpeta `datos`:

   ```powershell
   py snotes_server.py --data $HOME\SnotesServer\datos
   ```

3. Deberías ver líneas como estas:

   ```text
   2026-12-13 10:00:00,000 INFO Snotes Server 1.3.0 listo: http://192.168.1.50:8787/dav/ (edición en directo en /collab/)
   2026-12-13 10:00:00,001 INFO Datos en C:\Users\tu-usuario\SnotesServer\datos
   ```

   Apunta la dirección.
4. Windows te preguntará si permites que Python se comunique por la red. Permítelo solo en **redes privadas**, nunca
   en públicas.
5. Conecta Snotes desde otro dispositivo con esa dirección, como se explica en
   [Conectar Snotes](#conectar-snotes).
6. Para parar el servidor, vuelve a PowerShell y pulsa Ctrl y C.

Mientras la ventana de PowerShell esté abierta, el servidor funciona. Si la cierras, se para. Para que arranque solo,
sigue el apartado siguiente.

Al pulsar «Buscar», el servidor responde con su nombre, que por defecto es el del equipo; cámbialo con `SNOTES_NAME`
o apágalo con `SNOTES_NO_DISCOVERY=1` si el portátil va a otras redes. Se ponen igual que la contraseña: en
PowerShell, `$env:SNOTES_NAME = 'snotes'`; en `arrancar.cmd`, una línea `set "SNOTES_NAME=snotes"`.

### Tu red tiene que ser «privada»

Windows trata las redes como «públicas» (una cafetería) o «privadas» (tu casa). En una red pública bloquea las
conexiones entrantes y el servidor no se ve.

1. Abre «Configuración» de Windows.
2. Entra en «Red e Internet».
3. Entra en tu conexión (wifi o Ethernet) y después en las propiedades de tu red.
4. En el tipo de perfil de red, elige «Red privada».

### Abrir los puertos en el cortafuegos de Windows

Si el servidor arranca solo (sin ventana), Windows no te preguntará nada y bloqueará las conexiones. Abre los puertos
una vez:

1. Pulsa la tecla de Windows, escribe `PowerShell`, haz clic derecho en «Windows PowerShell» y elige «Ejecutar como
   administrador».
2. Permite el puerto de Snotes en redes privadas:

   ```powershell
   New-NetFirewallRule -DisplayName "Snotes Server (8787)" -Direction Inbound -Protocol TCP -LocalPort 8787 -Action Allow -Profile Private
   ```

3. Permite el puerto de «Buscar» en redes privadas:

   ```powershell
   New-NetFirewallRule -DisplayName "Snotes Server (búsqueda)" -Direction Inbound -Protocol UDP -LocalPort 47820 -Action Allow -Profile Private
   ```

Tras cada orden verás un resumen de la regla creada, con `Enabled : True`.

### Que arranque solo en Windows

Vas a crear un pequeño archivo que arranca el servidor y una tarea programada que lo ejecuta al encender el equipo.

1. En PowerShell (normal, no hace falta administrador), averigua dónde está instalado Python:

   ```powershell
   py -c "import sys; print(sys.executable)"
   ```

   Verás una ruta como `C:\Users\tu-usuario\AppData\Local\Programs\Python\Python313\python.exe`. Cópiala.

2. Abre el Bloc de notas con un archivo nuevo en tu carpeta del servidor:

   ```powershell
   notepad $HOME\SnotesServer\arrancar.cmd
   ```

   Te preguntará si quieres crear el archivo. Di que sí.

3. Pega este contenido. Cambia la ruta de Python por la que copiaste y la contraseña por la tuya:

   ```bat
   @echo off
   set "SNOTES_PASSWORD=limon-tortuga-faro-27-nube"
   set "SNOTES_DATA=%USERPROFILE%\SnotesServer\datos"
   "C:\Users\tu-usuario\AppData\Local\Programs\Python\Python313\python.exe" "%USERPROFILE%\SnotesServer\snotes_server.py" >> "%USERPROFILE%\SnotesServer\registro.txt" 2>&1
   ```

   La contraseña no puede llevar `%`, `"`, `^`, `&`, `<`, `>` ni `|`, ni letras con tilde o `ñ`.

4. Guarda el archivo (Ctrl y G) y cierra el Bloc de notas.

   Este archivo lleva tu contraseña escrita. Está en tu carpeta personal, que el resto de cuentas normales del equipo
   no pueden leer, pero cualquiera que use tu sesión de Windows sí.

5. Pulsa la tecla de Windows, escribe `Programador de tareas` y ábrelo.
6. En el panel de la derecha, pulsa «Crear tarea…» (no «Crear tarea básica»).
7. En la pestaña «General», escribe un nombre: `Snotes Server`.
8. En esa misma pestaña, marca «Ejecutar tanto si el usuario inició sesión como si no». Así arranca al encender el
   equipo, sin esperar a que entres, y sin ventana.
9. En la pestaña «Desencadenadores», pulsa «Nuevo…», elige «Al iniciar el sistema» y acepta.
10. En la pestaña «Acciones», pulsa «Nuevo…». En «Programa o script», pulsa «Examinar…», elige el archivo
    `arrancar.cmd` de tu carpeta `SnotesServer` y acepta.
11. En la pestaña «Condiciones», desmarca la opción de iniciar la tarea solo si el equipo está conectado a la
    corriente alterna.
12. En la pestaña «Configuración», desmarca «Detener la tarea si se ejecuta durante más de». Si la dejas marcada,
    Windows pararía el servidor a los tres días.
13. Pulsa «Aceptar». Windows te pedirá la contraseña de tu cuenta de Windows (no el PIN): la necesita para ejecutar
    la tarea sin que hayas iniciado sesión.
14. En la lista de tareas, haz clic derecho en «Snotes Server» y elige «Ejecutar» para arrancarlo ahora.
15. Abre `registro.txt` para comprobar que ha arrancado:

    ```powershell
    Get-Content $HOME\SnotesServer\registro.txt -Tail 5
    ```

    Deberías ver la línea `INFO Snotes Server … listo: http://…:8787/dav/`.

Para pararlo: en el Programador de tareas, clic derecho en «Snotes Server» y «Finalizar». Para que deje de arrancar
solo: clic derecho y «Deshabilitar».

Para actualizarlo: finaliza la tarea, vuelve a descargar `snotes_server.py` con la misma orden de antes (sustituye al
anterior) y ejecuta la tarea otra vez. Tus datos, en `SnotesServer\datos`, no se tocan.

### Que Windows no se suspenda

1. Abre «Configuración › Sistema».
2. Entra en el apartado de energía (según la versión, «Inicio/apagado y suspensión» o «Energía y batería»).
3. Cuando esté conectado a la corriente, pon la suspensión en «Nunca». La pantalla sí puede apagarse.

## macOS

### Comprobar Python

1. Abre Terminal («Aplicaciones › Utilidades › Terminal»).
2. Escribe:

   ```bash
   python3 --version
   ```

3. Si es la primera vez, el Mac te ofrecerá instalar las herramientas de línea de órdenes para desarrolladores.
   Acepta la instalación y espera a que termine. Después vuelve a escribir `python3 --version`.
4. Deberías ver algo como `Python 3.9.6` o superior.

### Descargar y probar el servidor

1. Crea una carpeta para el servidor. No la pongas en «Documentos», «Escritorio» ni «Descargas»: macOS protege esas
   carpetas y el servidor no podría usarlas al arrancar solo.

   ```bash
   mkdir -p ~/SnotesServer
   ```

2. Entra en ella:

   ```bash
   cd ~/SnotesServer
   ```

3. Descarga el programa:

   ```bash
   curl -fsSLO https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/snotes_server.py
   ```

   Si ves una línea que empieza por `curl:`, algún archivo no se ha descargado. Vuelve a pegar la orden; si sale
   otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).

4. Comprueba que está completo:

   ```bash
   python3 snotes_server.py --version
   ```

   Deberías ver `Snotes Server 1.3.0` o la versión que toque.

5. Arranca el servidor para probarlo (cambia la contraseña por la tuya, de al menos 12 caracteres: desde la versión
   1.2.2, con menos el servidor no arranca). El espacio al principio de la línea hace que la contraseña no quede
   guardada en el historial de Terminal:

   ```bash
    SNOTES_PASSWORD='limon-tortuga-faro-27-nube' python3 snotes_server.py --data ~/SnotesServer/datos
   ```

6. Deberías ver la línea `INFO Snotes Server … listo: http://192.168.1.60:8787/dav/`. Apunta la dirección.
7. Si macOS te pregunta si Python puede aceptar conexiones entrantes o usar la red local, permítelo.
8. Para pararlo, pulsa Ctrl y C.

Al pulsar «Buscar», el servidor responde con su nombre, que por defecto es el del equipo; cámbialo con `SNOTES_NAME`
o apágalo con `SNOTES_NO_DISCOVERY=1` si el portátil va a otras redes. Se ponen igual que la contraseña: delante de la
orden (`SNOTES_NAME='snotes'`) o, en el archivo de arranque del apartado siguiente, como otra pareja `<key>` y
`<string>` dentro de `EnvironmentVariables`.

### Que arranque solo en macOS

1. Averigua tu nombre de usuario del Mac:

   ```bash
   whoami
   ```

   Verás tu nombre corto, por ejemplo `ana`.

2. Crea el archivo de arranque con el editor `nano`:

   ```bash
   nano ~/Library/LaunchAgents/es.secretstudios.snotes-server.plist
   ```

3. Pega este contenido. Cambia `ana` (cuatro veces) por tu nombre de usuario y la contraseña por la tuya:

   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
     <key>Label</key>
     <string>es.secretstudios.snotes-server</string>
     <key>ProgramArguments</key>
     <array>
       <string>/usr/bin/python3</string>
       <string>/Users/ana/SnotesServer/snotes_server.py</string>
       <string>--data</string>
       <string>/Users/ana/SnotesServer/datos</string>
     </array>
     <key>EnvironmentVariables</key>
     <dict>
       <key>SNOTES_PASSWORD</key>
       <string>limon-tortuga-faro-27-nube</string>
     </dict>
     <key>RunAtLoad</key>
     <true/>
     <key>KeepAlive</key>
     <true/>
     <key>StandardErrorPath</key>
     <string>/Users/ana/SnotesServer/registro.txt</string>
   </dict>
   </plist>
   ```

   La contraseña no puede llevar `<` ni `&`.

4. Guarda: Ctrl y O, después Intro. Sal: Ctrl y X.
5. Haz que solo tú puedas leer ese archivo, porque lleva tu contraseña:

   ```bash
   chmod 600 ~/Library/LaunchAgents/es.secretstudios.snotes-server.plist
   ```

6. Actívalo:

   ```bash
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/es.secretstudios.snotes-server.plist
   ```

7. Comprueba que ha arrancado:

   ```bash
   tail -n 5 ~/SnotesServer/registro.txt
   ```

   Deberías ver la línea `INFO Snotes Server … listo: http://…:8787/dav/`.

Desde ahora arranca solo cada vez que inicias sesión en el Mac. Funciona mientras tu sesión está abierta, también con
la pantalla bloqueada; si cierras la sesión o el Mac entra en reposo, se para.

Para que el Mac no entre en reposo, en «Ajustes del Sistema», en el apartado de energía o de batería, activa la opción
que evita el reposo automático cuando la pantalla está apagada (estando conectado a la corriente).

Para pararlo y que deje de arrancar solo:

```bash
launchctl bootout gui/$(id -u)/es.secretstudios.snotes-server
```

Para actualizarlo: páralo con la orden anterior, vuelve a descargar `snotes_server.py` con la misma orden de antes y
actívalo otra vez con `launchctl bootstrap` (paso 6).

## Docker

Docker es cómodo si ya lo usas (por ejemplo, en un NAS o en un servidor casero). Si no lo conoces, es más sencillo
cualquiera de las opciones anteriores.

### En un NAS, con Docker Compose

Si tu NAS (Synology, QNAP, Unraid, TrueNAS…) o tu servidor casero tiene Linux con Docker Compose, es la forma más
cómoda: un archivo lo deja todo puesto y «Buscar» lo encuentra solo. Solo funciona en Linux: con Docker Desktop de
Windows o de Mac, usa [docker run](#con-docker-run).

1. Abre una terminal en el equipo (en un NAS, normalmente por SSH).
2. Crea una carpeta y entra en ella:

   ```bash
   mkdir -p ~/snotes-servidor && cd ~/snotes-servidor
   ```

3. Descarga el programa, la receta del contenedor (`Dockerfile`) y la de Compose (`compose.yml`):

   ```bash
   curl -fsSL --remote-name-all \
     https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/snotes_server.py \
     https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/Dockerfile \
     https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/compose.yml
   ```

   Si ves una línea que empieza por `curl:`, algún archivo no se ha descargado. Vuelve a pegar la orden; si sale
   otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).

4. Crea el archivo de la contraseña, que se llama `.env` (con el punto delante):

   ```bash
   nano .env
   ```

5. Escribe esta línea con tu contraseña, de al menos 12 caracteres:

   ```text
   SNOTES_PASSWORD=limon-tortuga-faro-27-nube
   ```

   Si lleva `$` o `#`, ponla entre comillas simples: `SNOTES_PASSWORD='mi$frase#de-ejemplo-larga'`.

6. Guarda con Ctrl y O, Intro, y sal con Ctrl y X.
7. Haz que solo tú puedas leerlo, porque la contraseña queda escrita tal cual:

   ```bash
   chmod 600 .env
   ```

8. Arráncalo:

   ```bash
   docker compose up -d
   ```

   La primera vez descarga de Docker Hub la imagen `python:3-slim` y construye la del servidor; tarda unos minutos.
   Si sale un error con `Falta SNOTES_PASSWORD en el archivo .env`, revisa que el archivo se llame exactamente
   `.env`, que esté en esta carpeta y que la línea empiece por `SNOTES_PASSWORD=`.

9. Comprueba que ha arrancado:

   ```bash
   docker logs snotes
   ```

   Deberías ver `INFO Snotes Server … listo: http://…:8787/dav/`. Ese registro anota también la IP de cada
   dispositivo que se conecta.

En Snotes, «Buscar» lo encuentra como `snotes-nas`; conéctalo como en [Conectar Snotes](#conectar-snotes). Arranca
solo cada vez que arranca Docker. Tus datos se guardan en el volumen `snotes-data`, el mismo que usa `docker run` más
abajo. Si ya lo tenías montado así, quita antes ese contenedor con `docker rm -f snotes` y seguirás con tus datos.

Si el NAS tiene el cortafuegos activado, abre en él `8787` (TCP) y `47820` (UDP) para tu red de casa. No lo montes así
en un equipo con IP pública (un VPS): quedaría abierto a internet; mira
[Usar tu servidor fuera de casa](fuera-de-casa.md).

Para actualizarlo, entra en la carpeta, descarga otra vez los tres archivos (paso 3) y escribe:

```bash
docker compose up -d --build
```

### Con docker run

La forma de siempre, que sirve también en Docker Desktop.

1. Crea una carpeta y entra en ella:

   ```bash
   mkdir -p ~/snotes-servidor && cd ~/snotes-servidor
   ```

2. Descarga el programa y la receta del contenedor (`Dockerfile`):

   ```bash
   curl -fsSL --remote-name-all \
     https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/snotes_server.py \
     https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/Dockerfile
   ```

   Si ves una línea que empieza por `curl:`, algún archivo no se ha descargado. Vuelve a pegar la orden; si sale
   otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).

3. Construye la imagen:

   ```bash
   docker build -t snotes-server .
   ```

   Al final verás que la imagen `snotes-server` se ha creado.

4. Crea un archivo con la configuración, para que la contraseña no quede a la vista en la orden:

   ```bash
   nano snotes.env
   ```

5. Escribe estas dos líneas (con tu contraseña y el nombre que quieras ver al pulsar «Buscar»), sin comillas. La
   contraseña, de al menos 12 caracteres: desde la versión 1.2.2, con menos el servidor no arranca.

   ```text
   SNOTES_PASSWORD=limon-tortuga-faro-27-nube
   SNOTES_NAME=snotes-docker
   ```

6. Guarda con Ctrl y O, Intro, y sal con Ctrl y X.
7. Haz que solo tú puedas leerlo:

   ```bash
   chmod 600 snotes.env
   ```

8. Arranca el contenedor:

   ```bash
   docker run -d --name snotes --restart unless-stopped \
     -p 8787:8787 -p 47820:47820/udp \
     --env-file snotes.env -v snotes-data:/data snotes-server
   ```

   Docker abre esos puertos aunque el cortafuegos (`ufw`) los tenga cerrados. En un equipo con IP pública (un VPS)
   quedarían abiertos a internet: allí usa `-p 127.0.0.1:8787:8787` y Tailscale o un proxy con HTTPS (mira
   [Usar tu servidor fuera de casa](fuera-de-casa.md)).

9. Comprueba que ha arrancado:

   ```bash
   docker logs snotes
   ```

   Deberías ver `INFO Snotes Server … listo`. La dirección que aparece ahí es la de dentro del contenedor y no
   sirve: en Snotes usa la IP del equipo donde corre Docker, por ejemplo `http://192.168.1.50:8787/dav/`.

Con `--restart unless-stopped`, el contenedor arranca solo cada vez que arranca Docker. Asegúrate de que Docker
arranca al encender el equipo (en Docker Desktop, en sus ajustes, la opción de arrancar al iniciar sesión).

Tus datos se guardan en el volumen `snotes-data`, que sobrevive aunque borres el contenedor.

**«Buscar» y Docker.** Con los puertos redirigidos (`-p`), la búsqueda automática normalmente no llega al
contenedor. Escribe la dirección a mano en Snotes. En Linux puedes cambiar los dos `-p` por `--network host` y
entonces «Buscar» sí lo encuentra.

Para actualizarlo:

1. Descarga otra vez los dos archivos (paso 2).
2. Vuelve a construir la imagen (paso 3).
3. Para y borra el contenedor viejo (tus datos siguen en el volumen):

   ```bash
   docker rm -f snotes
   ```

4. Arranca el nuevo con la misma orden del paso 8.

Para hacer una copia de los datos:

```bash
docker cp snotes:/data ./copia-snotes
```

## Conectar Snotes

Es igual en todos los casos. Con el dispositivo en el mismo wifi que el equipo del servidor:

1. En Snotes, entra en «Ajustes › Sincronización».
2. En «Conexiones», fila «Servidor», pulsa «Configurar» (o «Editar»).
3. Pulsa «Buscar» y elige tu servidor. Si no aparece, escribe la dirección en «Dirección», por ejemplo
   `http://192.168.1.50:8787/dav/`, con `http://` al principio y `/dav/` al final.
4. En «Usuario» tiene que poner `snotes`. Se rellena solo al elegir el servidor de la lista; si escribiste la
   dirección a mano, escríbelo tú.
5. En «Contraseña», la del servidor.
6. En «Cifrado de extremo a extremo», escribe tu frase en «Frase de cifrado» y pulsa «Guardar».
7. En «Dónde se sincroniza», activa el interruptor de «Servidor». Puedes tener otras conexiones activadas a la vez,
   como «Google Drive»: cada cambio va a todas.
8. Pulsa «Sincronizar ahora».

Los detalles, con lo que deberías ver en cada paso, están en [Conectar Snotes](raspberry-pi.md#9-conectar-snotes) de
la guía de la Raspberry Pi.

## Privacidad

- Sin el cifrado de extremo a extremo, cualquiera que pueda entrar en ese ordenador (otra cuenta con permisos de
  administrador, quien lo repare, un programa malicioso) puede leer tus notas en la carpeta de datos.
- Con cifrado, solo ve datos ilegibles, cuántos elementos hay, cuánto ocupan y cuándo cambian.
- Sin HTTPS, la contraseña del servidor viaja sin proteger por tu red de casa.
- El registro del servidor anota la IP de cada dispositivo y las rutas pedidas, nunca títulos ni contenido.
- El servidor no se conecta a nada por su cuenta.

## Actualizar el servidor

Cuando Snotes avisa de que hay una versión nueva del servidor, actualízalo por la misma vía por la que lo montaste. Tus
notas, la contraseña y la configuración se conservan.

¿No recuerdas cómo lo montaste en Windows? Si en tu carpeta `SnotesServer` hay un archivo `instalar-windows.ps1`, usas
la vía rápida; si no, lo montaste a mano.

- **Linux**: pega la misma orden del [paso 4](#linux-debian-ubuntu-linux-mint-y-parecidos).
- **Windows por la vía rápida**: vuelve a pegar la [misma orden](#windows-la-vía-rápida) y, cuando pregunte por la
  contraseña, pulsa Intro para conservarla.
- **Windows a mano**: sigue [«Para actualizarlo»](#que-arranque-solo-en-windows).
- **macOS**: sigue [«Para actualizarlo»](#que-arranque-solo-en-macos).
- **Docker**: sigue [Docker Compose](#en-un-nas-con-docker-compose) o [docker run](#con-docker-run), en su «Para
  actualizarlo».

## Si algo falla

- **«Buscar» no encuentra el servidor**: mira
  [«Buscar» no encuentra el servidor](problemas.md#buscar-no-encuentra-el-servidor). Siempre puedes escribir la
  dirección a mano.
- **El servidor corre en Windows y nadie lo ve**: mira [El firewall de Windows](problemas.md#el-firewall-de-windows).
- **El servidor no arranca**: mira [El servidor no arranca](problemas.md#el-servidor-no-arranca).
- **La orden de descarga da un error que empieza por `curl:`**: mira
  [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).
- **Cualquier otro mensaje**: búscalo en [Problemas frecuentes](problemas.md).

---

Desarrollado por MrSecret · © 2026 Secret Studios
