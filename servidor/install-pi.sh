#!/usr/bin/env bash
# Instala o actualiza Snotes Server como servicio en Raspberry Pi OS (o cualquier Debian/Ubuntu con systemd).
# Uso:  sudo bash install-pi.sh
# Variables opcionales: SNOTES_USER, SNOTES_PASSWORD, SNOTES_PORT, SNOTES_NAME
#
# Lo normal es usar el instalador de un solo archivo de cada versión, que es este mismo script con los archivos del
# servidor dentro (lo genera server/empaquetar.py) y sirve igual para instalar y para actualizar:
#   cd ~ && curl -fsSLO https://github.com/MrSecret-Official/Snotes/releases/latest/download/snotes-servidor.sh && sudo bash snotes-servidor.sh
# Suelto, si junto a este script faltan snotes_server.py o snotes.service, se descargan de
# https://github.com/MrSecret-Official/Snotes (carpeta servidor/). Al actualizar se conserva la configuración de
# /etc/snotes/server.env: solo cambia lo que indiques con las variables de arriba.
#
# Secret Studios · Desarrollado por MrSecret · © 2026 Secret Studios
set -euo pipefail

# Todo va dentro de main, que se llama en la última línea: si la descarga se corta a medias, no se ejecuta nada.
main() {

if [[ $EUID -ne 0 ]]; then
  echo "Ejecuta este script con sudo:  sudo bash $(basename "${BASH_SOURCE[0]:-install-pi.sh}")" >&2
  exit 1
fi

REPO_RAW=https://raw.githubusercontent.com/MrSecret-Official/Snotes/main/servidor
INSTALL_DIR=/opt/snotes
DATA_DIR=/var/lib/snotes
CONF_DIR=/etc/snotes
ENV_FILE=$CONF_DIR/server.env

# Carpeta del script; vacía si llega por una tubería (curl … | sudo bash).
HERE=""
if [[ -n "${BASH_SOURCE[0]:-}" && -f "${BASH_SOURCE[0]}" ]]; then
  HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

command -v python3 >/dev/null || { echo "Falta python3. Instálalo con:  sudo apt install python3" >&2; exit 1; }
python3 -I -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || { echo "Se necesita Python 3.9 o superior." >&2; exit 1; }
command -v systemctl >/dev/null || { echo "Este instalador necesita systemd." >&2; exit 1; }

# ── archivos del servidor ───────────────────────────────────────

SRC="$(mktemp -d)"
trap 'rm -rf "$SRC"' EXIT

fetch() {
  local name="$1"
  # En el instalador de un solo archivo, los archivos van dentro y se comprueban con su SHA-256. Mandan sobre los que
  # haya junto a él, que pueden ser de una versión anterior.
  if declare -F snotes_embedded >/dev/null; then
    if ! snotes_embedded "$name" "$SRC/$name"; then
      echo "El instalador está incompleto o dañado. Descárgalo de nuevo y repite." >&2
      exit 1
    fi
    return 0
  fi
  if [[ -n "$HERE" && -f "$HERE/$name" ]]; then
    cp "$HERE/$name" "$SRC/$name"
    return 0
  fi
  echo "Descargando $name…"
  if command -v curl >/dev/null; then
    curl -fsSL --retry 2 -o "$SRC/$name" "$REPO_RAW/$name"
  elif command -v wget >/dev/null; then
    wget -q -O "$SRC/$name" "$REPO_RAW/$name"
  else
    echo "Falta $name y no hay curl ni wget para descargarlo. Instala curl con:  sudo apt install curl" >&2
    exit 1
  fi
}

fetch snotes_server.py
fetch snotes.service
if declare -F snotes_embedded >/dev/null; then
  fetch README.md
elif [[ -n "$HERE" && -f "$HERE/README.md" ]]; then
  cp "$HERE/README.md" "$SRC/README.md"
fi

# Comprobar que lo descargado es el servidor y no una página de error o un archivo cortado. Solo se lee y se analiza
# su sintaxis: no se ejecuta nada descargado como root.
if ! python3 -I -c 'import ast, sys; ast.parse(open(sys.argv[1], encoding="utf-8").read())' "$SRC/snotes_server.py" \
    2>/dev/null; then
  echo "snotes_server.py no parece válido. Descárgalo de nuevo y repite." >&2
  exit 1
fi
VERSION="$(sed -n 's/^VERSION = "\([0-9][0-9.]*\)"$/\1/p' "$SRC/snotes_server.py" | head -n1)"
if [[ -z "$VERSION" ]] || ! grep -q '^def main(' "$SRC/snotes_server.py"; then
  echo "snotes_server.py no parece válido. Descárgalo de nuevo y repite." >&2
  exit 1
fi
grep -q '^ExecStart=' "$SRC/snotes.service" || { echo "snotes.service no parece válido." >&2; exit 1; }

# ── configuración: variable de entorno › configuración existente › valor por defecto ──

# Si una clave sale repetida, vale la última, igual que para systemd.
current() {
  [[ -f "$ENV_FILE" ]] || return 0
  grep -E "^$1=" "$ENV_FILE" | tail -n1 | cut -d= -f2- || true
}

UPDATING=no
[[ -f "$ENV_FILE" ]] && UPDATING=yes

PORT="${SNOTES_PORT:-$(current SNOTES_PORT)}";       PORT="${PORT:-8787}"
DAV_USER="${SNOTES_USER:-$(current SNOTES_USER)}";   DAV_USER="${DAV_USER:-snotes}"
NAME="${SNOTES_NAME:-$(current SNOTES_NAME)}";       NAME="${NAME:-$(hostname)}"
OLD_PASSWORD="$(current SNOTES_PASSWORD)"
PASSWORD="${SNOTES_PASSWORD:-$OLD_PASSWORD}"

if ! [[ "$PORT" =~ ^[1-9][0-9]{0,4}$ ]] || (( PORT > 65535 )); then
  echo "El puerto «$PORT» no es válido (1-65535)." >&2
  exit 1
fi

if [[ -n "${SNOTES_PASSWORD:-}" && ${#SNOTES_PASSWORD} -lt 12 ]]; then
  echo "La contraseña es demasiado corta: usa al menos 12 caracteres." >&2
  exit 1
fi
if [[ -n "$PASSWORD" && -z "${SNOTES_PASSWORD:-}" ]]; then
  if [[ ${#PASSWORD} -lt 12 ]]; then
    # Desde la versión 1.2.2 el servidor no arranca con menos de 12 caracteres: se pide una nueva.
    echo "La contraseña que tenías es demasiado corta para esta versión. Elige otra y ponla después en Snotes."
    PASSWORD=""
  else
    echo "Se mantiene la contraseña ya configurada."
  fi
fi
while [[ -z "$PASSWORD" ]]; do
  # Se lee del terminal: así funciona también con curl … | sudo bash.
  if [[ ! -r /dev/tty ]]; then
    echo "No hay terminal para pedir la contraseña. Ejecuta el instalador desde una ventana de terminal (por SSH, por ejemplo)." >&2
    exit 1
  fi
  read -r -s -p "Elige la contraseña del servidor (12 caracteres o más): " P1 </dev/tty; echo
  read -r -s -p "Repítela: " P2 </dev/tty; echo
  if [[ "$P1" != "$P2" ]]; then echo "No coinciden. Prueba otra vez."; continue; fi
  if [[ ${#P1} -lt 12 ]]; then echo "Demasiado corta: usa al menos 12 caracteres."; continue; fi
  if [[ "$P1" =~ ^[[:space:]] || "$P1" =~ [[:space:]]$ ]]; then echo "Sin espacios al principio ni al final."; continue; fi
  if [[ "$P1" == *[\"\'\\]* || "$P1" =~ [[:cntrl:]] ]]; then echo "Sin comillas ni barras invertidas. Prueba otra vez."; continue; fi
  PASSWORD="$P1"
done
# Al actualizar con otra contraseña (la antigua era corta o llega en SNOTES_PASSWORD), hay que escribirla en Snotes.
PASSWORD_CHANGED=no
if [[ $UPDATING == yes && "$PASSWORD" != "$OLD_PASSWORD" ]]; then PASSWORD_CHANGED=yes; fi
# systemd interpreta comillas y barras invertidas en EnvironmentFile y quita los espacios de los extremos.
for value in "$PASSWORD" "$DAV_USER" "$NAME"; do
  if [[ "$value" == *[\"\'\\]* || "$value" =~ [[:cntrl:]] ]]; then
    echo "El usuario, la contraseña y el nombre no pueden llevar comillas, barras invertidas ni caracteres de control." >&2
    exit 1
  fi
  if [[ "$value" =~ ^[[:space:]] || "$value" =~ [[:space:]]$ ]]; then
    echo "El usuario, la contraseña y el nombre no pueden empezar ni acabar con un espacio." >&2
    exit 1
  fi
done

# ── instalación ─────────────────────────────────────────────────

# Usuario de sistema sin acceso de inicio de sesión
if ! id snotes >/dev/null 2>&1; then
  useradd --system --home-dir "$DATA_DIR" --shell /usr/sbin/nologin snotes
  echo "Usuario de sistema «snotes» creado."
fi

install -d -m 0755 "$INSTALL_DIR"
install -m 0755 "$SRC/snotes_server.py" "$INSTALL_DIR/snotes_server.py"
[[ -f "$SRC/README.md" ]] && install -m 0644 "$SRC/README.md" "$INSTALL_DIR/README.md"
install -d -m 0700 -o snotes -g snotes "$DATA_DIR"
install -d -m 0750 "$CONF_DIR"

# Se reescriben las cinco claves de siempre y se conserva cualquier otra línea (SNOTES_BIND, SNOTES_CERT,
# SNOTES_NO_DISCOVERY…), con sus comentarios.
umask 077
NEW_ENV="$(mktemp "$CONF_DIR/.server.env.XXXXXX")"
{
  echo "SNOTES_DATA=$(current SNOTES_DATA | grep . || echo "$DATA_DIR")"
  echo "SNOTES_PORT=$PORT"
  echo "SNOTES_USER=$DAV_USER"
  echo "SNOTES_PASSWORD=$PASSWORD"
  echo "SNOTES_NAME=$NAME"
  if [[ -f "$ENV_FILE" ]]; then
    grep -vE '^(SNOTES_DATA|SNOTES_PORT|SNOTES_USER|SNOTES_PASSWORD|SNOTES_NAME)=' "$ENV_FILE" || true
  fi
} > "$NEW_ENV"
chmod 600 "$NEW_ENV"
chown root:root "$NEW_ENV"
mv -f "$NEW_ENV" "$ENV_FILE"

install -m 0644 "$SRC/snotes.service" /etc/systemd/system/snotes.service
systemctl daemon-reload
systemctl enable snotes.service >/dev/null 2>&1
# restart y no start: al actualizar, el servidor que ya estaba en marcha pasa a la versión nueva.
systemctl restart snotes.service
sleep 2
if ! systemctl is-active --quiet snotes.service; then
  echo
  echo "El servidor no ha arrancado. Mira qué pasa con:  sudo journalctl -u snotes -n 30" >&2
  exit 1
fi

IP="$(hostname -I 2>/dev/null | awk '{print $1}')"
BIND="$(current SNOTES_BIND)"
LOCAL_ONLY=no
case "$BIND" in 127.*|localhost|::1) LOCAL_ONLY=yes ;; esac
echo
if [[ $PASSWORD_CHANGED == yes ]]; then
  echo "Snotes Server actualizado y en marcha ($VERSION). Tus datos siguen igual; la contraseña es la nueva."
elif [[ $UPDATING == yes ]]; then
  echo "Snotes Server actualizado y en marcha ($VERSION). Tu configuración y tus datos siguen igual."
else
  echo "Snotes Server está en marcha ($VERSION)."
fi
if [[ $LOCAL_ONLY == yes ]]; then
  echo "  Dirección:  solo en este equipo (SNOTES_BIND=$BIND). En Snotes usa la de tu túnel o proxy, con https://."
else
  echo "  Dirección:  http://${IP:-<ip-de-este-equipo>}:$PORT/dav/"
fi
echo "  Usuario:    $DAV_USER"
echo "  Nombre:     $NAME"
echo "  Datos:      $(current SNOTES_DATA)"
echo
if [[ $PASSWORD_CHANGED == yes ]]; then
  echo "En Snotes, en cada dispositivo: Ajustes › Sincronización › Conexiones › Servidor › Editar, y escribe la contraseña nueva en «Contraseña»."
elif [[ $UPDATING == no && $LOCAL_ONLY == no ]]; then
  echo "En Snotes: Ajustes › Sincronización › Conexiones › Servidor › Configurar › Buscar."
fi
if [[ $LOCAL_ONLY == no ]]; then
  echo "Si aún no lo tienes, activa en Snotes el cifrado de extremo a extremo: sin HTTPS, la contraseña del servidor y el tráfico viajan sin cifrar por tu red."
fi
}

# En la misma línea que main: bash no vuelve a leer el archivo, aunque cambie mientras se instala.
main "$@"; exit $?
