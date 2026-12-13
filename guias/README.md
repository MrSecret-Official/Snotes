# Guías: tu propio servidor para Snotes

Estas guías te llevan de cero a tener tus notas sincronizadas entre tus dispositivos, guardadas en un sitio que
controlas tú. No hace falta saber de informática: cada paso dice qué escribir, dónde y qué deberías ver.

Snotes funciona perfectamente sin nada de esto. Tus notas viven siempre en tu dispositivo, también sin conexión. Lo que
explican estas guías es opcional: sirve para tener las mismas notas en el móvil y en el ordenador, y para tener una
copia fuera.

## Antes de empezar: cuatro ideas

### Sincronizar

Sincronizar es mantener las mismas notas en varios dispositivos. Cuando cambias una nota en el móvil, Snotes envía el
cambio a un sitio intermedio (tu servidor, tu Nextcloud, tu Google Drive…). Tu ordenador lo recoge de ahí y se pone
al día. Ese sitio intermedio es lo que en Snotes se llama una **conexión**.

Si borras una nota y se sincroniza, se borra también en el resto de dispositivos. Por eso sincronizar no es lo mismo
que tener una copia de seguridad.

### Respaldo

Un respaldo es una foto de todas tus notas en un momento concreto. Si algo sale mal (borras algo sin querer, pierdes
el móvil, se estropea el disco), puedes volver a esa foto. Snotes hace respaldos automáticos en «Ajustes ›
Respaldos», y pueden ir al mismo servidor que usas para sincronizar o a otro sitio.

Lo ideal es tener las dos cosas: sincronización para el día a día y respaldos para los imprevistos.

### Cifrado de extremo a extremo

Sin cifrado, quien gestiona el sitio intermedio puede leer tus notas: Google, la empresa de tu Nextcloud o cualquiera
que tenga acceso a tu Raspberry Pi o a su tarjeta.

Con el **cifrado de extremo a extremo**, Snotes cifra cada nota en tu dispositivo, antes de enviarla, con una clave que
sale de una frase que eliges tú. El servidor solo guarda datos ilegibles. Lo único que sigue a la vista es cuántos
elementos hay, cuánto ocupan y cuándo cambian.

Tres cosas importantes:

- Usa la misma frase en todos tus dispositivos.
- Si pierdes la frase, nadie podrá descifrar lo cifrado, ni tú ni Secret Studios: Snotes no la guarda en ningún otro
  sitio. Apúntala en un lugar seguro.
- Usa una frase larga: una corta se puede adivinar.

Te recomendamos activarlo siempre, también con un servidor en tu casa.

### La red de casa frente a internet

La **red de casa** es la que crea tu router: tu wifi y los cables que salen de él. Los dispositivos conectados a ella
se ven entre sí con direcciones como `192.168.1.40`. Esas direcciones solo existen dentro de tu casa.

**Internet** es todo lo demás. Cuando sales a la calle con el móvil en datos, ya no estás en la red de casa y esas
direcciones dejan de funcionar.

Un servidor en casa, por defecto, solo se puede usar desde casa. Para usarlo fuera necesitas un paso más, que se
explica en [Usar tu servidor fuera de casa](fuera-de-casa.md).

Ten en cuenta también que un servidor en casa pasa por tu red: dentro de ella, sin HTTPS, la contraseña del servidor
viaja sin proteger y cualquiera conectado a tu wifi (un invitado, un aparato comprometido) podría verla. Con el cifrado
de extremo a extremo, el contenido de tus notas sigue protegido aunque alguien vea ese tráfico.

## Qué opción elegir

| Opción | Lo que necesitas | Dificultad | Coste aproximado | Guía |
| --- | --- | --- | --- | --- |
| Google Drive | Una cuenta de Google (en iPhone, de momento, además un cliente propio de Google Cloud) | Muy fácil en Windows y Android | Gratis hasta llenar tus 15 GB de Google | En esta página, más abajo |
| Servidor Snotes en una Raspberry Pi | Una Raspberry Pi, su fuente y una tarjeta o un SSD | Media | Pago único por la Raspberry y sus piezas, más unos pocos euros de luz al año | [Raspberry Pi](raspberry-pi.md) |
| Servidor Snotes en un ordenador de casa | Un ordenador que esté encendido cuando sincronices | Media | Nada si ya lo tienes, más la luz de tenerlo encendido | [Otro equipo](otro-equipo.md) |
| Nextcloud de un proveedor | Una cuenta en un proveedor de Nextcloud | Fácil | Desde gratis (con poco espacio) hasta una cuota mensual | [Nextcloud](nextcloud.md) |
| Nextcloud propio | Un Nextcloud que ya tengas montado | Fácil si ya lo tienes | Nada extra | [Nextcloud](nextcloud.md) |
| NAS (Synology, QNAP) u otro WebDAV | Un NAS o un servidor WebDAV | Fácil o media | Nada si ya lo tienes | [WebDAV](webdav.md) |

Los precios de las Raspberry Pi cambian a menudo: mira el precio actual en una tienda oficial antes de comprar. Una
Raspberry Pi encendida todo el día gasta unos pocos vatios, mucho menos que un ordenador de sobremesa.

Algunas preguntas para decidir:

- **¿Quieres lo más sencillo y te vale con que Google guarde tus notas cifradas?** Google Drive.
- **¿Quieres que tus notas no salgan de tu casa?** Servidor Snotes, en una Raspberry Pi o en un ordenador.
- **¿Ya tienes Nextcloud o un NAS?** Úsalos: no necesitas montar nada más.
- **¿Quieres escribir en una nota a la vez con otra persona («Compartir en directo»)?** Solo funciona con el servidor
  Snotes. Nextcloud, los NAS y Google Drive no lo admiten.
- **¿Quieres sincronizar también cuando estás fuera de casa?** Cualquier opción de servidor en casa necesita, además,
  [la guía para usarlo fuera de casa](fuera-de-casa.md). Google Drive y un Nextcloud de un proveedor funcionan en
  cualquier sitio sin hacer nada más.
- **¿Quieres lo mejor de dos opciones?** Puedes sincronizar a la vez con tu servidor y con Google Drive: lo explica
  [Varias conexiones a la vez](#varias-conexiones-a-la-vez).

## La opción sin servidor: Google Drive

Si no quieres montar nada, Google Drive es lo más rápido. En Windows y en Android basta con iniciar sesión con tu
cuenta de Google, sin crear nada en Google Cloud. Snotes guarda tus notas en una carpeta oculta de la app dentro de
tu Drive, que no aparece entre tus archivos pero ocupa espacio; los respaldos van a la carpeta «Snotes · Respaldos», que
sí ves. Sin cifrado, Google puede leer las dos. Snotes solo puede ver y cambiar lo que crea él mismo en tu Drive, y de
tu cuenta solo guarda el correo, para mostrar cuál está conectada.

Necesitas Snotes 1.0.2 o posterior: lo ves en «Ajustes › Acerca de». Si tienes una anterior, pulsa allí «Buscar
ahora».

1. En Snotes, entra en «Ajustes › Sincronización».
2. En el grupo «Conexiones», en la fila «Google Drive», pulsa «Configurar».
3. Pulsa «Iniciar sesión con Google». En el ordenador se abre tu navegador; en Android, la lista de cuentas de Google
   del teléfono. En Android hace falta una cuenta de Google añadida al teléfono.
4. Elige tu cuenta de Google. Si Google te enseña casillas con lo que pide Snotes, márcalas todas y pulsa el
   botón para seguir («Continuar» o «Permitir»).
5. Si estás en el ordenador, vuelve a Snotes. En los dos casos verás el aviso «Conectado como» seguido de tu correo.
6. En «Cifrado de extremo a extremo», escribe una frase en «Frase de cifrado» y pulsa «Guardar». Apúntala en un lugar
   seguro.
7. En el grupo «Dónde se sincroniza», activa el interruptor de «Google Drive».
8. En el grupo «Estado», pulsa «Sincronizar ahora».

En iPhone y iPad, de momento, Google Drive solo funciona con un cliente propio de Google Cloud («Usar mi propio
cliente de Google Cloud»), que exige crear un proyecto en Google Cloud. Si usas iPhone y no quieres hacerlo, elige
otra opción de esta página.

Puedes quitarle el acceso a Snotes cuando quieras: con «Desconectar» en el grupo «Google Drive» o desde tu cuenta de
Google. Si Drive deja de sincronizar, mira [Google Drive](problemas.md#google-drive) en «Problemas frecuentes».

Privacidad: sin cifrado, Google puede leer tus notas. Activa el cifrado de extremo a extremo.

## Varias conexiones a la vez

En «Ajustes › Sincronización» hay dos grupos que conviene distinguir:

- **«Conexiones»** guarda los datos de cada sitio: la dirección y la contraseña de tu servidor, tu cuenta de Google o
  una carpeta (esta última, solo en el ordenador). Cada fila tiene un botón «Configurar» (o «Editar», si ya tiene
  datos) que abre sus campos. Tener una conexión guardada no hace nada por sí solo.
- **«Dónde se sincroniza»** tiene un interruptor por conexión: «Google Drive», «Servidor» y, en el ordenador, «Carpeta
  del equipo». Snotes sincroniza con las que tengas activadas.

Puedes activar varias a la vez, por ejemplo tu servidor de casa y Google Drive: cada cambio va a todas. Si una falla
(tu servidor está apagado, estás fuera de casa), las demás siguen al día y verás «Sincronizado con avisos» (lo
explica [Problemas frecuentes](problemas.md#sincronizado-con-avisos)). Sin ninguna activada, las notas se quedan solo
en tu dispositivo.

El cifrado vale para todas: si uno de tus sitios ya está cifrado, Snotes cifra lo que envía a todos, porque no se puede
mezclar uno cifrado con otro en claro. Entonces el interruptor «Cifrar antes de enviar» queda fijo y dice «Uno de tus
sitios ya está cifrado: todo se envía cifrado.».

Los respaldos automáticos («Ajustes › Respaldos») usan los datos guardados en «Conexiones», aunque no sincronices con
esa conexión.

## Las guías

1. [Servidor Snotes en una Raspberry Pi](raspberry-pi.md): desde comprar las piezas hasta sincronizar.
2. [Servidor Snotes en otro equipo de casa](otro-equipo.md): Linux, Windows, macOS o Docker.
3. [Conectar con Nextcloud](nextcloud.md): propio o de un proveedor.
4. [Conectar con cualquier WebDAV](webdav.md): Synology, QNAP, rclone, Apache y nginx.
5. [Usar tu servidor fuera de casa](fuera-de-casa.md): Tailscale, WireGuard y HTTPS.
6. [Problemas frecuentes](problemas.md): qué hacer cuando algo no funciona.

## Dónde se consigue el servidor Snotes

El servidor Snotes es un único programa, gratuito, que se publica en el repositorio público
`https://github.com/MrSecret-Official/Snotes`, en la carpeta `servidor/`. Las guías te dicen exactamente qué descargar
y cómo. No envía nada a ningún sitio: solo responde a tus dispositivos.

---

Desarrollado por MrSecret · © 2026 Secret Studios
