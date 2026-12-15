# Snotes

Notas privadas de **Secret Studios** para Windows y Android. Aquí se publican las versiones firmadas, el servidor
Snotes y las guías para montarlo. El código de la app es privado.

Web: [mrsecret-official.github.io/Snotes](https://mrsecret-official.github.io/Snotes/) ·
[Privacidad](https://mrsecret-official.github.io/Snotes/privacidad/) ·
[Aviso legal](https://mrsecret-official.github.io/Snotes/legal/)

Snotes guarda y entiende recetas, instrucciones, recibos, notas de voz y cualquier archivo: PDF, Word, hojas de
cálculo, presentaciones, Markdown, imágenes y audio. Todo vive en tu dispositivo: sin cuenta, sin anuncios y sin
telemetría propia.

## Qué hace

- **Encuentra lo que guardas.** Busca dentro del texto de las notas, de los documentos y de las fotos (el texto de las
  imágenes se lee en el propio dispositivo).
- **Ordena por ti.** Sugiere carpeta y datos útiles (fechas, importes, teléfonos, enlaces) y aprende de lo que
  aceptas o descartas, sin salir del dispositivo.
- **Recibe de otras apps.** En Android, «Compartir › Snotes»; en Windows, «Abrir con › Snotes» o «Enviar a ›
  Snotes».
- **Importa tus notas** de Google Keep, ColorNote, Evernote, Simplenote, Notas rápidas de Windows y carpetas de
  Markdown.
- **Bloqueo** con huella, cara, Windows Hello o PIN.
- **Compartir**: como texto o archivo con cualquier app, o en directo para escribir a la vez en una nota, cifrado de
  extremo a extremo.
- **Sincronización y respaldos**, solo si los activas: Google Drive, WebDAV o Nextcloud, tu propio servidor Snotes en
  una Raspberry Pi o una carpeta. Pueden ir cifrados de extremo a extremo.

## Instalar en Android

1. Abre la última versión en [Releases](https://github.com/MrSecret-Official/Snotes/releases/latest).
2. Descarga el `.apk` de tu teléfono:
   - `arm64-v8a`: casi todos los teléfonos actuales. Si dudas, este.
   - `armeabi-v7a`: teléfonos muy antiguos.
   - `x86_64`: emuladores y algunos Chromebook.
3. Ábrelo y, si Android lo pide, permite instalar apps desde esa fuente.

Todas las versiones van firmadas con la misma clave, así que se actualizan encima sin perder nada.

Huella SHA-256 del certificado de firma:

```text
5A:A9:6B:92:05:57:BC:43:58:5C:2D:A3:AA:73:C8:3B:5F:B0:29:ED:6E:7B:CE:5C:CA:9D:D0:6C:A3:5B:4C:FF
```

## Instalar en Windows

Lo más sencillo es el instalador: descarga `Snotes-<versión>-windows-x64-instalador.exe` de la última versión y
ábrelo. Si prefieres no instalar nada:

1. Descarga `Snotes-<versión>-windows-x64.zip` de la última versión.
2. Descomprímelo en una carpeta tuya (por ejemplo, `Documentos\Snotes`) y abre `Snotes.exe`.

Funciona en Windows 10 y 11 de 64 bits. El ejecutable aún no lleva firma de código: la primera vez, Windows puede
avisar con SmartScreen («Más información» › «Ejecutar de todas formas»). Antes, si quieres, comprueba el archivo con
el SHA-256 de `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Snotes-1.1.0-windows-x64.zip -Algorithm SHA256
```

Para actualizar, cierra Snotes y descomprime la versión nueva encima de la anterior, reemplazando los archivos. Tus
notas y ajustes están en otra carpeta (`%APPDATA%\Secret Studios\Snotes`), así que no se tocan.

## Tu propio servidor

Puedes sincronizar con un servidor tuyo en casa: una Raspberry Pi, otro ordenador o un NAS. Las
[guías paso a paso](guias/README.md) te llevan desde cero, sin conocimientos técnicos:

- [Raspberry Pi](guias/raspberry-pi.md), desde una recién comprada.
- [Otro ordenador o un NAS](guias/otro-equipo.md): Windows, Linux, macOS o Docker.
- [Nextcloud](guias/nextcloud.md) y [otros servicios WebDAV](guias/webdav.md).
- [Usarlo fuera de casa](guias/fuera-de-casa.md) y [si algo no va](guias/problemas.md).

En una Raspberry Pi u otro equipo con Linux se instala con una sola orden:

```bash
cd ~ && curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/snotes-servidor.sh && sudo bash snotes-servidor.sh
```

El mismo instalador sirve para actualizarlo: conserva la contraseña y tus notas.

El servidor está en [`servidor/`](servidor/README.md): un solo archivo de Python 3, sin dependencias.

## Lo que tienes guardado

Actualizar conserva tus notas, carpetas, adjuntos y ajustes:

- Si una versión nueva necesita reorganizar la base de datos, lo hace de una vez (o todo o nada) y antes intenta
  guardar una copia de ella en la misma carpeta. Esa copia se borra la primera vez que abres ese perfil pasados 30
  días; hasta entonces conserva también lo que borres en ese tiempo.
- Una versión anterior no abre los datos de una más nueva: te avisa y no toca nada.
- Si dos dispositivos tienen versiones distintas y la nueva cambió la forma de sincronizar, el que va por detrás deja
  de sincronizar y te pide actualizar, en vez de pisar lo que escribió el otro.
- Un respaldo hecho con una versión más nueva no se restaura a medias: la app te pide actualizar.

## Actualizaciones

Snotes puede avisarte cuando hay una versión nueva: Ajustes › Acerca de › «Buscar versiones nuevas», apagado de serie.
Solo pregunta a `api.github.com`, sin cuenta ni datos tuyos (GitHub ve tu dirección IP y la hora), y nunca descarga ni
instala nada por su cuenta.

## Privacidad

Sin configurar nada, Snotes no se conecta a ningún sitio. Cada conexión empieza cuando tú la activas: iniciar sesión
con Google, sincronizar, respaldar, compartir en directo, buscar tu servidor en la red de casa o buscar versiones
nuevas. Las fuentes y los iconos van dentro de la app.

Lo que conviene saber:

- **En tu dispositivo** las notas, los adjuntos y las contraseñas que guardes para sincronizar están sin cifrar. Los
  protege tu sistema: tu cuenta de usuario, BitLocker o el cifrado del teléfono. El bloqueo con PIN o huella impide
  abrir Snotes, no cifra los datos.
- **Al sincronizar con cifrado**, el destino no puede leer tus notas, pero ve cuántas hay, su tamaño y cuándo cambian.
  Sin cifrado, quien gestiona el destino (Google, tu proveedor de Nextcloud) puede leerlas.
- **En directo**, el servidor no puede leer el texto, pero ve cuándo y cuánto se escribe y en qué parte, los cursores,
  cuántas personas hay y sus direcciones IP.
- **Borrar para siempre** quita la nota de este dispositivo y, al sincronizar, de los demás. Pero vuelve si
  restauras un respaldo que la tenía, Google Drive y Nextcloud pueden guardar versiones anteriores un tiempo, y la
  copia de antes de actualizar la conserva hasta 30 días.
- **Leer el texto de las fotos** en Android usa ML Kit de Google, en el teléfono. Snotes quita su envío de métricas
  a Google, pero aún no está comprobado con tráfico real, así que la función empieza apagada. En Android, Google
  Play Services puede descargar por su cuenta el selector de fotos del sistema.

---

Desarrollado por MrSecret · © 2026 Secret Studios
