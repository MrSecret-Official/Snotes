# Conectar Snotes con cualquier WebDAV

WebDAV es un idioma estándar para guardar y leer archivos en un servidor a través de la red. Lo hablan muchos
aparatos y programas: los NAS de Synology y QNAP, Nextcloud, `rclone`, Apache, nginx y el propio servidor Snotes. Si
ya tienes uno, Snotes puede sincronizar con él sin instalar nada más.

Si no sabes qué es sincronizar o el cifrado de extremo a extremo, mira primero [el índice de las guías](README.md).
Para Nextcloud hay [una guía propia](nextcloud.md).

Lo que no tendrás con un WebDAV cualquiera: «Compartir en directo» (escribir en una nota a la vez con otras personas)
solo funciona con el servidor Snotes. Sincronizar y respaldar funciona igual.

## Qué dirección poner en Snotes

En el campo «Dirección» de Snotes va la dirección de la **carpeta** del servidor WebDAV donde quieres que se guarden
tus notas. Snotes crea dentro una carpeta `Snotes` y lo guarda todo ahí.

Ejemplo: si escribes `http://192.168.1.20:5005/notas/`, tus notas acabarán en la carpeta `notas/Snotes` del servidor.

Reglas:

- Empieza por `http://` o `https://`. Si no escribes ninguno, Snotes supone `https://`.
- `http://` solo se admite con direcciones de tu casa (como `192.168.x.x`, `10.x.x.x` o nombres terminados en
  `.local`). Fuera de casa, Snotes exige `https://`.
- Con `https://`, el certificado tiene que ser válido. Snotes no acepta certificados hechos por ti mismo
  («autofirmados») ni los que vienen de serie en muchos NAS. Lo explicamos más abajo.
- Pon la barra `/` al final.
- Snotes no sigue redirecciones: si el servidor manda a otra dirección, Snotes te avisa y te dice cuál es para que la
  escribas tú.

## Cómo se conecta en Snotes (sirve para todos)

1. En Snotes, entra en «Ajustes › Sincronización».
2. En el grupo «Conexiones», en la fila «Servidor», pulsa «Configurar» (o «Editar»).
3. En «Dirección», escribe la dirección de tu carpeta WebDAV. No uses «Buscar»: solo encuentra el servidor Snotes.
4. En «Usuario» y «Contraseña», escribe los de tu servidor WebDAV.
5. En «Cifrado de extremo a extremo», escribe una frase en el campo de «Frase de cifrado» y pulsa «Guardar». Apúntala
   en un lugar seguro.
6. En «Dónde se sincroniza», activa el interruptor de «Servidor».
7. Comprueba que «Cifrar antes de enviar» está activado.
8. En el grupo «Estado», pulsa «Sincronizar ahora». Al terminar verás «Última sincronización:» con la fecha.

En tus otros dispositivos, repite los mismos pasos con la misma frase.

## NAS Synology

En Synology, WebDAV se activa con el paquete «WebDAV Server». Los nombres de los menús pueden variar un poco según la
versión de DSM.

### Activar WebDAV

1. Entra en tu Synology desde el navegador (DSM).
2. Abre el «Centro de paquetes».
3. Busca «WebDAV Server» e instálalo.
4. Ábrelo desde el menú principal.
5. Activa WebDAV por HTTP. El puerto de serie es `5005`.
6. Si vas a usar HTTPS, actívalo también. El puerto de serie es `5006`.
7. Aplica los cambios.

### Preparar una carpeta y un usuario

1. Abre el «Panel de control».
2. Entra en «Carpeta compartida» y crea una carpeta nueva, por ejemplo `notas`.
3. Entra en «Usuario y grupo». Puedes usar tu usuario o, mejor, crear uno solo para Snotes, por ejemplo `snotes`.
4. Da a ese usuario permiso de lectura y escritura en la carpeta `notas`.
5. En los permisos de aplicaciones de ese usuario, comprueba que tiene permitido WebDAV.

### La dirección para Snotes

Dentro de casa, por HTTP:

```text
http://192.168.1.20:5005/notas/
```

Cambia `192.168.1.20` por la IP de tu Synology (la ves en el «Panel de control», en el apartado de red, o en la lista
de dispositivos de tu router).

Por HTTPS, la dirección sería `https://…:5006/notas/`, pero **solo funcionará si tu Synology tiene un certificado
válido** para el nombre que escribes. El certificado de serie del Synology no lo es, y Snotes mostrará «No se pudo
establecer una conexión segura (certificado no válido).». Para tener uno válido, DSM permite pedir un certificado de
Let's Encrypt para un nombre de dominio (también para uno gratuito de Synology). Para usarlo fuera de casa, lo más
sencillo es [Tailscale](fuera-de-casa.md): Synology lo tiene en el Centro de paquetes.

## NAS QNAP

En QNAP, WebDAV se activa desde el panel de control de QTS. Los nombres pueden variar según la versión.

1. Entra en tu QNAP desde el navegador.
2. Abre el «Panel de control».
3. Entra en los servicios de red y archivos y, dentro, en «WebDAV».
4. Activa WebDAV.
5. Elige cómo se dan los permisos. Lo más sencillo es usar los permisos de las carpetas compartidas.
6. Fíjate en los puertos que indica esa misma pantalla para HTTP y HTTPS y apúntalos.
7. Aplica los cambios.
8. Crea una carpeta compartida para Snotes (por ejemplo `notas`) y da permiso de lectura y escritura a tu usuario.

La dirección para Snotes tiene esta forma, con la IP de tu QNAP y el puerto HTTP que apuntaste:

```text
http://192.168.1.21:PUERTO/notas/
```

Con HTTPS pasa lo mismo que en Synology: el certificado de serie no sirve; necesitas uno válido (QNAP permite pedir uno
de Let's Encrypt) o usar [Tailscale](fuera-de-casa.md).

## rclone serve webdav

[rclone](https://rclone.org) es un programa gratuito que puede servir cualquier carpeta de tu ordenador por WebDAV
con una sola orden. Es útil para probar, o si ya lo usas.

1. Instala rclone siguiendo las instrucciones de su web.
2. Crea un archivo de contraseñas con un usuario. Necesitas el programa `htpasswd` (en Debian y Ubuntu, paquete
   `apache2-utils`):

   ```bash
   htpasswd -c -B ~/snotes-webdav.htpasswd ana
   ```

   Te pedirá la contraseña dos veces.

3. Sirve la carpeta (cambia la ruta por la tuya):

   ```bash
   rclone serve webdav ~/NotasSnotes --addr :8080 --htpasswd ~/snotes-webdav.htpasswd
   ```

   Verás una línea que dice que está sirviendo WebDAV en el puerto `8080`. Mientras la ventana esté abierta,
   funciona; Ctrl y C lo para.

4. En Snotes, la dirección es:

   ```text
   http://192.168.1.50:8080/
   ```

   con la IP del ordenador donde corre rclone. Usuario y contraseña: los del paso 2.

rclone también puede servir por HTTPS con `--cert` y `--key`, con un certificado válido. Para dejarlo arrancando solo,
la documentación de rclone explica cómo hacerlo como servicio.

## Apache o nginx

Si ya tienes un servidor web propio con un dominio y HTTPS, puedes añadirle una carpeta WebDAV. Esto es para personas
que ya saben administrar su servidor; aquí solo va lo esencial.

### Apache

1. Activa los módulos de WebDAV y de autenticación (en Debian y Ubuntu):

   ```bash
   sudo a2enmod dav dav_fs auth_basic
   ```

2. Crea la carpeta y dásela al usuario de Apache:

   ```bash
   sudo install -d -o www-data -g www-data -m 0750 /srv/snotes-dav
   ```

3. Crea el usuario y su contraseña:

   ```bash
   sudo htpasswd -c -B /etc/apache2/snotes.htpasswd ana
   ```

4. Añade esto a la configuración del sitio con HTTPS (dentro de su `<VirtualHost *:443>`):

   ```apache
   Alias /snotes /srv/snotes-dav
   <Directory /srv/snotes-dav>
       DAV On
       AuthType Basic
       AuthName "Snotes"
       AuthUserFile /etc/apache2/snotes.htpasswd
       Require valid-user
       Options None
       AllowOverride None
   </Directory>
   ```

5. Comprueba la configuración y recarga Apache:

   ```bash
   sudo apachectl configtest && sudo systemctl reload apache2
   ```

   Debe decir `Syntax OK`.

6. En Snotes, la dirección es `https://tu-dominio.es/snotes/`.

### nginx

El WebDAV que trae nginx de serie no responde a todas las peticiones que usa Snotes (le faltan `PROPFIND` y
`OPTIONS`). Necesitas además el módulo `dav-ext` (en Debian y Ubuntu, paquete `libnginx-mod-http-dav-ext`).

1. Instala el módulo y la herramienta de contraseñas:

   ```bash
   sudo apt install libnginx-mod-http-dav-ext apache2-utils
   ```

2. Crea la carpeta y dásela al usuario de nginx:

   ```bash
   sudo install -d -o www-data -g www-data -m 0750 /srv/webdav/snotes
   ```

3. Crea el usuario y su contraseña:

   ```bash
   sudo htpasswd -c -B /etc/nginx/snotes.htpasswd ana
   ```

4. Añade esto dentro del bloque `server` con HTTPS:

   ```nginx
   location /snotes/ {
       root /srv/webdav;
       dav_methods PUT DELETE MKCOL COPY MOVE;
       dav_ext_methods PROPFIND OPTIONS;
       create_full_put_path on;
       client_max_body_size 2g;
       auth_basic "Snotes";
       auth_basic_user_file /etc/nginx/snotes.htpasswd;
   }
   ```

   `client_max_body_size` es el tamaño máximo de cada archivo adjunto que se puede subir.

5. Comprueba la configuración y recarga nginx:

   ```bash
   sudo nginx -t && sudo systemctl reload nginx
   ```

   Debe decir que la sintaxis es correcta.

6. En Snotes, la dirección es `https://tu-dominio.es/snotes/`.

En los dos casos, si el servidor está en internet, usa una contraseña larga y, si puedes, limita los intentos de acceso
(por ejemplo, con fail2ban).

## Privacidad

- **Sin cifrado de extremo a extremo**: quien administra el servidor WebDAV o el NAS puede leer tus notas y archivos.
- **Con el cifrado de Snotes**: solo ve datos ilegibles, cuántos elementos hay, cuánto ocupan y cuándo cambian, además
  de la dirección IP desde la que te conectas.
- **Con `http://` dentro de casa**, la contraseña del servidor viaja sin proteger por tu red: cualquiera conectado a
  tu wifi podría verla. El cifrado de Snotes protege el contenido de las notas, no esa contraseña. Por eso conviene
  usar un usuario solo para Snotes, que no abra nada más de tu NAS.
- **Las papeleras y versiones del NAS** (por ejemplo, la papelera de reciclaje de las carpetas compartidas o las
  instantáneas) pueden guardar copias antiguas. Si activas el cifrado cuando ya tenías notas sin cifrar en el
  servidor, esas copias antiguas siguen sin cifrar hasta que las borres.

## Cuidado con la carpeta Snotes

No muevas, renombres ni edites nada dentro de la carpeta `Snotes` del servidor. Snotes lo interpretaría como cambios
y podría borrar notas en tus dispositivos.

Si algo falla, mira [Problemas frecuentes](problemas.md).

---

Desarrollado por MrSecret · © 2026 Secret Studios
