# Snotes

Notas privadas de **Secret Studios** para Windows y Android. AquÃƒÂ­ se publican las versiones firmadas, el servidor
Snotes y las guÃƒÂ­as para montarlo. El cÃƒÂ³digo de la app es privado.

Web: [mrsecret-official.github.io/Snotes](https://mrsecret-official.github.io/Snotes/) Ã‚Â·
[Privacidad](https://mrsecret-official.github.io/Snotes/privacidad/) Ã‚Â·
[Aviso legal](https://mrsecret-official.github.io/Snotes/legal/)

Snotes guarda y entiende recetas, instrucciones, recibos, notas de voz y cualquier archivo: PDF, Word, hojas de
cÃƒÂ¡lculo, presentaciones, Markdown, imÃƒÂ¡genes y audio. Todo vive en tu dispositivo: sin cuenta, sin anuncios y sin
telemetrÃƒÂ­a propia.

## QuÃƒÂ© hace

- **Encuentra lo que guardas.** Busca dentro del texto de las notas, de los documentos y de las fotos (el texto de las
  imÃƒÂ¡genes se lee en el propio dispositivo).
- **Ordena por ti.** Sugiere carpeta y datos ÃƒÂºtiles (fechas, importes, telÃƒÂ©fonos, enlaces) y aprende de lo que
  aceptas o descartas, sin salir del dispositivo.
- **Recibe de otras apps.** En Android, Ã‚Â«Compartir Ã¢â‚¬Âº SnotesÃ‚Â»; en Windows, Ã‚Â«Abrir con Ã¢â‚¬Âº SnotesÃ‚Â» o Ã‚Â«Enviar a Ã¢â‚¬Âº
  SnotesÃ‚Â».
- **Importa tus notas** de Google Keep, ColorNote, Evernote, Simplenote, Notas rÃƒÂ¡pidas de Windows y carpetas de
  Markdown.
- **Bloqueo** con huella, cara, Windows Hello o PIN.
- **Compartir**: como texto o archivo con cualquier app, o en directo para escribir a la vez en una nota, cifrado de
  extremo a extremo.
- **SincronizaciÃƒÂ³n y respaldos**, solo si los activas: Google Drive, WebDAV o Nextcloud, tu propio servidor Snotes en
  una Raspberry Pi o una carpeta. Pueden ir cifrados de extremo a extremo.

## Instalar en Android

1. Abre la ÃƒÂºltima versiÃƒÂ³n en [Releases](https://github.com/MrSecret-Official/Snotes/releases/latest).
2. Descarga el `.apk` de tu telÃƒÂ©fono:
   - `arm64-v8a`: casi todos los telÃƒÂ©fonos actuales. Si dudas, este.
   - `armeabi-v7a`: telÃƒÂ©fonos muy antiguos.
   - `x86_64`: emuladores y algunos Chromebook.
3. ÃƒÂbrelo y, si Android lo pide, permite instalar apps desde esa fuente.

Todas las versiones van firmadas con la misma clave, asÃƒÂ­ que se actualizan encima sin perder nada.

Huella SHA-256 del certificado de firma:

```text
5A:A9:6B:92:05:57:BC:43:58:5C:2D:A3:AA:73:C8:3B:5F:B0:29:ED:6E:7B:CE:5C:CA:9D:D0:6C:A3:5B:4C:FF
```

## Instalar en Windows

1. Descarga `Snotes-<versiÃƒÂ³n>-windows-x64.zip` de la ÃƒÂºltima versiÃƒÂ³n.
2. DescomprÃƒÂ­melo en una carpeta tuya (por ejemplo, `Documentos\Snotes`) y abre `Snotes.exe`.

Funciona en Windows 10 y 11 de 64 bits. El ejecutable aÃƒÂºn no lleva firma de cÃƒÂ³digo: la primera vez, Windows puede
avisar con SmartScreen (Ã‚Â«MÃƒÂ¡s informaciÃƒÂ³nÃ‚Â» Ã¢â‚¬Âº Ã‚Â«Ejecutar de todas formasÃ‚Â»). Antes, si quieres, comprueba el archivo con
el SHA-256 de `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Snotes-1.0.3-windows-x64.zip -Algorithm SHA256
```

Para actualizar, cierra Snotes y descomprime la versiÃƒÂ³n nueva encima de la anterior, reemplazando los archivos. Tus
notas y ajustes estÃƒÂ¡n en otra carpeta (`%APPDATA%\Secret Studios\Snotes`), asÃƒÂ­ que no se tocan.

## Tu propio servidor

Puedes sincronizar con un servidor tuyo en casa: una Raspberry Pi, otro ordenador o un NAS. Las
[guÃƒÂ­as paso a paso](guias/README.md) te llevan desde cero, sin conocimientos tÃƒÂ©cnicos:

- [Raspberry Pi](guias/raspberry-pi.md), desde una reciÃƒÂ©n comprada.
- [Otro ordenador o un NAS](guias/otro-equipo.md): Windows, Linux, macOS o Docker.
- [Nextcloud](guias/nextcloud.md) y [otros servicios WebDAV](guias/webdav.md).
- [Usarlo fuera de casa](guias/fuera-de-casa.md) y [si algo no va](guias/problemas.md).

El servidor estÃƒÂ¡ en [`servidor/`](servidor/README.md): un solo archivo de Python 3, sin dependencias.

## Lo que tienes guardado

Actualizar conserva tus notas, carpetas, adjuntos y ajustes:

- Si una versiÃƒÂ³n nueva necesita reorganizar la base de datos, lo hace de una vez (o todo o nada) y antes intenta
  guardar una copia de ella en la misma carpeta. Esa copia se borra la primera vez que abres ese perfil pasados 30
  dÃƒÂ­as; hasta entonces conserva tambiÃƒÂ©n lo que borres en ese tiempo.
- Una versiÃƒÂ³n anterior no abre los datos de una mÃƒÂ¡s nueva: te avisa y no toca nada.
- Si dos dispositivos tienen versiones distintas y la nueva cambiÃƒÂ³ la forma de sincronizar, el que va por detrÃƒÂ¡s deja
  de sincronizar y te pide actualizar, en vez de pisar lo que escribiÃƒÂ³ el otro.
- Un respaldo hecho con una versiÃƒÂ³n mÃƒÂ¡s nueva no se restaura a medias: la app te pide actualizar.

## Actualizaciones

Snotes puede avisarte cuando hay una versiÃƒÂ³n nueva: Ajustes Ã¢â‚¬Âº Acerca de Ã¢â‚¬Âº Ã‚Â«Buscar versiones nuevasÃ‚Â», apagado de serie.
Solo pregunta a `api.github.com`, sin cuenta ni datos tuyos (GitHub ve tu direcciÃƒÂ³n IP y la hora), y nunca descarga ni
instala nada por su cuenta.

## Privacidad

Sin configurar nada, Snotes no se conecta a ningÃƒÂºn sitio. Cada conexiÃƒÂ³n empieza cuando tÃƒÂº la activas: iniciar sesiÃƒÂ³n
con Google, sincronizar, respaldar, compartir en directo, buscar tu servidor en la red de casa o buscar versiones
nuevas. Las fuentes y los iconos van dentro de la app.

Lo que conviene saber:

- **En tu dispositivo** las notas, los adjuntos y las contraseÃƒÂ±as que guardes para sincronizar estÃƒÂ¡n sin cifrar. Los
  protege tu sistema: tu cuenta de usuario, BitLocker o el cifrado del telÃƒÂ©fono. El bloqueo con PIN o huella impide
  abrir Snotes, no cifra los datos.
- **Al sincronizar con cifrado**, el destino no puede leer tus notas, pero ve cuÃƒÂ¡ntas hay, su tamaÃƒÂ±o y cuÃƒÂ¡ndo cambian.
  Sin cifrado, quien gestiona el destino (Google, tu proveedor de Nextcloud) puede leerlas.
- **En directo**, el servidor no puede leer el texto, pero ve cuÃƒÂ¡ndo y cuÃƒÂ¡nto se escribe y en quÃƒÂ© parte, los cursores,
  cuÃƒÂ¡ntas personas hay y sus direcciones IP.
- **Borrar para siempre** quita la nota de este dispositivo y, al sincronizar, de los demÃƒÂ¡s. Pero vuelve si
  restauras un respaldo que la tenÃƒÂ­a, Google Drive y Nextcloud pueden guardar versiones anteriores un tiempo, y la
  copia de antes de actualizar la conserva hasta 30 dÃƒÂ­as.
- **Leer el texto de las fotos** en Android usa ML Kit de Google, en el telÃƒÂ©fono. Snotes quita su envÃƒÂ­o de mÃƒÂ©tricas
  a Google, pero aÃƒÂºn no estÃƒÂ¡ comprobado con trÃƒÂ¡fico real, asÃƒÂ­ que la funciÃƒÂ³n empieza apagada. En Android, Google
  Play Services puede descargar por su cuenta el selector de fotos del sistema.

---

Desarrollado por MrSecret Ã‚Â· Ã‚Â© 2026 Secret Studios
