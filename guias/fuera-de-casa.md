# Usar tu servidor fuera de casa

Si has montado el servidor Snotes en una [Raspberry Pi](raspberry-pi.md) o en [otro equipo](otro-equipo.md), ahora
mismo solo funciona cuando tu dispositivo está conectado al wifi de casa. Esta guía explica por qué y cómo usarlo
también desde la calle, el trabajo o de viaje, de forma segura.

Si tu servidor es un Nextcloud de un proveedor, o usas Google Drive, no necesitas esta guía: ya funcionan desde
cualquier sitio.

## Por qué `http://` solo sirve en casa

La dirección de tu servidor es algo como `http://192.168.1.40:8787/dav/`. Tiene dos problemas fuera de casa:

1. **`192.168.1.40` solo existe dentro de tu casa.** Es una dirección privada que reparte tu router. Desde fuera, nadie
   (ni tú) puede llegar a ella. Por eso, con el móvil en datos, Snotes dice «Sin conexión con el servidor.».
2. **`http://` no cifra nada.** La contraseña del servidor y lo que se envía viajan legibles. En tu casa, el riesgo se
   limita a quien esté en tu wifi; en internet, lo podría ver cualquiera por el camino: el wifi de una cafetería, un
   operador, un atacante.

Por eso Snotes solo acepta `http://` con direcciones de tu red de casa (y de redes privadas como Tailscale). Si
escribes una dirección de internet con `http://`, verás «Fuera de tu red, la dirección debe empezar por https://: con
http:// la contraseña y tus notas viajarían sin proteger.».

## Las opciones, de la más sencilla a la más complicada

| Opción | Dificultad | Hay que tocar el router | Quién más ve tu tráfico | Notas |
| --- | --- | --- | --- | --- |
| **Tailscale** (recomendada) | Fácil | No | Nadie puede leerlo; Tailscale ve qué dispositivos tienes y cuándo se conectan | Gratis para uso personal |
| WireGuard en tu router | Media o difícil | Sí, abrir un puerto UDP | Nadie | Depende de tu router; no funciona si tu operador usa CG-NAT |
| Cloudflare Tunnel | Media | No | Cloudflare puede leer todo lo que no vaya cifrado por Snotes | Necesitas un dominio; límite de tamaño por archivo |
| Proxy con HTTPS (Caddy) | Difícil | Sí, abrir los puertos 80 y 443 | Nadie, pero tu servidor queda a la vista de todo internet | Necesitas un dominio; no funciona con CG-NAT |

Con cualquiera de ellas, activa el cifrado de extremo a extremo de Snotes. Es tu última protección si algo falla.

## Tailscale (la recomendada)

**Qué es.** Tailscale crea una red privada entre tus dispositivos, estén donde estén. Tu móvil, en datos, ve a tu
Raspberry como si estuviera en casa. Todo va cifrado de un dispositivo a otro. No hay que tocar el router ni abrir
puertos, y funciona aunque tu operador use CG-NAT (una técnica habitual que impide abrir puertos).

**Qué ve Tailscale.** La empresa coordina la red: sabe qué dispositivos tienes, sus nombres, sus direcciones y cuándo
se conectan. No puede leer lo que se envía entre ellos. Además, el programa de Tailscale envía a la empresa registros
técnicos de funcionamiento. En la Raspberry se pueden desactivar poniendo `FLAGS="--no-logs-no-support"` en
`/etc/default/tailscaled` (en lugar de la línea `FLAGS=""`) y reiniciando Tailscale con
`sudo systemctl restart tailscaled`, a cambio de no tener soporte.

**Precio.** El plan personal es gratuito.

### En la Raspberry (o el equipo del servidor)

1. Crea una cuenta en `https://tailscale.com`. Puedes entrar con una cuenta de Google, Microsoft, Apple o GitHub.
2. Entra en la Raspberry por SSH (como en la [guía de la Raspberry Pi](raspberry-pi.md#4-entrar-en-la-raspberry-por-ssh)).
3. Instala Tailscale con su instalador oficial:

   ```bash
   curl -fsSL https://tailscale.com/install.sh | sh
   ```

   Tarda uno o dos minutos. Al final verás un mensaje que dice que la instalación ha terminado.

4. Conecta la Raspberry a tu red de Tailscale:

   ```bash
   sudo tailscale up
   ```

5. Verás un enlace parecido a este:

   ```text
   To authenticate, visit:

           https://login.tailscale.com/a/1a2b3c4d5e
   ```

   Ábrelo en el navegador de tu ordenador, entra con tu cuenta de Tailscale y aprueba el dispositivo.
6. Vuelve a la ventana de SSH. Verás `Success.` o volverá a aparecer la línea de siempre.
7. Averigua la dirección de Tailscale de la Raspberry:

   ```bash
   tailscale ip -4
   ```

   Verás una dirección que empieza por `100.`, por ejemplo `100.101.102.103`. Apúntala.

8. Evita que la Raspberry se desconecte sola. De serie, Tailscale pide volver a aprobar cada dispositivo pasados unos
   meses. Para el servidor no conviene:
   1. Entra en `https://login.tailscale.com/admin/machines` desde el navegador.
   2. Busca la Raspberry (`snotes`) en la lista y abre su menú (los tres puntos).
   3. Elige la opción para desactivar la caducidad de la clave (en inglés, «Disable key expiry»).

Si tu servidor está en Windows o en Mac, instala la aplicación de Tailscale desde `https://tailscale.com/download`,
inicia sesión y mira su dirección `100.…` en la propia aplicación.

### En cada uno de tus dispositivos

1. Instala la aplicación de Tailscale: en Android, desde Google Play; en iPhone, desde el App Store; en Windows, desde
   `https://tailscale.com/download`.
2. Ábrela e inicia sesión con la misma cuenta.
3. Actívala. En el móvil te pedirá permiso para crear una conexión VPN: acéptalo.

### Una dirección con HTTPS (recomendado)

Tailscale puede darle a tu servidor una dirección con `https://` y un certificado válido. Es la que te recomendamos
usar en Snotes:

1. En la Raspberry, por SSH:

   ```bash
   sudo tailscale serve --bg --https=443 http://127.0.0.1:8787
   ```

2. Si es la primera vez, te mostrará un enlace para activar HTTPS en tu red de Tailscale. Ábrelo, actívalo y vuelve a
   ejecutar la orden.
3. Verás la dirección, del tipo `https://snotes.nombre-de-tu-red.ts.net/`. Apúntala.

Ten en cuenta que, para emitir el certificado, el nombre del equipo y de tu red de Tailscale quedan apuntados en
registros públicos de certificados. No se ve nada de tus notas, pero el nombre sí.

### En Snotes

1. Entra en «Ajustes › Sincronización».
2. En «Conexiones», en la fila «Servidor», pulsa «Editar».
3. En «Dirección», cambia la IP de casa por la dirección con HTTPS de Tailscale, con `/dav/` al final:

   ```text
   https://snotes.nombre-de-tu-red.ts.net/dav/
   ```

4. Pulsa «Sincronizar ahora» en el grupo «Estado» para comprobarlo. Prueba también con el móvil en datos, sin wifi.

Haz el cambio en todos tus dispositivos. La dirección de Tailscale funciona en casa y fuera, siempre que Tailscale esté
activo en ese dispositivo. «Buscar» no funciona a través de Tailscale: la dirección se escribe a mano.

Snotes también acepta la dirección `http://100.101.102.103:8787/dav/` (o, con «MagicDNS» de Tailscale,
`http://snotes:8787/dav/`), porque reconoce las direcciones `100.…` como red privada. Con `http://` el tráfico va
cifrado por Tailscale solo mientras Tailscale está activo. Ojo: algunos operadores móviles usan también direcciones
`100.…` para su propia red; si un día Tailscale está apagado en el móvil, Snotes intentaría conectar dentro de la red
del operador y la contraseña del servidor viajaría sin proteger. Por eso te recomendamos la dirección con
`https://…ts.net` del apartado anterior: sin Tailscale, simplemente no conecta.

### Compartir en directo con alguien de fuera

Para que otra persona escriba contigo en una nota compartida en directo, su Snotes tiene que llegar a tu servidor.
Con Tailscale puedes compartir solo la Raspberry con esa persona desde el panel de Tailscale (opción de compartir el
dispositivo), sin darle acceso al resto de tus aparatos. Ella necesita su propia cuenta de Tailscale.

## WireGuard

WireGuard es la tecnología de VPN sobre la que está hecho Tailscale, pero montada por ti, sin ninguna empresa en
medio. Es más trabajo y depende de tu router.

Cómo funciona, a grandes rasgos:

1. Un aparato de tu casa hace de servidor WireGuard. Muchos routers lo traen (por ejemplo, algunos FRITZ!Box, los que
   usan OpenWrt o los de GL.iNet). Si el tuyo no, se puede montar en la propia Raspberry.
2. En el router se abre un puerto UDP hacia ese servidor WireGuard (de serie, el `51820`). Este puerto es de bajo
   riesgo: WireGuard no responde a nadie que no tenga una de tus claves.
3. Instalas la aplicación WireGuard en tus dispositivos y les cargas su configuración (normalmente, escaneando un
   código QR).
4. Con WireGuard activado, tus dispositivos están «en casa» aunque estén fuera. En Snotes usas la misma dirección de
   siempre: `http://192.168.1.40:8787/dav/`.

Limitaciones:

- Si tu operador usa **CG-NAT**, no podrás abrir puertos y WireGuard en casa no funcionará. Pregunta a tu operador o
  usa Tailscale.
- Si la IP pública de tu casa cambia, necesitas además un nombre de DNS dinámico (muchos routers lo incluyen).
- Las instrucciones exactas dependen de tu router: busca su manual.

## Cloudflare Tunnel

Cloudflare Tunnel conecta tu servidor con una dirección pública con HTTPS (por ejemplo, `https://notas.tudominio.es`)
sin abrir puertos en el router: un programa de Cloudflare en la Raspberry abre la conexión hacia fuera.

Antes de elegirlo, ten en cuenta:

- **Cloudflare descifra el tráfico** en sus servidores antes de pasártelo. Ve la contraseña del servidor y, si no usas
  el cifrado de Snotes, tus notas. Con Cloudflare, el cifrado de extremo a extremo de Snotes es imprescindible.
- **Necesitas un dominio propio** gestionado en Cloudflare.
- **Límite de tamaño:** en el plan gratuito, cada archivo que se sube no puede pasar de unos 100 MB. Un adjunto más
  grande (un vídeo, un PDF enorme) no se podrá sincronizar.
- Tu servidor queda accesible desde todo internet: cualquiera puede intentar adivinar la contraseña. El servidor
  Snotes frena los intentos fallidos desde la versión 1.2.2, pero no basta: usa una contraseña muy larga.

Pasos, a grandes rasgos:

1. Ten tu dominio dado de alta en Cloudflare.
2. En el panel de Cloudflare, en el apartado Zero Trust, crea un túnel nuevo de tipo `cloudflared`.
3. Cloudflare te dará una orden para instalar `cloudflared` en la Raspberry. Cópiala y ejecútala por SSH.
4. En el túnel, añade un nombre público (por ejemplo `notas.tudominio.es`) que apunte al servicio
   `http://127.0.0.1:8787`.
5. Haz que el servidor Snotes solo escuche dentro de la Raspberry (lo explicamos en
   [Que el servidor solo escuche dentro del equipo](#que-el-servidor-solo-escuche-dentro-del-equipo)).
6. En Snotes, usa la dirección `https://notas.tudominio.es/dav/`.

## Proxy con HTTPS (Caddy)

Caddy es un servidor web que se pone delante del servidor Snotes y le añade HTTPS con un certificado válido, que pide y
renueva solo. Es la opción más expuesta: tu Raspberry queda directamente en internet. Cualquiera puede intentar
adivinar la contraseña; el servidor Snotes frena los intentos fallidos desde la versión 1.2.2, pero no basta: usa una
contraseña muy larga. Tu dominio queda apuntado en registros públicos de certificados.

Necesitas:

- un dominio que apunte a la IP pública de tu casa (si cambia, con DNS dinámico);
- abrir en el router los puertos `80` y `443` hacia la Raspberry;
- que tu operador no use CG-NAT.

Pasos:

1. Instala Caddy en la Raspberry:

   ```bash
   sudo apt install caddy
   ```

2. Abre su configuración:

   ```bash
   sudo nano /etc/caddy/Caddyfile
   ```

3. Borra lo que haya y escribe esto, con tu dominio:

   ```text
   notas.tudominio.es {
       reverse_proxy 127.0.0.1:8787
   }
   ```

4. Guarda con Ctrl y O, Intro, y sal con Ctrl y X.
5. Recarga Caddy:

   ```bash
   sudo systemctl reload caddy
   ```

6. Haz que el servidor Snotes solo escuche dentro de la Raspberry (apartado siguiente). Así, desde fuera solo se
   llega a él a través de Caddy, con HTTPS.
7. En Snotes, usa la dirección `https://notas.tudominio.es/dav/`.

Caddy deja pasar sin configurar nada la conexión que usa «Compartir en directo». Si usas nginx en lugar de Caddy, añade
`proxy_buffering off;` en la ruta `/collab/`.

## Que el servidor solo escuche dentro del equipo

Con Cloudflare Tunnel o con Caddy, el servidor Snotes no debe aceptar conexiones directas desde la red: todo tiene que
pasar por el túnel o por el proxy.

1. Abre la configuración del servidor:

   ```bash
   sudo nano /etc/snotes/server.env
   ```

2. Añade esta línea al final:

   ```text
   SNOTES_BIND=127.0.0.1
   ```

3. Guarda con Ctrl y O, Intro, y sal con Ctrl y X.
4. Reinicia el servidor:

   ```bash
   sudo systemctl restart snotes
   ```

5. Comprueba que ha cambiado:

   ```bash
   sudo journalctl -u snotes -n 5 --no-pager
   ```

   Entre las líneas deberías ver estas dos (cada una lleva delante la fecha y otros datos):

   ```text
   Snotes Server 1.2.1 listo: http://127.0.0.1:8787/dav/ …
   Búsqueda en red local desactivada: solo escucha en este equipo.
   ```

   Si en la primera ves otra dirección en lugar de `127.0.0.1`, revisa que la línea `SNOTES_BIND=127.0.0.1` está bien
   escrita y vuelve a reiniciar el servidor.

Dos avisos:

- Al **actualizar el servidor**, esa línea se conserva: no tienes que volver a añadirla. El instalador lo recuerda al
  terminar, en la línea «Dirección»: «solo en este equipo (SNOTES_BIND=127.0.0.1). En Snotes usa la de tu túnel o
  proxy, con https://.».
- «Buscar» en Snotes deja de encontrar el servidor, porque ya no responde en tu red de casa. Es lo esperado: usa
  siempre la dirección con `https://`.

## Por qué no abrir el puerto 8787 en el router

Puede parecer lo más fácil: abrir el puerto `8787` del router hacia la Raspberry y usar `http://tu-ip-pública:8787`.
No lo hagas:

- **Todo viaja sin cifrar.** Tu contraseña del servidor iría legible por internet en cada sincronización. Y, si no usas
  el cifrado de Snotes, también tus notas.
- **Hay programas que recorren internet sin parar** buscando puertos abiertos. Tu servidor recibiría intentos de
  entrada a los pocos minutos.
- **El servidor Snotes solo frena los intentos de contraseña** (desde la versión 1.2.2). Está pensado para tu red de
  casa, no para estar solo ante internet.
- **Snotes no lo aceptaría:** con una dirección de internet, exige `https://`.

Si quieres usar el servidor fuera, usa Tailscale. Es más sencillo y mucho más seguro.

## Privacidad, en resumen

- Con **Tailscale o WireGuard**, nadie por el camino puede leer tu tráfico. Tailscale sabe qué dispositivos tienes y
  cuándo se conectan.
- Con **Cloudflare Tunnel**, Cloudflare puede leer todo lo que no vaya cifrado por Snotes, incluida la contraseña del
  servidor.
- Con **Caddy**, nadie por el camino lee tu tráfico, pero tu servidor queda a la vista de todo internet y cualquiera
  puede intentar entrar.
- En todos los casos, el **cifrado de extremo a extremo** de Snotes hace que tus notas sean ilegibles para cualquiera
  que no tenga tu frase, incluido quien controle el servidor; siguen a la vista cuántos elementos hay, cuánto ocupan y
  cuándo cambian.

Si algo falla, mira [Problemas frecuentes](problemas.md).

---

Desarrollado por MrSecret · © 2026 Secret Studios
