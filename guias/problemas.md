# Problemas frecuentes

Aquí están los problemas más habituales al conectar Snotes con tu servidor, con lo que verás en pantalla y qué hacer.
Los mensajes de Snotes aparecen en «Ajustes › Sincronización», en el grupo «Estado», y a veces también en un aviso
abajo de la pantalla.

Si sincronizas con varias conexiones a la vez, cada mensaje empieza por el nombre de la conexión que falla, por
ejemplo «Servidor: Sin conexión con el servidor.». Las demás siguen sincronizando con normalidad (mira
[«Sincronizado con avisos»](#sincronizado-con-avisos)).

Antes de nada, recuerda: **tus notas están siempre en tu dispositivo.** Un fallo de sincronización no borra nada; solo
retrasa que los cambios lleguen a los demás.

## Índice

- [«Sincronizado con avisos»](#sincronizado-con-avisos)
- [«Buscar» no encuentra el servidor](#buscar-no-encuentra-el-servidor)
- [Sin conexión con el servidor](#sin-conexión-con-el-servidor)
- [El móvil está en datos y no en el wifi](#el-móvil-está-en-datos-y-no-en-el-wifi)
- [Contraseña incorrecta o acceso denegado](#contraseña-incorrecta-o-acceso-denegado)
- [«Demasiados intentos»](#demasiados-intentos)
- [«…no existe.»](#no-existe)
- [Certificado no válido](#certificado-no-válido)
- [«Fuera de tu red, la dirección debe empezar por https://»](#fuera-de-tu-red-la-dirección-debe-empezar-por-https)
- [«El servidor redirige a otra dirección»](#el-servidor-redirige-a-otra-dirección)
- [El firewall de Windows](#el-firewall-de-windows)
- [El iPhone no encuentra el servidor](#el-iphone-no-encuentra-el-servidor)
- [Google Drive](#google-drive)
- [La frase de cifrado](#la-frase-de-cifrado)
- [«Hay datos sin cifrar en un espacio cifrado»](#hay-datos-sin-cifrar-en-un-espacio-cifrado)
- [Otros avisos del cifrado](#otros-avisos-del-cifrado)
- [El disco está lleno](#el-disco-está-lleno)
- [El servidor no se descarga](#el-servidor-no-se-descarga)
- [El servidor no arranca](#el-servidor-no-arranca)
- [Los respaldos no se hacen](#los-respaldos-no-se-hacen)
- [Cómo ver el registro del servidor](#cómo-ver-el-registro-del-servidor)

## «Sincronizado con avisos»

Lo que ves: al pie de la barra lateral, «Sincronizado con avisos» y la fecha. En el móvil, esa barra es el panel
«Colecciones»: ábrelo con «Colecciones», el primer botón de la barra de abajo, o con el botón de las tres rayas de
arriba a la izquierda, y mira al final del panel. En «Ajustes › Sincronización», el grupo «Estado» dice «Última
sincronización:» con la fecha y la hora y, debajo, en ámbar, un aviso como este:

```text
Servidor: Sin conexión con el servidor. Los demás sitios están al día; se volverá a intentar en la próxima sincronización.
```

Sincronizas con varios sitios a la vez y uno ha fallado; los demás sí se han sincronizado. No se ha perdido nada: lo
que no llegó a ese sitio se enviará en la próxima sincronización.

1. Lee el motivo, lo que va entre el nombre del sitio y «Los demás sitios están al día», y búscalo en esta página. Por
   ejemplo, «Sin conexión con el servidor.» se explica en [Sin conexión con el servidor](#sin-conexión-con-el-servidor).
2. Si es algo pasajero (estás fuera de casa, el servidor estaba apagado), no tienes que hacer nada: Snotes lo vuelve a
   intentar solo.

Si fallan todos los sitios, el grupo «Estado» dice «No se pudo sincronizar.» y debajo el motivo.

«Sincronizado con avisos» también aparece cuando todo se ha sincronizado pero algo del destino no se ha tenido en
cuenta, por ejemplo un elemento sin cifrar en un espacio cifrado. Lo explica
[Otros avisos del cifrado](#otros-avisos-del-cifrado).

## «Buscar» no encuentra el servidor

Lo que ves: tras pulsar «Buscar», «No apareció ningún servidor. Comprueba que esté encendido y en la misma red.».

«Buscar» envía una pregunta a tu red de casa y espera unos dos segundos a que el servidor conteste. Comprueba, en este
orden:

1. **El servidor está encendido y en marcha.** En la Raspberry, por SSH:

   ```bash
   sudo systemctl status snotes
   ```

   Debe decir `active (running)`. Si no, mira [El servidor no arranca](#el-servidor-no-arranca).

   En Windows, con la vía rápida: comprueba que tu sesión de Windows está iniciada y mira el registro, como en
   [Cómo ver el registro del servidor](#cómo-ver-el-registro-del-servidor); si está en marcha, verás
   `listo: http://…:8787/dav/`.

2. **Tu dispositivo está en el mismo wifi que el servidor.** No en datos móviles, no en la red de invitados del
   router, no en un repetidor que crea una red aparte. Muchos routers tienen dos redes (2,4 GHz y 5 GHz): normalmente
   son la misma red, pero en algunos no.
3. **No tienes una VPN activada en el dispositivo.** Algunas VPN impiden ver los aparatos de casa. Desactívala un
   momento y vuelve a buscar. (Tailscale no molesta, pero tampoco permite «Buscar»: con Tailscale la dirección se
   escribe a mano.)
4. **Tu router no aísla los dispositivos.** Algunos routers, sobre todo en redes de invitados, tienen una opción de
   «aislamiento de clientes» o «aislamiento de AP» que impide que los aparatos se vean entre sí. Si está activada en
   tu red principal, desactívala.
5. **El cortafuegos del servidor deja pasar la pregunta.** El servidor responde por el puerto UDP `47820`. En Windows,
   mira [El firewall de Windows](#el-firewall-de-windows); en Linux, la guía de
   [otro equipo](otro-equipo.md#si-tienes-el-cortafuegos-activado).
6. **El servidor corre en Docker con puertos redirigidos.** En ese caso «Buscar» normalmente no lo encuentra: escribe
   la dirección a mano.

Si nada de eso funciona, no pasa nada: «Buscar» solo sirve para no tener que escribir la dirección. Escríbela a mano en
«Dirección», con la IP del servidor:

```text
http://192.168.1.40:8787/dav/
```

Para saber la IP de una Raspberry, entra por SSH y escribe `hostname -I`; o mírala en la lista de dispositivos de la
página de tu router.

## Sin conexión con el servidor

Lo que ves: «Sin conexión con el servidor.» o «El servidor no responde. Prueba de nuevo más tarde.».

Snotes no consigue hablar con el servidor. Comprueba:

1. **Que el servidor está encendido** y el servicio en marcha (ver el punto 1 del apartado anterior).
2. **Que estás en casa**, o que tienes Tailscale activado si usas su dirección. Mira
   [El móvil está en datos y no en el wifi](#el-móvil-está-en-datos-y-no-en-el-wifi).
3. **Que la IP no ha cambiado.** Si el router le dio otra dirección al servidor (pasa tras cortes de luz), pulsa
   «Buscar» y elige el servidor otra vez, o escribe la IP nueva. Para que no vuelva a pasar, reserva la IP en el router
   (lo explica la [guía de la Raspberry Pi](raspberry-pi.md#8-encontrar-la-dirección-ip-y-fijarla)).
4. **Que la dirección está bien escrita**: `http://`, la IP, `:8787` y `/dav/` al final.
5. **Que el ordenador del servidor no está suspendido**, si no es una Raspberry. Si lo instalaste en Windows con la
   [vía rápida](otro-equipo.md#windows-la-vía-rápida), además tiene que estar con tu sesión de Windows iniciada (vale
   con la pantalla bloqueada): tras un reinicio, por ejemplo por una actualización de Windows, el servidor no vuelve
   hasta que inicias sesión.

Snotes reintenta solo varias veces antes de mostrar el error, y vuelve a probar en la siguiente sincronización
automática. Si el servidor estaba apagado un rato, en cuanto vuelva se pondrá al día sin que hagas nada.

## El móvil está en datos y no en el wifi

Con datos móviles, tu móvil está en internet, no en tu casa. La dirección `192.168.…` de tu servidor no existe ahí, y
verás «Sin conexión con el servidor.».

- Si estás en casa, comprueba que el wifi está activado y conectado. Algunos móviles se pasan solos a datos cuando el
  wifi va lento o «no tiene internet»: en los ajustes de wifi del móvil, desactiva el cambio automático a datos
  móviles o marca tu red para que se use siempre.
- Si estás fuera de casa, es lo normal: tus cambios se guardan en el móvil y se enviarán cuando vuelvas a casa. Para
  sincronizar también fuera, sigue [Usar tu servidor fuera de casa](fuera-de-casa.md).

Un detalle de privacidad: si pulsas «Buscar» con datos móviles, la pregunta de Snotes puede llegar a la red de tu
operador. No lleva ningún dato tuyo, solo la pregunta «¿hay un servidor Snotes?».

## Contraseña incorrecta o acceso denegado

Lo que ves: un mensaje que termina en «acceso denegado. Revisa el usuario, la contraseña o vuelve a conectar.».

1. **Revisa el usuario.** En el servidor Snotes es `snotes`, salvo que lo cambiaras. Distingue mayúsculas y
   minúsculas: `Snotes` no vale.
2. **Vuelve a escribir la contraseña.** En «Ajustes › Sincronización › Conexiones», pulsa «Editar» en «Servidor»,
   borra el campo «Contraseña» y escríbela otra vez despacio. Cuidado con el corrector del móvil, que a veces pone la
   primera letra en mayúscula o añade un espacio.
3. **Comprueba la contraseña en el servidor.** En la Raspberry:

   ```bash
   sudo grep SNOTES_PASSWORD /etc/snotes/server.env
   ```

   Verás `SNOTES_PASSWORD=` seguido de la contraseña. Para cambiarla, mira
   [Usuario y contraseña del servidor](raspberry-pi.md#usuario-y-contraseña-del-servidor).
4. **Con Nextcloud y doble verificación**, tu contraseña normal no sirve: crea una contraseña de aplicación (lo explica
   [la guía de Nextcloud](nextcloud.md#2-crear-una-contraseña-de-aplicación)).
5. **Con Google Drive** no hay usuario ni contraseña que escribir en Snotes: si el mensaje habla de Google Drive, mira
   [Google Drive](#google-drive).

## «Demasiados intentos»

Lo que ves: un mensaje que termina en «el servidor está ocupado o falló (429). Se reintentará.». En el registro del
servidor aparece `429` y, si lo pruebas desde el navegador o con `curl`, «Demasiados intentos. Espera un minuto.».

Desde la versión 1.2.2, el servidor Snotes deja de atender un rato cuando recibe varias contraseñas incorrectas
seguidas, para que nadie pueda probar contraseñas sin parar.

1. Espera un minuto antes de volver a probar.
2. Corrige la contraseña, como en [Contraseña incorrecta o acceso denegado](#contraseña-incorrecta-o-acceso-denegado).
3. Si has cambiado la contraseña del servidor, escríbela también en tus otros dispositivos: uno que siga con la
   antigua provoca este aviso cada vez que intenta sincronizar.

## «…no existe.»

Lo que ves: un mensaje que termina en «no existe.», por ejemplo «Conectar con el servidor: no existe.».

El servidor contesta, pero en esa dirección no hay nada. Revisa que la dirección termina en `/dav/`, así:
`http://192.168.1.40:8787/dav/`. En «Ajustes › Sincronización › Conexiones», pulsa «Editar» en «Servidor» y corrige el
campo «Dirección».

Con Nextcloud o un NAS, comprueba que copiaste la dirección WebDAV completa, tal como explica su guía.

## Certificado no válido

Lo que ves: «No se pudo establecer una conexión segura (certificado no válido).».

Snotes ha intentado conectar con `https://` y el certificado del servidor no es de fiar. Causas habituales:

- **Escribiste la dirección sin `http://`.** Si no pones nada, Snotes supone `https://`, y el servidor Snotes de casa
  habla `http://`. Escribe la dirección completa: `http://192.168.1.40:8787/dav/`.
- **El certificado es «autofirmado»** (hecho por ti mismo o el que trae de serie un NAS). Snotes no los acepta. Dentro
  de casa, usa `http://` con la IP; para fuera de casa, usa [Tailscale](fuera-de-casa.md#tailscale-la-recomendada) o
  un certificado de Let's Encrypt.
- **Usas la IP con un certificado hecho para un nombre.** Si el certificado es para `notas.tudominio.es`, escribe ese
  nombre, no la IP.
- **El certificado ha caducado.** Renuévalo en el servidor (Caddy, Tailscale y Let's Encrypt lo hacen solos si están
  bien configurados).
- **La fecha y la hora del dispositivo están mal.** Un reloj desajustado hace que los certificados parezcan caducados.
  Activa la hora automática.

## «Fuera de tu red, la dirección debe empezar por https://»

Lo que ves: «Fuera de tu red, la dirección debe empezar por https://: con http:// la contraseña y tus notas viajarían
sin proteger.».

Has escrito una dirección de internet (un dominio o una IP pública) con `http://`. Snotes no lo permite, para que tu
contraseña y tus notas no viajen legibles por internet.

- Si el servidor está en tu casa, usa su IP de casa (`192.168.…`) o, para usarlo fuera, la dirección
  `https://…ts.net` de [Tailscale](fuera-de-casa.md#tailscale-la-recomendada).
- Si el servidor está en internet, ponle HTTPS y escribe `https://`. Mira [Usar tu servidor fuera de casa](fuera-de-casa.md).

## «El servidor redirige a otra dirección»

Lo que ves: un mensaje con «el servidor redirige a otra dirección», a veces con la dirección entre paréntesis, y
«Escribe esa dirección en los ajustes si es la tuya.».

El servidor ha contestado «busca en otra dirección». Snotes no la sigue por su cuenta, para que tu contraseña no acabe
en un sitio que no has elegido. Casi siempre es porque:

- falta la barra `/` final;
- escribiste `http://` y el servidor quiere `https://`.

Si la dirección entre paréntesis es la de tu servidor, escríbela tal cual en «Dirección».

## El firewall de Windows

Hay dos casos.

### Snotes en Windows no encuentra el servidor

1. Comprueba que tu red está marcada como **privada**: «Configuración › Red e Internet», entra en tu conexión y, en el
   tipo de perfil de red, elige «Red privada».
2. Si Windows te preguntó alguna vez si Snotes podía comunicarse por la red y dijiste que no, permítelo: pulsa la
   tecla de Windows, escribe `Permitir una aplicación a través del Firewall de Windows`, abre esa opción, pulsa el
   botón para cambiar la configuración y marca Snotes en la columna de redes privadas.

### El servidor corre en Windows y nadie lo ve

1. Comprueba que la red de ese ordenador es **privada** (como arriba).
2. Si lo instalaste con la [vía rápida](otro-equipo.md#windows-la-vía-rápida), vuelve a pegar su orden y pulsa «Sí»
   cuando Windows pregunte; si lo hiciste a mano, abre los dos puertos del servidor como en
   [Abrir los puertos en el cortafuegos de Windows](otro-equipo.md#abrir-los-puertos-en-el-cortafuegos-de-windows).
   Si no te pregunta nada, el cortafuegos ya estaba bien: sigue con el paso 3.
3. Desde otro dispositivo, abre el navegador y entra en `http://IP-del-ordenador:8787/dav/`. Si te pide usuario y
   contraseña, el puerto está abierto. Tras escribirlos, verás «Es una carpeta.»: es lo normal, el servidor no está
   pensado para el navegador.

Si tienes otro antivirus con cortafuegos propio, también tendrás que permitir los puertos `8787` (TCP) y `47820` (UDP)
en él.

## El iPhone no encuentra el servidor

iPhone y iPad piden permiso antes de dejar a una app hablar con los aparatos de tu casa.

1. Abre «Ajustes» del iPhone.
2. Entra en «Privacidad y seguridad».
3. Entra en «Red local».
4. Activa Snotes.

Si «Buscar» sigue sin encontrar nada en el iPhone, escribe la dirección a mano: la sincronización funciona igual.

## Google Drive

Con Google Drive no hay servidor ni contraseña en Snotes: Snotes entra en tu Drive con el permiso que le diste al
iniciar sesión con Google. Casi todo se arregla volviendo a iniciar sesión. Tus notas siguen en tu dispositivo y en
Drive mientras tanto.

### «Hay que volver a conectar» o «Vuelve a iniciar sesión con Google para seguir usando Drive.»

Lo que ves: al pie de la barra lateral, «Hay que volver a conectar». En «Ajustes › Sincronización», el grupo «Estado»
dice «Sincronización en pausa.» y debajo el motivo, por ejemplo «Vuelve a iniciar sesión con Google para seguir usando
Drive.» o «Google ha cerrado la sesión de Snotes. Vuelve a conectar tu cuenta.».

Google ha dejado de aceptar el permiso de Snotes: por ejemplo, porque cambiaste la contraseña de tu cuenta de Google o
quitaste el acceso de Snotes desde tu cuenta.

1. Entra en «Ajustes › Sincronización». Si pulsas «Hay que volver a conectar» en la barra lateral, Snotes te lleva
   ahí directamente.
2. Baja hasta el grupo «Google Drive», que ya está abierto. Si no lo ves, en «Conexiones», fila «Google Drive», pulsa
   «Editar».
3. En el grupo «Google Drive» verás «Hay que volver a iniciar sesión» y tu correo. Pulsa «Iniciar sesión con Google».
4. Elige la misma cuenta de antes. Si Google te enseña casillas con lo que pide Snotes, márcalas todas y pulsa el
   botón para seguir («Continuar» o «Permitir»).
5. Verás «Conectado como» seguido de tu correo, y Snotes vuelve a sincronizar solo.

### «Google no le dio a Snotes todos los permisos…»

Lo que ves: «Google no le dio a Snotes todos los permisos. Pulsa otra vez «Iniciar sesión con Google» y marca todas
las casillas.».

Al iniciar sesión, Google te enseñó casillas con lo que pide Snotes y alguna se quedó sin marcar. Sin ellas, Snotes no
puede guardar tus notas en Drive.

1. En «Ajustes › Sincronización», baja hasta el grupo «Google Drive». Si no está abierto, pulsa «Configurar» en la
   fila «Google Drive» de «Conexiones».
2. Pulsa otra vez «Iniciar sesión con Google».
3. Cuando Google te enseñe las casillas, márcalas todas y pulsa el botón para seguir («Continuar» o «Permitir»).

Snotes solo puede ver y cambiar lo que crea él mismo en tu Drive, no el resto de tus archivos.

### «Google Drive no deja entrar a Snotes. Vuelve a iniciar sesión con Google.»

Google ha rechazado el permiso de Snotes. Vuelve a iniciar sesión como en
[el primer apartado](#hay-que-volver-a-conectar-o-vuelve-a-iniciar-sesión-con-google-para-seguir-usando-drive),
marcando todas las casillas. Si sigue pasando:

- **Con una cuenta del trabajo o del centro de estudios**, puede que quien la administra no deje usar apps como
  Snotes. Prueba con una cuenta personal.
- **Con tu propio cliente de Google Cloud** («Usar mi propio cliente de Google Cloud»), comprueba que la API de Drive
  está activada en tu proyecto.

### Sin espacio en Google Drive

Lo que ves: un mensaje que termina en «no queda espacio en el almacenamiento remoto.», por ejemplo «Subir a Google
Drive: no queda espacio en el almacenamiento remoto.».

Tu almacenamiento de Google está lleno. Ese espacio lo comparten Drive, Gmail y Google Fotos, y la carpeta oculta de
Snotes también cuenta, aunque no la veas.

1. Libera espacio: borra en Drive archivos que no necesites y vacía la papelera de Drive, que también ocupa.
2. Si guardas los respaldos en Drive, en Snotes entra en «Ajustes › Respaldos» y baja el número de «Conservar». Al
   hacer el siguiente respaldo, se borran los más antiguos.
3. Si no te basta, amplía tu almacenamiento de Google.
4. Pulsa «Sincronizar ahora».

### «Google no concedió acceso permanente…»

Lo que ves, al pulsar «Iniciar sesión con Google» (o «Conectar con Google», con tu propio cliente): «No se pudo
conectar con Google. Google no concedió acceso permanente. Quita el permiso de Snotes en tu cuenta de Google y vuelve a
conectar.».

Google recuerda un permiso antiguo de Snotes y no le ha dado uno nuevo. Hay que quitar el antiguo:

1. En el navegador, entra en `https://myaccount.google.com/permissions` con la misma cuenta de Google.
2. Busca Snotes en la lista y pulsa sobre él.
3. Quítale el acceso.
4. En Snotes, en «Ajustes › Sincronización › Conexiones», en la fila «Google Drive», pulsa «Configurar» (o «Editar»)
   y después otra vez «Iniciar sesión con Google». Marca todas las casillas que te enseñe Google.

## La frase de cifrado

### «Este espacio está cifrado. Escribe la frase de cifrado para continuar.» o «Falta la frase de cifrado.»

El servidor ya tiene notas cifradas y este dispositivo todavía no tiene la frase.

1. En «Ajustes › Sincronización», baja hasta «Cifrado de extremo a extremo».
2. Escribe la frase en el campo de «Frase de cifrado», exactamente igual que en tus otros dispositivos.
3. Pulsa «Guardar». Verás «Frase guardada. Sincronizando…» y la sincronización sigue sola.

### «La frase de cifrado no es correcta.» o «La frase de cifrado no coincide.»

La frase guardada en este dispositivo no es la misma con la que se cifró el servidor.

1. Comprueba mayúsculas, tildes, espacios y signos. «Ventana azul» y «ventana azul» son frases distintas.
2. Ojo con el corrector del móvil, que puede cambiar palabras o añadir un espacio al final.
3. Escribe la frase correcta en el campo de «Frase de cifrado» (verás «Frase guardada en este dispositivo»; el campo
   dice «Escribe otra para cambiarla aquí.») y pulsa «Guardar».

### He perdido la frase

Si la frase se ha perdido, **lo cifrado en el servidor y en los respaldos cifrados no se puede recuperar.** Nadie podrá
descifrarlo, ni tú ni Secret Studios: Snotes no guarda la frase en ningún otro sitio.

Lo que sí tienes: las notas que hay en tus dispositivos, que no están cifradas dentro de ellos. Si al menos uno tiene
todas tus notas al día, puedes empezar de cero con una frase nueva:

1. En ese dispositivo, haz un respaldo a mano para tenerlo todo a salvo: «Ajustes › Respaldos › Guardar un respaldo
   en…», sin cifrar o con una frase nueva que apuntes bien.
2. En todos tus dispositivos, en «Ajustes › Sincronización › Conexiones», pulsa «Olvidar datos de conexión». Esto
   borra las contraseñas y la frase guardadas en el dispositivo, no tus notas.
3. Vacía la carpeta de Snotes del servidor. En la Raspberry, por SSH:

   ```bash
   sudo systemctl stop snotes
   ```

   ```bash
   sudo rm -r /var/lib/snotes/Snotes
   ```

   ```bash
   sudo systemctl start snotes
   ```

   Esto borra también los respaldos que guardabas en el servidor (que, sin la frase, tampoco podías abrir).
4. Si también sincronizabas con Google Drive, borra su carpeta oculta: en un ordenador, en drive.google.com, rueda
   dentada › Configuración › Gestionar aplicaciones › Snotes › Opciones › la opción de eliminar los datos ocultos de la
   aplicación. La carpeta «Snotes · Respaldos» no se borra así: si sus respaldos estaban cifrados con la frase
   perdida, tampoco se pueden abrir y puedes borrarlos a mano.
5. En el dispositivo con todas las notas, vuelve a conectar el servidor (y Google Drive, si lo usabas) y escribe una
   **frase nueva**, como la primera vez ([Conectar Snotes](raspberry-pi.md#9-conectar-snotes)). Sincroniza.
6. Después, conecta los demás dispositivos con la frase nueva.

Esta vez, apunta la frase en papel o en un gestor de contraseñas. Usa una frase larga: una corta se puede adivinar.

## «Hay datos sin cifrar en un espacio cifrado»

Lo que ves: «Hay datos sin cifrar en un espacio cifrado. No se ha cambiado nada en este dispositivo; puede que alguien
haya manipulado el destino.».

Tu servidor está cifrado, pero el índice de tus notas que hay en él aparece sin cifrar. Eso no debería pasar nunca, así
que Snotes se para por precaución. **Tus notas de este dispositivo están intactas.**

Causas posibles, de la más a la menos probable:

- **Has devuelto una copia antigua de la carpeta del servidor**, o has movido o copiado archivos a mano dentro de la
  carpeta `Snotes`.
- **Otro dispositivo con una versión antigua de Snotes**, o sin el cifrado configurado, escribió en el servidor.
- **Alguien ha tocado tu servidor.**

Qué hacer:

1. No borres nada todavía.
2. Comprueba que todos tus dispositivos tienen Snotes actualizado y la frase guardada.
3. Si has restaurado o tocado archivos del servidor a mano, eso lo explica. Si no lo has hecho y no te lo explicas,
   cambia la contraseña del servidor ([cómo](raspberry-pi.md#usuario-y-contraseña-del-servidor)) por si alguien la
   conocía.
4. Para volver a empezar limpio: elige el dispositivo que tenga todas tus notas al día y sigue los pasos de
   [He perdido la frase](#he-perdido-la-frase), pero usando tu frase de siempre (o una nueva, si sospechas que alguien
   la conocía).

## Otros avisos del cifrado

**«1 elemento del destino no estaba cifrado o no era válido y no se ha tenido en cuenta.»** (o «N elementos…»)
Normalmente pasa cuando activas el cifrado y otro dispositivo, que aún no tenía la frase, subió algo sin cifrar en ese
momento. El resto se ha sincronizado bien. Escribe la frase en ese otro dispositivo y sincroniza: cuando esa nota
vuelva a cambiar, se subirá cifrada.

**«El destino ya no está cifrado como antes. No se ha subido nada.»** Snotes recuerda que el servidor estaba cifrado y
ahora lo encuentra sin cifrar o vacío. Si lo vaciaste tú (por ejemplo, borraste la carpeta para empezar de cero), usa
«Olvidar datos de conexión» en «Sincronización › Conexiones» y vuelve a conectarlo. Si no lo vaciaste tú, puede que
alguien lo haya manipulado: cambia la contraseña del servidor.

**«Otro dispositivo acaba de cambiar la configuración del destino…»** Dos dispositivos activaron el cifrado a la vez.
No pasa nada: vuelve a pulsar «Sincronizar ahora».

**«Falta la configuración de Snotes en el remoto, pero hay datos.»** La carpeta del servidor está a medias (por
ejemplo, porque se copió incompleta). Snotes no toca nada. Prueba más tarde; si sigue, revisa si has movido archivos en
el servidor.

## El disco está lleno

### En el servidor Snotes

Lo que ves: «…no queda espacio en el almacenamiento remoto.». Con una versión del servidor anterior a esta guía
aparecía como «…respuesta inesperada del servidor (400).» al guardar, o como «Sin conexión con el servidor.» al subir
archivos grandes: si es tu caso, [actualiza el servidor](raspberry-pi.md#actualizar-el-servidor) cuando hayas liberado
espacio.

1. Comprueba el espacio libre en la Raspberry:

   ```bash
   df -h /var/lib/snotes
   ```

   Si la columna `Use%` está cerca del 100 %, el disco está lleno.

2. Mira qué ocupa más:

   ```bash
   sudo du -sh /var/lib/snotes/Snotes /var/lib/snotes/Snotes/backups
   ```

3. Si son los respaldos, en Snotes entra en «Ajustes › Respaldos» y baja el número de «Conservar». Después pulsa «Hacer
   un respaldo»: al hacer uno nuevo, se borran los más antiguos.
4. Si son tus notas y adjuntos, necesitas más espacio: una tarjeta más grande o un SSD (mira
   [Tarjeta SD frente a SSD](raspberry-pi.md#tarjeta-sd-frente-a-ssd)).

No borres archivos a mano dentro de `/var/lib/snotes/Snotes`: Snotes podría interpretarlo como notas borradas.

### En Nextcloud o en un NAS

Lo que ves: «…no queda espacio en el almacenamiento remoto.». Tu cuota está llena. Libera espacio, vacía la papelera
del servicio (Nextcloud la cuenta en tu cuota) o amplía tu plan.

### En Google Drive

Mira [Sin espacio en Google Drive](#sin-espacio-en-google-drive).

### En tu dispositivo

Lo que ves: «No queda espacio en el disco.». El que está lleno es tu móvil u ordenador, no el servidor. Libera espacio
en el dispositivo y vuelve a sincronizar.

## El servidor no se descarga

Lo que ves: al pegar la orden que instala o actualiza el servidor (o la que lo descarga, en Windows y macOS), una línea
que empieza por `curl:`, por ejemplo `curl: (22)` o `curl: (6)`, y al volver a pegarla sale otra vez. Si la descarga
falla, el instalador no se ejecuta: el servidor que tuvieras sigue igual.

Si en lugar de eso ves «El instalador está incompleto o dañado. Descárgalo de nuevo y repite.», el archivo ha llegado
mal, por ejemplo porque la conexión se cortó a mitad. No se ha instalado ni cambiado nada. Vuelve a pegar la orden:
descarga el instalador de nuevo y sustituye al dañado. Si sale otra vez, sigue los pasos de más abajo.

Algunos mensajes tienen arreglo directo:

- **`curl: (22) The requested URL returned error: 404`**: el instalador aún no está publicado. No es cosa de tu
  equipo: prueba dentro de un rato.
- **`curl: (23)`**: no se puede escribir en la carpeta en la que estás. Escribe `cd`, pulsa Intro y vuelve a pegar la
  orden.
- **Texto rojo que habla de «fsSLO» o de «&&»**: la has pegado en tu ordenador y no en la Raspberry. Entra primero por
  SSH, como en [Entrar en la Raspberry por SSH](raspberry-pi.md#4-entrar-en-la-raspberry-por-ssh), y vuelve a pegarla.

Si no es ninguno de estos:

1. **Copia la orden entera.** Va en una sola línea, sin cortes ni espacios de más. Lo más seguro es copiarla desde
   Snotes: en «Ajustes › Sincronización › Conexiones › Servidor», junto a «Montar un servidor Snotes», pulsa «Cómo» y
   después «Copiar la orden». También está en la
   [guía de la Raspberry Pi](raspberry-pi.md#6-instalar-el-servidor-snotes).

2. **Comprueba que el equipo tiene internet.** En la Raspberry (o en el equipo donde descargas), escribe:

   ```bash
   ping -c 3 github.com
   ```

   En Windows, la orden es `ping -n 3 github.com`. Si hay internet, verás tres líneas con `bytes from` y un tiempo en
   `ms`. Si ves `Temporary failure in name resolution`, `unknown host` o `100% packet loss`, el equipo no tiene
   internet: revisa el cable o el wifi, reinicia el router y vuelve a probar. Para reiniciar la Raspberry, escribe
   `sudo reboot` y vuelve a entrar por SSH al cabo de un par de minutos.

3. **Comprueba la fecha y la hora del equipo.** Escribe:

   ```bash
   date
   ```

   Debe salir la fecha y la hora de hoy. Si están mal, las conexiones seguras fallan. La Raspberry pone la hora sola
   en cuanto tiene internet: espera unos minutos o reiníciala con `sudo reboot` y vuelve a mirar.

4. **Vuelve a probar más tarde.** A veces GitHub, la web donde se publica el servidor, falla un rato. Espera media hora
   y vuelve a pegar la orden.

5. **Si sigue sin descargarse**, escribe a `mrsecret_official@protonmail.com` y copia en el correo la línea que empieza
   por `curl:` o el mensaje que veas. No pongas en el correo ninguna contraseña.

## El servidor no arranca

Mira el registro (siguiente apartado) y busca uno de estos mensajes:

- **«Error: falta la contraseña. Define SNOTES_PASSWORD o usa --password.»** El servidor no tiene contraseña. En la
  Raspberry, revisa que `/etc/snotes/server.env` tiene la línea `SNOTES_PASSWORD=…`. Si arrancas el servidor a mano,
  define la contraseña antes, como explica [otro equipo](otro-equipo.md).
- **«Error: la contraseña es demasiado corta. Usa al menos 12 caracteres…».** Desde la versión 1.2.2, el servidor
  no arranca con una contraseña de menos de 12 caracteres. Pon una más larga donde la tengas guardada y escríbela también en Snotes en
  todos tus dispositivos. En la Raspberry o en Linux, en `/etc/snotes/server.env`, como explica
  [Usuario y contraseña del servidor](raspberry-pi.md#usuario-y-contraseña-del-servidor); con Docker, en
  `snotes.env`; en Windows, en `arrancar.cmd`; en macOS, en el archivo de arranque `.plist`.
- **«Address already in use»** (en Windows, un mensaje que dice que solo se permite un uso de cada dirección de
  socket). Otro programa ya usa el puerto `8787`, o el servidor ya estaba arrancado en otra
  ventana. Cierra la otra copia, o cambia `SNOTES_PORT` en `/etc/snotes/server.env` (y usa ese puerto en la dirección
  de Snotes). En Windows, si antes lo montaste a mano, deshabilita esa tarea en el Programador de tareas (clic
  derecho › «Deshabilitar»). Con la vía rápida, para usar otro puerto, añade `-Puerto 8788` tras
  `.\instalar-windows.ps1` en su orden y vuelve a pegarla.
- **«Error: --cert y --key van juntos.»** Si usas certificado propio, hay que indicar los dos archivos.
- **`Permission denied`**. El servidor no puede escribir en la carpeta de datos. En la Raspberry:

  ```bash
  sudo chown -R snotes:snotes /var/lib/snotes
  ```

  Después, `sudo systemctl restart snotes`.

Si la Raspberry no arranca en absoluto (no responde a SSH tras varios minutos, la luz verde no parpadea), la tarjeta
puede estar dañada, sobre todo tras un corte de luz. Graba una tarjeta nueva, vuelve a instalar el servidor y, si
tenías una copia de la carpeta de datos, devuélvela ([Copias del disco](raspberry-pi.md#copias-del-disco)). Si no
tenías copia, no pasa nada grave: tus notas siguen en tus dispositivos y se volverán a subir al conectarlos.

Si al entrar por SSH ves `REMOTE HOST IDENTIFICATION HAS CHANGED`, es porque la tarjeta es nueva. Escribe
`ssh-keygen -R snotes.local`, pulsa Intro y vuelve a entrar.

## Los respaldos no se hacen

- **«Configura el servidor en Sincronización › Conexiones. No cambia dónde se sincroniza.»** Has elegido el servidor
  como destino de los respaldos, pero no tiene datos guardados. Configúralo en «Ajustes › Sincronización ›
  Conexiones».
- **«Para cifrar los respaldos hace falta una frase de cifrado.»** Guarda tu frase en «Ajustes › Sincronización ›
  Cifrado de extremo a extremo».
- **«No se pudo hacer el respaldo.»** seguido del motivo: el motivo es el mismo que en la sincronización. Busca ese
  texto en esta página.

## Cómo ver el registro del servidor

El registro es la lista de lo que hace el servidor. Sirve para saber qué falla.

**Raspberry Pi o Linux** (con el instalador):

```bash
sudo journalctl -u snotes -n 50 --no-pager
```

Muestra las últimas 50 líneas. Para verlo en directo mientras sincronizas desde el móvil:

```bash
sudo journalctl -u snotes -f
```

Pulsa Ctrl y C para salir.

**Windows**, si lo instalaste con la [vía rápida](otro-equipo.md#windows-la-vía-rápida):

```powershell
Get-Content "$env:LOCALAPPDATA\Snotes Server\servidor.log" -Tail 50
```

Si lo montaste a mano, con la tarea programada:

```powershell
Get-Content $HOME\SnotesServer\registro.txt -Tail 50
```

**macOS** (con el arranque automático):

```bash
tail -n 50 ~/SnotesServer/registro.txt
```

**Docker**:

```bash
docker logs --tail 50 snotes
```

Qué buscar: cada vez que un dispositivo se conecta aparece una línea con su IP y lo que pide, y un número de tres
cifras. `401` es contraseña incorrecta; `404`, una dirección que no existe (suele faltar `/dav/`); `403`, una ruta no
permitida; `429`, [demasiados intentos](#demasiados-intentos); `507`, el disco está lleno; `200`, `201`, `204` y `207` son respuestas correctas. Si al sincronizar no aparece ninguna línea nueva, la petición no está
llegando al servidor: el problema está en la red (dirección, wifi, cortafuegos).

El registro nunca guarda títulos, contenido de notas ni contraseñas.

---

Desarrollado por MrSecret · © 2026 Secret Studios
