# Snotes Server

Servidor para sincronizar y respaldar Snotes en tu propia red: una Raspberry Pi, un NAS o cualquier equipo con
Python 3.9 o superior. Es un único archivo (`snotes_server.py`), sin dependencias, que habla un subconjunto de
WebDAV. Tus notas se quedan en tu casa, en una carpeta que controlas.

## Qué hace

- Guarda los archivos que envía Snotes (notas, adjuntos, manifiesto de sincronización y respaldos) en una carpeta.
- Pide usuario y contraseña en cada petición (HTTP Basic). Sin contraseña, o con una de menos de 12 caracteres, no
  arranca.
- Frena a quien prueba contraseñas: tras 10 fallos en un minuto, cada fallo tarda más en responder (hasta 5
  segundos), y con 30 responde «Demasiados intentos» hasta que pase el minuto. Cuenta los fallos de todo el servidor,
  no por dirección, porque detrás de un proxy todas las peticiones llegan de la misma.
- Responde a la búsqueda automática de Snotes en la red local (UDP 47820), para que no tengas que escribir la IP.
- Escribe cada archivo de forma atómica: un corte de luz a mitad de una subida no deja archivos a medias.
- Admite HTTPS si le das un certificado (`--cert` y `--key`).
- Desde la versión 1.1, **edición en directo**: varias personas escriben a la vez en una nota compartida y ven los
  cambios de las demás al momento (ver más abajo).

## Instalación en Raspberry Pi OS

Guía paso a paso, desde una Raspberry recién comprada:
[guías de Snotes › Raspberry Pi](https://github.com/MrSecret-Official/Snotes/blob/main/guias/raspberry-pi.md). En resumen, en la Raspberry:

```bash
mkdir -p ~/snotes-servidor && cd ~/snotes-servidor
curl -fsSLO https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/install-pi.sh
sudo bash install-pi.sh
```

El script descarga lo que falte (`snotes_server.py` y `snotes.service`) si no está junto a él, crea el usuario de
sistema `snotes`, instala el servidor en `/opt/snotes`, guarda los datos en `/var/lib/snotes`, te pide una
contraseña (se guarda en `/etc/snotes/server.env`, legible solo por root) y deja el servicio activo al arrancar. Al
terminar muestra la dirección, por ejemplo `http://192.168.1.40:8787/dav/`.

**Para actualizar**, vuelve a descargar los cuatro archivos en la misma carpeta y ejecuta el instalador. No basta
con bajar solo el script: usaría el `snotes_server.py` viejo que ya tienes en la carpeta.

```bash
mkdir -p ~/snotes-servidor && cd ~/snotes-servidor
curl -fsSL --remote-name-all https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor/{snotes_server.py,snotes.service,install-pi.sh,README.md}
sudo bash install-pi.sh
```

Se conservan la contraseña, el usuario, el puerto, el nombre, la carpeta de datos y cualquier otra línea de
`/etc/snotes/server.env`; el servicio se reinicia con la versión nueva. Si la contraseña guardada tiene menos de 12
caracteres, el instalador pide una nueva: escríbela después en Snotes, en cada dispositivo. Para cambiar un valor al
actualizar, pásalo delante, por ejemplo `sudo SNOTES_NAME=salon bash install-pi.sh`.

Comandos útiles:

```bash
sudo systemctl status snotes      # estado
sudo journalctl -u snotes -f      # registro
sudo systemctl restart snotes     # reiniciar tras cambiar /etc/snotes/server.env
```

## Conectar Snotes

En Snotes: **Ajustes › Sincronización › Conexiones › Servidor**.

1. Pulsa **Buscar**: aparecerá el servidor con el nombre del equipo. Si tu red bloquea la búsqueda,
   escribe la dirección a mano (`http://IP:8787/dav/`).
2. Escribe el usuario (`snotes`, salvo que lo cambiaras) y la contraseña.
3. Activa el **cifrado de extremo a extremo** con una frase que solo tú conozcas. Así el servidor guarda tus notas
   cifradas y ni siquiera quien tenga acceso a la Raspberry puede leerlas.

Los respaldos automáticos pueden ir a este mismo servidor (Ajustes › Respaldos › Destino). Snotes puede
sincronizar a la vez con este servidor y con Google Drive (Ajustes › Sincronización › Dónde se sincroniza).

Si el disco se llena, el servidor responde `507` y Snotes avisa de que no queda espacio; no se pierde nada de lo ya
guardado. Cualquier dirección fuera de `/dav/` (y de `/collab/`) responde `404` sin pedir contraseña.

## Edición en directo

Con «Compartir › En directo» en una nota, Snotes crea en este servidor un documento compartido y te da una
invitación para mandar a quien quieras. Quien la abre en su Snotes entra y escribe contigo a la vez, con su cursor y
su nombre.

- **Crear** un documento compartido pide el usuario y la contraseña del servidor. **Unirse** no: basta la
  invitación. Por eso, para compartir con alguien de fuera de tu casa, esa persona tiene que poder llegar al
  servidor (Tailscale o un proxy con HTTPS, ver más abajo).
- **El servidor no puede leer el texto ni los nombres**: llegan cifrados de extremo a extremo, igual que las
  instantáneas, con una clave que nunca sale de los dispositivos. Sí ve las longitudes y posiciones de cada cambio
  (cuánto y en qué parte se escribe), la selección de cada persona, la hora y el ritmo, cuántas personas hay y sus
  direcciones IP.
- **El registro es discreto**: anota crear, unirse, salir, cambiar la invitación, borrar y los errores, sin el id del
  documento. Cada cambio, cursor, instantánea o conexión de eventos que va bien no se anota (solo con el registro en
  modo de depuración): así no queda el ritmo de escritura de nadie y no se gasta la tarjeta SD.
- De la invitación, del token de propietario y de cada sesión guarda solo el SHA-256.
- Se guarda en `collab/<id>/` dentro de la carpeta de datos (`meta.json`, `snapshot.json` y `ops.jsonl`). Esa carpeta
  es del servidor: no aparece por WebDAV ni se puede tocar desde ahí.
- Las sesiones viven en memoria: al reiniciar el servidor se cierran y cada persona vuelve a entrar con su
  invitación; lo escrito no se pierde.
- Quien comparte puede **cambiar la invitación** (la app crea un documento nuevo con otra clave y borra el anterior:
  la invitación de antes deja de valer y todo el mundo sale) o **dejar de
  compartir** (se borra el documento y su registro de cambios; el registro del sistema se conserva).
- Límites: 64 documentos por servidor, 16 personas por documento, cambios de hasta 256 KB, documentos de hasta
  4 000 000 caracteres y 20 cambios por segundo por persona. Una sesión sin conexión durante 60 s se cierra y un
  documento sin nadie durante 30 días se borra (se comprueba al arrancar y al crear o abrir documentos compartidos).
- Detrás de un proxy, los cambios llegan por una conexión abierta (Server-Sent Events): Caddy y `tailscale serve` la
  dejan pasar sin configurar nada; con nginx, `proxy_buffering off` en `/collab/`.

## Otras formas de ejecutarlo

Directamente, en cualquier sistema:

```bash
SNOTES_PASSWORD='una-contraseña-larga' python3 snotes_server.py --data ~/snotes-data
python3 snotes_server.py --help
```

Con Docker:

```bash
docker build -t snotes-server .
docker run -d --name snotes --restart unless-stopped \
  -p 8787:8787 -p 47820:47820/udp \
  -e SNOTES_PASSWORD='una-contraseña-larga' -v snotes-data:/data snotes-server
```

## HTTPS y acceso desde fuera de casa

Sin HTTPS, el tráfico entre Snotes y el servidor viaja sin cifrar por tu red local. Opciones:

- **Tailscale** (recomendado para usarlo fuera de casa sin abrir puertos): instala Tailscale en la Raspberry y en
  tus dispositivos y ejecuta `sudo tailscale serve --bg --https=443 http://127.0.0.1:8787`. Conecta Snotes a
  `https://<nombre-de-la-pi>.<tu-red>.ts.net/dav/`.
- **Caddy** como proxy inverso con certificado automático (necesitas un dominio que apunte a tu casa):

  ```
  notas.tudominio.es {
      reverse_proxy 127.0.0.1:8787
  }
  ```

  En ese caso, arranca el servidor con `SNOTES_BIND=127.0.0.1` para que solo Caddy pueda llegar a él. Escuchando
  solo en el propio equipo, el servidor deja de responder a «Buscar» (no tendría sentido anunciar una dirección que
  nadie más puede abrir). Para apagar la búsqueda en otros casos: `SNOTES_NO_DISCOVERY=1` o `--no-discovery`.
- **Certificado propio**: `--cert cert.pem --key key.pem` (o `SNOTES_CERT` y `SNOTES_KEY`).

No abras el puerto 8787 directamente a Internet sin HTTPS.

## Copias de la carpeta de datos

Todo está en `/var/lib/snotes` (o en la carpeta de `--data`). Para tener una copia más:

```bash
sudo tar -czf snotes-$(date +%F).tar.gz -C /var/lib snotes
```

Si usas el cifrado de extremo a extremo, esa copia también está cifrada: guarda tu frase en un lugar seguro, porque
sin ella no se puede recuperar.

## Lo que no protege

- **Sin HTTPS**, alguien en tu misma red podría ver el tráfico y la contraseña. Usa HTTPS o, como mínimo, el
  cifrado de extremo a extremo de Snotes (protege el contenido, no la contraseña del servidor).
- **Frena los intentos de acceso, pero no los impide del todo**: unos 30 por minuto como mucho. Usa una contraseña
  larga y no lo expongas a Internet sin un proxy delante. Mientras alguien prueba contraseñas, también tus
  dispositivos pueden recibir «Demasiados intentos» durante un minuto; Snotes lo reintenta después.
- **No cifra el disco.** Sin el cifrado de extremo a extremo de Snotes, quien tenga acceso a la tarjeta SD puede
  leer las notas.
- **No guarda versiones.** Si borras algo en Snotes y se sincroniza, se borra también aquí. Para eso están los
  respaldos automáticos de Snotes.
- **Una sola cuenta.** Pensado para una persona o una familia que comparte las mismas notas. La edición en directo
  no da acceso a tus notas sincronizadas: una invitación solo abre su documento compartido.
- **Quien tiene la invitación entra.** Trátala como una contraseña; si se escapa, cámbiala desde Snotes.
- **El cifrado no protege la integridad frente al propio servidor.** Quien lo controle no puede leer las notas
  compartidas, pero sí borrar, repetir o reordenar cambios.
- **Quien se une deja su dirección IP** en el registro y en la memoria del servidor de quien comparte.

---

Secret Studios · Desarrollado por MrSecret

© 2026 Secret Studios
