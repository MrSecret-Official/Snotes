# Servidor Snotes en una Raspberry Pi

Esta guía te lleva desde una Raspberry Pi recién comprada hasta tener tus notas sincronizadas con ella. Tardarás
entre una y dos horas la primera vez, casi todo esperando a que algo se descargue o se grabe.

Al terminar tendrás:

- una Raspberry Pi encendida en tu casa, con el servidor Snotes arrancando solo cada vez que se enciende;
- Snotes sincronizando con ella en todos tus dispositivos, con tus notas cifradas;
- los respaldos automáticos de Snotes guardándose también en ella.

Si alguna palabra no te suena, mira primero [el índice de las guías](README.md), donde se explica qué es sincronizar,
qué es un respaldo y qué es el cifrado de extremo a extremo.

## Qué es cada cosa

- **Raspberry Pi**: un ordenador pequeño y barato, del tamaño de una baraja de cartas. Gasta muy poca luz, así que
  puede estar encendido siempre.
- **Raspberry Pi OS**: el sistema operativo de la Raspberry, como Windows en un PC. Se graba en una tarjeta microSD
  o en un disco SSD.
- **Raspberry Pi Imager**: el programa oficial que graba Raspberry Pi OS en la tarjeta desde tu ordenador.
- **SSH**: una forma de manejar la Raspberry desde tu ordenador escribiendo órdenes, sin conectarle pantalla ni
  teclado. Escribes en una ventana de tu ordenador y las órdenes se ejecutan en la Raspberry.
- **Terminal**: la ventana donde escribes esas órdenes. En Windows se llama PowerShell; en Mac, Terminal.
- **Servidor Snotes**: un programa pequeño que guarda en la Raspberry lo que le envía Snotes. Habla un idioma estándar
  llamado WebDAV.
- **Dirección IP**: el número que identifica a la Raspberry dentro de tu casa, por ejemplo `192.168.1.40`.

## 1. Material necesario

- **Una Raspberry Pi.** Te sirve una Raspberry Pi 4 o 5 con 2 GB de memoria o más. Una Raspberry Pi 3 B+ o una Zero 2
  W también funcionan, pero van más justas.
- **Su fuente de alimentación oficial.** La Raspberry Pi 5 necesita la de 27 W; la 4, la de 15 W. Una fuente
  cualquiera de móvil suele dar problemas raros: cortes, tarjetas dañadas.
- **Una tarjeta microSD de 32 GB o más**, de una marca conocida y de clase A1 o A2. O mejor, un disco SSD: lo
  explicamos en [Tarjeta SD frente a SSD](#tarjeta-sd-frente-a-ssd).
- **Un lector de tarjetas** para tu ordenador, si no tiene ranura para microSD.
- **Una caja** para la Raspberry. Mejor si tiene ventilación o disipador.
- **Un cable de red** del router a la Raspberry. Es opcional (también puede ir por wifi), pero un cable es más estable
  y más rápido.
- **Tu ordenador**, con Windows o con Mac, para prepararlo todo.

No necesitas pantalla, teclado ni ratón para la Raspberry.

## 2. Grabar Raspberry Pi OS en la tarjeta

1. En tu ordenador, abre el navegador y entra en `https://www.raspberrypi.com/software/`.
2. Descarga Raspberry Pi Imager para tu sistema (Windows o macOS).
3. Instálalo como cualquier otro programa y ábrelo.
4. Mete la tarjeta microSD en el lector de tu ordenador.
5. En Raspberry Pi Imager, elige el modelo de tu Raspberry Pi.
6. Elige el sistema operativo. Busca el apartado con otras versiones de Raspberry Pi OS y elige **Raspberry Pi OS
   Lite (64-bit)**. «Lite» significa sin escritorio: es lo ideal para un servidor, porque gasta menos.
7. Elige dónde grabarlo: tu tarjeta microSD. Fíjate bien en el tamaño para no elegir otro disco.
8. Imager te ofrecerá personalizar el sistema. Acepta. Según la versión del programa, aparece como pasos del propio
   asistente o como una ventana de ajustes. Rellena estos datos:
   - **Nombre del equipo (hostname)**: escribe `snotes`. Es el nombre con el que verás la Raspberry en tu red y al
     pulsar «Buscar» en Snotes.
   - **Usuario y contraseña**: elige un nombre de usuario (por ejemplo, tu nombre en minúsculas, sin tildes ni
     espacios) y una contraseña. Apúntalos: los necesitarás enseguida. En esta guía escribiremos `tu-usuario` donde
     tienes que poner el tuyo.
   - **Wifi**: solo si no vas a usar cable. Escribe el nombre de tu wifi y su contraseña, y elige España como país.
   - **Zona horaria**: `Europe/Madrid` (o la tuya) y la distribución de teclado `es`.
   - **SSH**: actívalo y elige entrar con contraseña. Sin esto no podrás manejar la Raspberry desde tu ordenador.
   - **Raspberry Pi Connect**: si te lo ofrece, déjalo desactivado.
9. Confirma que quieres grabar. Imager avisará de que se borrará todo lo que haya en la tarjeta.
10. Espera a que termine de grabar y de verificar. Puede tardar entre 5 y 15 minutos.
11. Cuando Imager diga que ha terminado, saca la tarjeta del ordenador.

## 3. Primer arranque

1. Mete la tarjeta microSD en la ranura de la Raspberry Pi (por debajo de la placa).
2. Si usas cable, conecta el cable de red entre la Raspberry y tu router.
3. Conecta la fuente de alimentación. La Raspberry se enciende sola: no tiene botón de encendido (salvo la 5, que lo
   tiene, pero arranca sola al enchufarla).
4. Espera unos 5 minutos. El primer arranque es más lento porque el sistema se prepara y se reinicia una vez. Verás
   una luz verde parpadeando mientras trabaja.

## 4. Entrar en la Raspberry por SSH

### Desde Windows (PowerShell)

1. Pulsa la tecla de Windows, escribe `PowerShell` y abre «Windows PowerShell».
2. Escribe esta orden, cambiando `tu-usuario` por el usuario que elegiste en Imager, y pulsa Intro:

   ```powershell
   ssh tu-usuario@snotes.local
   ```

3. La primera vez verás un mensaje en inglés parecido a este:

   ```text
   The authenticity of host 'snotes.local' can't be established.
   ...
   Are you sure you want to continue connecting (yes/no/[fingerprint])?
   ```

   Es normal: tu ordenador no conocía la Raspberry. Escribe `yes` y pulsa Intro.
4. Escribe la contraseña que elegiste en Imager y pulsa Intro. Mientras la escribes no se ve nada, ni siquiera
   asteriscos. Es normal.
5. Si todo ha ido bien, verás una línea que termina así:

   ```text
   tu-usuario@snotes:~ $
   ```

   Desde ahora, todo lo que escribas en esta ventana se ejecuta en la Raspberry.

Si aparece `Could not resolve hostname snotes.local`, tu ordenador no encuentra la Raspberry por su nombre. Entra en
la página de tu router (suele estar en `http://192.168.1.1`; la dirección y la contraseña vienen en una pegatina del
router), busca la lista de dispositivos conectados y apunta la dirección IP del que se llama `snotes`. Después usa esa
dirección:

```powershell
ssh tu-usuario@192.168.1.40
```

(con tu dirección en lugar de `192.168.1.40`).

### Desde Mac

1. Abre Terminal: está en «Aplicaciones › Utilidades › Terminal». También puedes pulsar Comando y espacio, escribir
   `Terminal` y pulsar Intro.
2. Escribe esta orden, cambiando `tu-usuario` por el tuyo, y pulsa Intro:

   ```bash
   ssh tu-usuario@snotes.local
   ```

3. La primera vez te preguntará si quieres seguir conectando. Escribe `yes` y pulsa Intro.
4. Escribe la contraseña (no se ve mientras escribes) y pulsa Intro.
5. Verás una línea que termina en `tu-usuario@snotes:~ $`. Ya estás dentro.

### Cómo salir

Cuando termines, escribe `exit` y pulsa Intro. La Raspberry sigue encendida y el servidor sigue funcionando; solo se
cierra tu conexión con ella.

## 5. Poner al día el sistema

Antes de instalar nada, actualiza el sistema. Escribe cada orden en la ventana de SSH y pulsa Intro.

1. Descarga la lista de actualizaciones:

   ```bash
   sudo apt update
   ```

   `sudo` significa «hazlo como administrador». La primera vez puede pedirte tu contraseña. Al final verás algo como
   `All packages are up to date` o el número de paquetes que se pueden actualizar.

2. Instala las actualizaciones:

   ```bash
   sudo apt full-upgrade -y
   ```

   Puede tardar varios minutos. Espera a que vuelva a aparecer la línea `tu-usuario@snotes:~ $`.

3. Comprueba que tienes Python 3, el lenguaje en el que está hecho el servidor:

   ```bash
   python3 --version
   ```

   Deberías ver `Python 3.` seguido de un número, por ejemplo `Python 3.11.2`. El servidor necesita la 3.9 o superior;
   Raspberry Pi OS ya la trae.

## 6. Instalar el servidor Snotes

El servidor se instala con una sola orden. Descarga el instalador de la última versión de Snotes y lo ejecuta. El
instalador lleva dentro todo lo que necesita y comprueba que ha llegado entero antes de tocar nada.

1. Piensa la contraseña del servidor. Es la que escribirás en Snotes en cada dispositivo. Reglas:
   - al menos 12 caracteres (mejor 20 o más);
   - sin comillas (`"` y `'`) ni barras invertidas (`\`), porque el instalador no las admite;
   - lo más cómodo: letras, números y guiones, por ejemplo `limon-tortuga-faro-27-nube`.

   No es la misma contraseña que la de tu usuario de la Raspberry, ni la frase de cifrado de Snotes. Son tres cosas
   distintas.

2. Pega esta orden dentro de la ventana de SSH, cuando veas la línea `tu-usuario@snotes:~ $`, y pulsa Intro. Va en
   una sola línea:

   ```bash
   cd ~ && curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/snotes-servidor.sh && sudo bash snotes-servidor.sh
   ```

   Para pegar en PowerShell: clic derecho o Ctrl y V. En el Terminal del Mac: Comando y V.

   La orden también está en Snotes, con un botón para copiarla: en «Ajustes › Sincronización › Conexiones ›
   Servidor», junto a «Montar un servidor Snotes», pulsa «Cómo» y después «Copiar la orden». Si la estás viendo en
   el móvil, pulsa «Enviar la orden» y mándatela por correo o mensaje para pegarla en el ordenador.

   La orden entra en tu carpeta personal, descarga allí el instalador, `snotes-servidor.sh`, y lo ejecuta como
   administrador. Si prefieres comprobar el instalador antes de ejecutarlo, mira
   [Comprobar el instalador antes de ejecutarlo](#comprobar-el-instalador-antes-de-ejecutarlo), al final de este
   apartado.

   Si algo sale mal:

   - **Texto rojo que habla de «fsSLO» o de «&&»**: la has pegado en tu ordenador y no en la Raspberry. Entra
     primero por SSH, como en el [paso 4](#4-entrar-en-la-raspberry-por-ssh), y vuelve a pegarla.
   - **Una línea que empieza por `curl:`**: no se ha descargado y no se ha ejecutado nada. Vuelve a pegar la orden;
     si sale otra vez, mira [El servidor no se descarga](problemas.md#el-servidor-no-se-descarga).
   - **`El instalador está incompleto o dañado. Descárgalo de nuevo y repite.`**: el archivo ha llegado mal y no se
     ha instalado nada. Vuelve a pegar la orden.

3. El instalador te pedirá la contraseña del servidor:

   ```text
   Elige la contraseña del servidor (12 caracteres o más):
   ```

   Escríbela (no se ve mientras escribes) y pulsa Intro.
4. Te pedirá que la repitas:

   ```text
   Repítela:
   ```

   Escríbela otra vez y pulsa Intro. Si no coinciden, verás `No coinciden. Prueba otra vez.` y te la volverá a pedir.
   Si es corta, verás `Demasiado corta: usa al menos 12 caracteres.`. Si lleva comillas o barras invertidas, verás
   `Sin comillas ni barras invertidas. Prueba otra vez.`. En los dos casos te la volverá a pedir.
5. Al terminar verás un resumen parecido a este:

   ```text
   Snotes Server está en marcha (1.3.0).
     Dirección:  http://192.168.1.40:8787/dav/
     Usuario:    snotes
     Nombre:     snotes
     Datos:      /var/lib/snotes

   En Snotes: Ajustes › Sincronización › Conexiones › Servidor › Configurar › Buscar.
   Si aún no lo tienes, activa en Snotes el cifrado de extremo a extremo: sin HTTPS, la contraseña del servidor y el tráfico viajan sin cifrar por tu red.
   ```

   Apunta la dirección y el usuario. El número entre paréntesis es la versión del servidor y puede ser otro. El
   nombre es el que pusiste en Imager. La última línea es un recordatorio: el cifrado lo activas en el
   [paso 9](#paso-b-cifrado-de-extremo-a-extremo).

   Si en lugar de eso ves `El servidor no ha arrancado.`, mira
   [El servidor no arranca](problemas.md#el-servidor-no-arranca).

Qué ha hecho el instalador, por si te lo preguntas:

- ha creado un usuario del sistema llamado `snotes`, que no puede iniciar sesión y solo sirve para ejecutar el
  servidor sin permisos de administrador;
- ha copiado el servidor a `/opt/snotes`;
- ha creado la carpeta de tus datos en `/var/lib/snotes`, que solo puede leer ese usuario;
- ha guardado la configuración, con tu contraseña, en `/etc/snotes/server.env`, que solo puede leer el administrador;
- ha dejado el servidor como servicio: arranca solo cada vez que se enciende la Raspberry y se reinicia solo si
  falla.

El instalador, `snotes-servidor.sh`, se queda en tu carpeta personal. Puedes borrarlo con
`rm ~/snotes-servidor.sh`: para actualizar, la misma orden descarga uno nuevo.

### Comprobar el instalador antes de ejecutarlo

Es opcional. Sirve para detectar una descarga dañada o incompleta antes de ejecutar nada. No te protege si alguien
cambiara el instalador en el sitio donde se publica, porque el instalador y la lista de comprobación salen del mismo
sitio.

En lugar de la orden del paso 2, escribe estas cuatro, una a una:

```bash
cd ~
curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/snotes-servidor.sh
curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/SHA256SUMS.txt
sha256sum --ignore-missing -c SHA256SUMS.txt
```

La última debe decir `snotes-servidor.sh: OK`. Entonces ejecuta el instalador y sigue en el paso 3:

```bash
sudo bash snotes-servidor.sh
```

Si dice `FAILED`, no lo ejecutes: vuelve a escribir las cuatro órdenes.

## 7. Comprobar que funciona

1. Mira el estado del servicio:

   ```bash
   sudo systemctl status snotes
   ```

   Busca la línea `Active:`. Debe decir `active (running)` en verde. Pulsa la tecla `q` para salir de esa pantalla.

2. Mira las últimas líneas del registro del servidor:

   ```bash
   sudo journalctl -u snotes -n 20 --no-pager
   ```

   Entre ellas deberías ver una parecida a esta:

   ```text
   INFO Snotes Server 1.3.0 listo: http://192.168.1.40:8787/dav/ (edición en directo en /collab/)
   ```

3. Comprueba que pide contraseña y que acepta la tuya. Escribe esta orden y, cuando te la pida, escribe la contraseña
   del servidor:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -u snotes -X PROPFIND -H "Depth: 0" http://localhost:8787/dav/
   ```

   Verás `Enter host password for user 'snotes':`. Escribe la contraseña del servidor (no se ve) y pulsa Intro.

   Si ves `207`, el servidor funciona y tu contraseña es correcta. Si ves `401`, la contraseña no coincide.

## 8. Encontrar la dirección IP y fijarla

La dirección IP de la Raspberry es lo que Snotes necesita para encontrarla.

1. Escribe:

   ```bash
   hostname -I
   ```

2. Verás uno o varios números. El primero, con forma `192.168.x.x` o `10.x.x.x`, es la dirección de la Raspberry en
   tu casa. Por ejemplo, `192.168.1.40`.

Tu router reparte estas direcciones y, a veces, las cambia (tras un corte de luz, por ejemplo). Si cambia, Snotes
dejará de encontrar el servidor en la dirección guardada. Para evitarlo:

1. Entra en la página de tu router desde el navegador (suele ser `http://192.168.1.1`; la contraseña viene en una
   pegatina del router).
2. Busca un apartado con un nombre como «DHCP», «Reserva de direcciones», «IP estática» o «LAN».
3. Reserva la dirección actual para el dispositivo `snotes`.
4. Guarda los cambios.

Cada router es distinto. Si no encuentras la opción, no pasa nada: si un día la dirección cambia, vuelve a pulsar
«Buscar» en Snotes y elige el servidor otra vez.

## 9. Conectar Snotes

Haz esto en el primer dispositivo, el que tenga las notas que quieres conservar. Ese dispositivo tiene que estar
conectado a la misma red que la Raspberry: el mismo wifi de casa, no los datos móviles.

### Paso A: datos del servidor

1. Abre Snotes.
2. Entra en «Ajustes». En el móvil está en la barra de abajo; en el ordenador, en el engranaje de la barra lateral
   (o con Ctrl y la tecla coma).
3. Entra en «Sincronización».
4. En el grupo «Conexiones», busca la fila «Servidor» y pulsa «Configurar» (o «Editar», si ya tenía datos).
5. Se abre el grupo «Servidor». En la fila «Buscar un servidor Snotes en esta red», pulsa «Buscar». Snotes pregunta
   solo a tu red de casa quién es un servidor Snotes; tarda unos dos segundos. En el iPhone, la primera vez te pedirá
   permiso para buscar dispositivos en tu red local: pulsa «Permitir».
6. Aparecerá tu Raspberry con su nombre (`snotes`) y su dirección debajo, por ejemplo `http://192.168.1.40:8787/dav/`.
   Púlsala. La dirección se copia sola en el campo «Dirección».
7. Si en lugar de eso ves «No apareció ningún servidor. Comprueba que esté encendido y en la misma red.», escribe la
   dirección a mano en el campo «Dirección». Tiene esta forma, con la IP de tu Raspberry:

   ```text
   http://192.168.1.40:8787/dav/
   ```

   Escríbela entera: con `http://` al principio, `:8787` y `/dav/` al final. Si no pones `http://`, Snotes supone
   `https://` y no podrá conectar. Si quieres saber por qué no la encontró, mira
   [«Buscar» no encuentra el servidor](problemas.md#buscar-no-encuentra-el-servidor).
8. En «Usuario» tiene que poner `snotes`. Se rellena solo al elegir el servidor de la lista; si escribiste la
   dirección a mano, escríbelo tú.
9. En «Contraseña», escribe la contraseña del servidor que elegiste al instalar. Se guarda solo en este dispositivo.

### Paso B: cifrado de extremo a extremo

Hazlo antes de la primera sincronización. Así nada llega al servidor sin cifrar, ni una sola vez.

1. Baja hasta el grupo «Cifrado de extremo a extremo».
2. En el campo de «Frase de cifrado», escribe una frase larga que recuerdes: varias palabras sin relación entre sí, por
   ejemplo `ventana azul de la abuela en verano`. Al menos 8 caracteres; cuanto más larga, mejor.
3. Pulsa «Guardar». Verás el aviso «Frase guardada en este dispositivo». Guardar una frase activa también el cifrado.
4. Apunta la frase en un lugar seguro, fuera del dispositivo (en papel, o en tu gestor de contraseñas). Si la pierdes,
   lo cifrado no se puede recuperar.

### Paso C: activar la sincronización con el servidor

1. Sube hasta el grupo «Dónde se sincroniza».
2. Activa el interruptor de la fila «Servidor».

   Puedes tener activadas varias conexiones a la vez, por ejemplo «Servidor» y «Google Drive»: cada cambio va a todas,
   y si una falla, las demás siguen al día. Lo explica [el índice de las guías](README.md#varias-conexiones-a-la-vez).
3. En «Cifrado de extremo a extremo», comprueba que «Cifrar antes de enviar» está activado.
4. En el grupo «Estado», pulsa «Sincronizar ahora».
5. Espera. La primera vez puede tardar si tienes muchas notas o archivos grandes. Cuando acabe verás «Última
   sincronización:» seguido de la fecha y la hora.

Para comprobarlo desde la Raspberry:

```bash
sudo ls /var/lib/snotes/Snotes
```

Deberías ver al menos una carpeta `snotes`. Son tus notas, cifradas: aunque abras los archivos, no se pueden leer.

### Paso D: el resto de tus dispositivos

En cada uno de tus otros dispositivos, conectado al wifi de casa, repite los pasos A, B y C. Escribe exactamente la
misma frase de cifrado. Al pulsar «Sincronizar ahora», el dispositivo descarga tus notas.

Si se te olvida escribir la frase antes de sincronizar, verás «Falta la frase de cifrado.». Escríbela y pulsa
«Guardar»: verás «Frase guardada. Sincronizando…» y sigue sola.

En el grupo «Cuándo», «Sincronizar automáticamente» viene activado: Snotes sincroniza poco después de cada cambio, al
abrir la app y cada cierto tiempo. No tienes que hacer nada más.

## 10. Guardar los respaldos en la Raspberry

El servidor no guarda versiones anteriores: si borras una nota y se sincroniza, desaparece también de la Raspberry.
Los respaldos de Snotes te protegen de eso.

1. En Snotes, entra en «Ajustes › Respaldos».
2. Activa «Hacer respaldos».
3. En «Destino», elige «WebDAV, Nextcloud o Raspberry Pi». Usa el servidor que configuraste en «Sincronización ›
   Conexiones».
4. Activa «Cifrar los respaldos».
5. Pulsa «Hacer un respaldo» para hacer el primero ahora.

Los respaldos quedan en la Raspberry, dentro de `/var/lib/snotes/Snotes/backups`. En «Conservar» eliges cuántos se
guardan; los más antiguos se borran al hacer uno nuevo.

## Usuario y contraseña del servidor

El usuario es `snotes`, salvo que lo cambies. Para cambiar el usuario, la contraseña o el nombre que aparece al pulsar
«Buscar»:

1. Entra en la Raspberry por SSH.
2. Abre la configuración con el editor de texto `nano`:

   ```bash
   sudo nano /etc/snotes/server.env
   ```

3. Verás algo así:

   ```text
   SNOTES_DATA=/var/lib/snotes
   SNOTES_PORT=8787
   SNOTES_USER=snotes
   SNOTES_PASSWORD=tu-contraseña-actual
   SNOTES_NAME=snotes
   ```

4. Muévete con las flechas y cambia lo que quieras: `SNOTES_USER` (usuario), `SNOTES_PASSWORD` (contraseña) o
   `SNOTES_NAME` (nombre que se ve al buscar). No pongas espacios alrededor del `=`, ni comillas ni barras invertidas.
   La contraseña, de al menos 12 caracteres: desde la versión 1.2.2, con menos el servidor no arranca.
5. Guarda: pulsa Ctrl y O, y después Intro.
6. Sal del editor: pulsa Ctrl y X.
7. Reinicia el servidor para que lea los cambios:

   ```bash
   sudo systemctl restart snotes
   ```

8. En cada dispositivo, entra en «Ajustes › Sincronización › Conexiones › Servidor › Editar» y escribe el usuario o
   la contraseña nuevos.

Lo que cambies aquí se conserva al [actualizar el servidor](#actualizar-el-servidor).

## Dónde quedan tus datos

Todo lo que guarda el servidor está en `/var/lib/snotes`:

- `/var/lib/snotes/Snotes`: tus notas, carpetas y archivos adjuntos sincronizados.
- `/var/lib/snotes/Snotes/backups`: los respaldos de Snotes, si los mandas aquí.
- `/var/lib/snotes/collab`: las notas que compartes en directo con otras personas, si usas esa función.

No cambies ni borres nada a mano dentro de estas carpetas: Snotes lo interpretaría como cambios y podría borrar notas
en tus dispositivos. Si necesitas liberar espacio, mira [El disco está lleno](problemas.md#el-disco-está-lleno).

Para ver cuánto ocupa:

```bash
sudo du -sh /var/lib/snotes
```

Para ver cuánto espacio queda en la tarjeta o el disco:

```bash
df -h /var/lib/snotes
```

En la columna `Avail` verás el espacio libre.

## Actualizar el servidor

Para actualizar se usa la misma orden que para instalar. Si al pulsar «Buscar» en «Ajustes › Sincronización ›
Conexiones › Servidor» ves junto a tu servidor «· Hay una versión nueva del servidor», toca actualizarlo.

¿Tu servidor está en Windows o en un Mac? Mira la guía [Otro equipo de casa](otro-equipo.md).

1. Entra en la Raspberry por SSH, como en el [paso 4](#4-entrar-en-la-raspberry-por-ssh), con el usuario y la
   contraseña que elegiste en Raspberry Pi Imager.
2. Pega esta orden (la misma que para instalar) dentro de la ventana de SSH, cuando veas la línea
   `tu-usuario@snotes:~ $`, y pulsa Intro. Va en una sola línea:

   ```bash
   cd ~ && curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/snotes-servidor.sh && sudo bash snotes-servidor.sh
   ```

   Para pegar en PowerShell: clic derecho o Ctrl y V. También la tienes en Snotes, con un botón para copiarla: en
   «Ajustes › Sincronización › Conexiones › Servidor», pulsa «Cómo» junto a «Actualizar el servidor» (o junto a
   «Montar un servidor Snotes») y después «Copiar la orden». En el móvil, «Enviar la orden» te la manda por correo o
   mensaje.

   Descarga el instalador de la última versión, que sustituye al que tuvieras, y lo ejecuta. Si algo sale mal (texto
   rojo, una línea que empieza por `curl:` o «El instalador está incompleto o dañado»), mira la lista «Si algo sale
   mal» del [paso 6](#6-instalar-el-servidor-snotes): no se habrá tocado nada.

   Normalmente no te pide contraseña: verás «Se mantiene la contraseña ya configurada.». Al final verás, con el
   número de la versión nueva entre paréntesis:

   ```text
   Snotes Server actualizado y en marcha (1.3.0). Tu configuración y tus datos siguen igual.
   ```

   Si la que tenías es de menos de 12 caracteres, verás «La contraseña que tenías es demasiado corta para esta
   versión. Elige otra y ponla después en Snotes.»: elige una nueva como en el paso 6. Después escríbela en Snotes,
   en cada dispositivo, en «Contraseña» («Ajustes › Sincronización › Conexiones › Servidor › Editar»). En ese caso, al
   final verás:

   ```text
   Snotes Server actualizado y en marcha (1.3.0). Tus datos siguen igual; la contraseña es la nueva.
   ```

   Si no te pidió contraseña, no tienes que repetir nada: se conservan la contraseña, el usuario, el puerto, el nombre
   y cualquier línea que hubieras añadido a `/etc/snotes/server.env` (por ejemplo `SNOTES_BIND`, de la guía para
   usarlo fuera de casa). Tus datos no se tocan y el servidor se reinicia solo con la versión nueva.

3. Comprueba que está al día: en Snotes, en «Ajustes › Sincronización › Conexiones › Servidor», pulsa «Buscar». Si
   junto a tu servidor ya no sale «Hay una versión nueva del servidor», está al día.

Si instalaste el servidor con una versión anterior de esta guía, tendrás una carpeta `snotes-servidor` con los
archivos sueltos. Ya no hace falta: puedes borrarla con `rm -r ~/snotes-servidor`.

Aprovecha para actualizar también el sistema de vez en cuando, con `sudo apt update` y después
`sudo apt full-upgrade -y`, como en el paso 5.

## Copias del disco

Tus notas están en cada uno de tus dispositivos, en la Raspberry y en los respaldos de Snotes. Si además quieres una
copia de la carpeta del servidor:

1. Entra en la Raspberry por SSH.
2. Crea un archivo comprimido con toda la carpeta de datos:

   ```bash
   sudo tar -czf ~/snotes-copia-$(date +%F).tar.gz -C /var/lib snotes
   ```

   Se crea en tu carpeta personal un archivo con la fecha de hoy, por ejemplo `snotes-copia-2026-12-13.tar.gz`.

3. Sal de la Raspberry:

   ```bash
   exit
   ```

4. Desde tu ordenador (en PowerShell o en Terminal, sin estar dentro de la Raspberry), copia ese archivo a la carpeta
   en la que estás. Cambia la fecha por la de tu archivo:

   ```bash
   scp tu-usuario@snotes.local:snotes-copia-2026-12-13.tar.gz .
   ```

   El punto final significa «aquí». Te pedirá la contraseña de tu usuario de la Raspberry.

5. Guarda ese archivo en un disco externo o en otro sitio seguro.

Si usas el cifrado de extremo a extremo, la copia también está cifrada: sin tu frase no sirve de nada, ni a ti ni a
nadie. Sin cifrado, cualquiera que tenga el archivo puede leer tus notas.

Para devolver una copia a la Raspberry (por ejemplo, en una tarjeta nueva, tras instalar el servidor):

1. Copia el archivo a la Raspberry desde tu ordenador:

   ```bash
   scp snotes-copia-2026-12-13.tar.gz tu-usuario@snotes.local:
   ```

   Si al conectar ves `REMOTE HOST IDENTIFICATION HAS CHANGED`, es porque la tarjeta es nueva. Escribe
   `ssh-keygen -R snotes.local`, pulsa Intro y vuelve a escribir la orden. Pasa lo mismo al entrar por SSH, y se
   arregla igual.

2. Entra en la Raspberry por SSH.
3. Para el servidor:

   ```bash
   sudo systemctl stop snotes
   ```

4. Descomprime la copia en su sitio:

   ```bash
   sudo tar -xzf ~/snotes-copia-2026-12-13.tar.gz -C /var/lib
   ```

5. Devuelve la carpeta a su dueño, el usuario `snotes`:

   ```bash
   sudo chown -R snotes:snotes /var/lib/snotes
   ```

6. Arranca el servidor:

   ```bash
   sudo systemctl start snotes
   ```

## Apagar y reiniciar bien

No desenchufes la Raspberry sin más: si se corta la luz mientras escribe en la tarjeta, la tarjeta se puede dañar. El
servidor guarda cada archivo de forma que un corte no deja archivos a medias, pero el sistema entero sí puede sufrir.

Para apagarla:

1. Entra por SSH.
2. Escribe:

   ```bash
   sudo poweroff
   ```

3. Se cortará tu conexión. Espera a que la luz verde deje de parpadear (unos 20 segundos).
4. Ya puedes desenchufarla.

Para reiniciarla:

```bash
sudo reboot
```

Al volver a encenderla, el servidor arranca solo. No tienes que hacer nada.

Si en tu casa hay cortes de luz frecuentes, piensa en un SSD (más resistente que una tarjeta) y en hacer copias del
disco de vez en cuando.

## Tarjeta SD frente a SSD

| | Tarjeta microSD | Disco SSD |
| --- | --- | --- |
| Precio | Más barata | Algo más cara (disco y adaptador) |
| Velocidad | Suficiente para notas | Mucho más rápida, se nota con adjuntos grandes |
| Duración | Se desgasta con el uso; puede fallar en uno o pocos años | Dura muchos años |
| Cortes de luz | Se puede dañar | Aguanta mucho mejor |

Para empezar, una buena tarjeta microSD está bien. Si vas a guardar muchas fotos, audios o PDF, o quieres olvidarte de
la Raspberry durante años, usa un SSD:

- **Raspberry Pi 4**: un SSD SATA en una caja USB 3, conectado a uno de los puertos USB azules.
- **Raspberry Pi 5**: un SSD NVMe con la placa M.2 oficial, o uno USB como en la 4.

Para instalarlo, graba Raspberry Pi OS directamente en el SSD con Raspberry Pi Imager (conectando el SSD a tu
ordenador por USB), igual que harías con la tarjeta. Después conéctalo a la Raspberry sin tarjeta puesta: las Raspberry
Pi 4 y 5 arrancan desde él. En alguna Raspberry Pi 4 muy antigua puede hacer falta actualizar antes su cargador de
arranque.

## Privacidad: qué ve quien tiene acceso a la Raspberry

- **Sin cifrado de extremo a extremo**: quien pueda entrar en la Raspberry, o quien se lleve la tarjeta, puede leer
  todas tus notas y tus archivos. El servidor no cifra el disco.
- **Con cifrado**: solo ve datos ilegibles. Sigue viendo cuántos elementos hay, cuánto ocupan y cuándo cambian.
- **El registro del servidor** anota la dirección IP de cada dispositivo que se conecta y qué ruta pide (números y
  códigos, nunca títulos, contenido ni contraseñas).
- **Por tu red de casa**, sin HTTPS, la contraseña del servidor viaja sin proteger: cualquiera conectado a tu wifi
  podría verla. Con el cifrado de extremo a extremo, el contenido de tus notas sigue protegido aunque alguien vea ese
  tráfico. Si tienes invitados en tu wifi, dales la red de invitados del router.
- **Los intentos de contraseña.** Desde la versión 1.2.2, el servidor frena los intentos fallidos seguidos
  («Demasiados intentos»), pero eso no basta para estar solo ante internet. Usa una contraseña larga y no abras el
  servidor a internet sin protección. Para usarlo fuera de casa, sigue [la guía para usarlo fuera de casa](fuera-de-casa.md).
- **El servidor no se conecta a nada por su cuenta.** Solo responde a tus dispositivos.

## Compartir notas en directo

El servidor Snotes también permite escribir en una nota a la vez con otras personas («Compartir en directo»). Las
notas viajan cifradas con una clave que el servidor nunca recibe. Para compartir con alguien que no está en tu casa,
esa persona tiene que poder llegar a tu servidor: lee [Usar tu servidor fuera de casa](fuera-de-casa.md).

## Desinstalar el servidor

Si un día quieres quitarlo:

1. Entra por SSH.
2. Para el servidor y quita su arranque automático:

   ```bash
   sudo systemctl disable --now snotes
   ```

3. Borra el archivo del servicio:

   ```bash
   sudo rm /etc/systemd/system/snotes.service
   ```

4. Avisa al sistema del cambio:

   ```bash
   sudo systemctl daemon-reload
   ```

5. Borra el programa y la configuración:

   ```bash
   sudo rm -r /opt/snotes /etc/snotes
   ```

6. Borra el instalador, si sigue en tu carpeta personal:

   ```bash
   rm -f ~/snotes-servidor.sh
   ```

7. Solo si estás seguro de que tus notas están en tus dispositivos o en otro sitio, borra los datos. Esto no se puede
   deshacer:

   ```bash
   sudo rm -r /var/lib/snotes
   ```

8. En Snotes, en cada dispositivo, entra en «Ajustes › Sincronización › Conexiones › Servidor › Editar» y pulsa
   «Olvidar este servidor».

## Si algo falla

Mira [Problemas frecuentes](problemas.md). Ahí está qué hacer si «Buscar» no encuentra el servidor, si la contraseña
no funciona, si el disco se llena y mucho más.

---

Desarrollado por MrSecret · © 2026 Secret Studios
