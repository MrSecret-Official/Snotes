# Snotes

Notas privadas de **Secret Studios** para Windows y Android. AquÃ­ se publican las versiones firmadas, el servidor
Snotes y las guÃ­as para montarlo. El cÃ³digo de la app es privado.

Web: [mrsecret-official.github.io/Snotes](https://mrsecret-official.github.io/Snotes/) Â·
[Privacidad](https://mrsecret-official.github.io/Snotes/privacidad/) Â·
[Aviso legal](https://mrsecret-official.github.io/Snotes/legal/)

Snotes guarda y entiende recetas, instrucciones, recibos, notas de voz y cualquier archivo: PDF, Word, hojas de
cÃ¡lculo, presentaciones, Markdown, imÃ¡genes y audio. Todo vive en tu dispositivo: sin cuenta, sin anuncios y sin
telemetrÃ­a propia.

## QuÃ© hace

- **Encuentra lo que guardas.** Busca dentro del texto de las notas, de los documentos y de las fotos (el texto de las
  imÃ¡genes se lee en el propio dispositivo).
- **Ordena por ti.** Sugiere carpeta y datos Ãºtiles (fechas, importes, telÃ©fonos, enlaces) y aprende de lo que
  aceptas o descartas, sin salir del dispositivo.
- **Recibe de otras apps.** En Android, Â«Compartir â€º SnotesÂ»; en Windows, Â«Abrir con â€º SnotesÂ» o Â«Enviar a â€º
  SnotesÂ».
- **Importa tus notas** de Google Keep, ColorNote, Evernote, Simplenote, Notas rÃ¡pidas de Windows y carpetas de
  Markdown.
- **Bloqueo** con huella, cara, Windows Hello o PIN.
- **Compartir**: como texto o archivo con cualquier app, o en directo para escribir a la vez en una nota, cifrado de
  extremo a extremo.
- **SincronizaciÃ³n y respaldos**, solo si los activas: Google Drive, WebDAV o Nextcloud, tu propio servidor Snotes en
  una Raspberry Pi o una carpeta. Pueden ir cifrados de extremo a extremo.

## Instalar en Android

1. Abre la Ãºltima versiÃ³n en [Releases](https://github.com/MrSecret-Official/Snotes/releases/latest).
2. Descarga el `.apk` de tu telÃ©fono:
   - `arm64-v8a`: casi todos los telÃ©fonos actuales. Si dudas, este.
   - `armeabi-v7a`: telÃ©fonos muy antiguos.
   - `x86_64`: emuladores y algunos Chromebook.
3. Ãbrelo y, si Android lo pide, permite instalar apps desde esa fuente.

Todas las versiones van firmadas con la misma clave, asÃ­ que se actualizan encima sin perder nada.

Huella SHA-256 del certificado de firma:

```text
5A:A9:6B:92:05:57:BC:43:58:5C:2D:A3:AA:73:C8:3B:5F:B0:29:ED:6E:7B:CE:5C:CA:9D:D0:6C:A3:5B:4C:FF
```

## Instalar en Windows

1. Descarga `Snotes-<versiÃ³n>-windows-x64.zip` de la Ãºltima versiÃ³n.
2. DescomprÃ­melo en una carpeta tuya (por ejemplo, `Documentos\Snotes`) y abre `Snotes.exe`.

Funciona en Windows 10 y 11 de 64 bits. El ejecutable aÃºn no lleva firma de cÃ³digo: la primera vez, Windows puede
avisar con SmartScreen (Â«MÃ¡s informaciÃ³nÂ» â€º Â«Ejecutar de todas formasÂ»). Antes, si quieres, comprueba el archivo con
el SHA-256 de `SHA256SUMS.txt`:

```powershell
Get-FileHash .\Snotes-1.0.2-windows-x64.zip -Algorithm SHA256
```

Para actualizar, cierra Snotes y descomprime la versiÃ³n nueva encima de la anterior, reemplazando los archivos. Tus
notas y ajustes estÃ¡n en otra carpeta (`%APPDATA%\Secret Studios\Snotes`), asÃ­ que no se tocan.

## Tu propio servidor

Puedes sincronizar con un servidor tuyo en casa: una Raspberry Pi, otro ordenador o un NAS. Las
[guÃ­as paso a paso](guias/README.md) te llevan desde cero, sin conocimientos tÃ©cnicos:

- [Raspberry Pi](guias/raspberry-pi.md), desde una reciÃ©n comprada.
- [Otro ordenador o un NAS](guias/otro-equipo.md): Windows, Linux, macOS o Docker.
- [Nextcloud](guias/nextcloud.md) y [otros servicios WebDAV](guias/webdav.md).
- [Usarlo fuera de casa](guias/fuera-de-casa.md) y [si algo no va](guias/problemas.md).

El servidor estÃ¡ en [`servidor/`](servidor/README.md): un solo archivo de Python 3, sin dependencias.

## Lo que tienes guardado

Actualizar conserva tus notas, carpetas, adjuntos y ajustes:

- Si una versiÃ³n nueva necesita reorganizar la base de datos, lo hace de una vez (o todo o nada) y antes intenta
  guardar una copia de ella en la misma carpeta. Esa copia se borra la primera vez que abres ese perfil pasados 30
  dÃ­as; hasta entonces conserva tambiÃ©n lo que borres en ese tiempo.
- Una versiÃ³n anterior no abre los datos de una mÃ¡s nueva: te avisa y no toca nada.
- Si dos dispositivos tienen versiones distintas y la nueva cambiÃ³ la forma de sincronizar, el que va por detrÃ¡s deja
  de sincronizar y te pide actualizar, en vez de pisar lo que escribiÃ³ el otro.
- Un respaldo hecho con una versiÃ³n mÃ¡s nueva no se restaura a medias: la app te pide actualizar.

## Actualizaciones

Snotes puede avisarte cuando hay una versiÃ³n nueva: Ajustes â€º Acerca de â€º Â«Buscar versiones nuevasÂ», apagado de serie.
Solo pregunta a `api.github.com`, sin cuenta ni datos tuyos (GitHub ve tu direcciÃ³n IP y la hora), y nunca descarga ni
instala nada por su cuenta.

## Privacidad

Sin configurar nada, Snotes no se conecta a ningÃºn sitio. Cada conexiÃ³n empieza cuando tÃº la activas: iniciar sesiÃ³n
con Google, sincronizar, respaldar, compartir en directo, buscar tu servidor en la red de casa o buscar versiones
nuevas. Las fuentes y los iconos van dentro de la app.

Lo que conviene saber:

- **En tu dispositivo** las notas, los adjuntos y las contraseÃ±as que guardes para sincronizar estÃ¡n sin cifrar. Los
  protege tu sistema: tu cuenta de usuario, BitLocker o el cifrado del telÃ©fono. El bloqueo con PIN o huella impide
  abrir Snotes, no cifra los datos.
- **Al sincronizar con cifrado**, el destino no puede leer tus notas, pero ve cuÃ¡ntas hay, su tamaÃ±o y cuÃ¡ndo cambian.
  Sin cifrado, quien gestiona el destino (Google, tu proveedor de Nextcloud) puede leerlas.
- **En directo**, el servidor no puede leer el texto, pero ve cuÃ¡ndo y cuÃ¡nto se escribe y en quÃ© parte, los cursores,
  cuÃ¡ntas personas hay y sus direcciones IP.
- **Borrar para siempre** quita la nota de este dispositivo y, al sincronizar, de los demÃ¡s. Pero vuelve si
  restauras un respaldo que la tenÃ­a, Google Drive y Nextcloud pueden guardar versiones anteriores un tiempo, y la
  copia de antes de actualizar la conserva hasta 30 dÃ­as.
- **Leer el texto de las fotos** en Android usa ML Kit de Google, en el telÃ©fono. Snotes quita su envÃ­o de mÃ©tricas
  a Google, pero aÃºn no estÃ¡ comprobado con trÃ¡fico real, asÃ­ que la funciÃ³n empieza apagada. En Android, Google
  Play Services puede descargar por su cuenta el selector de fotos del sistema.

---

Desarrollado por MrSecret Â· Â© 2026 Secret Studios
