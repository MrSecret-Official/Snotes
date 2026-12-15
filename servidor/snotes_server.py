#!/usr/bin/env python3
"""Servidor Snotes: un subconjunto de WebDAV para sincronizar y respaldar Snotes en casa
(Raspberry Pi, NAS o cualquier equipo con Python 3.9+), y edición en directo de notas compartidas
(`/collab/`). Solo usa la biblioteca estándar.

Secret Studios · Desarrollado por MrSecret · © 2026 Secret Studios
"""

from __future__ import annotations

import argparse
import base64
import collections
import email.utils
import errno
import hashlib
import hmac
import html
import ipaddress
import json
import logging
import math
import os
import re
import secrets
import shutil
import signal
import socket
import ssl
import sys
import tempfile
import threading
import time
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import List, Optional, Tuple

VERSION = "1.3.1"
DAV_PREFIX = "/dav/"
DISCOVERY_PORT = 47820
DISCOVERY_QUERY = b"SNOTES?"
CHUNK = 1 << 20
MIN_PASSWORD = 12                  # caracteres como mínimo de la contraseña del servidor

# Intentos fallidos de contraseña, contados para todo el servidor: detrás de un proxy todas las
# peticiones llegan de 127.0.0.1, así que contar por IP no serviría de nada.
AUTH_WINDOW = 60.0                 # segundos que cuenta un fallo
AUTH_FREE = 10                     # fallos en la ventana que se responden sin esperar
AUTH_MAX_DELAY = 5.0               # a partir de ahí, cada fallo espera 1 s, 2 s… hasta este máximo
AUTH_BLOCK = 30                    # con tantos fallos en la ventana, 429 sin comprobar la contraseña

# Edición en directo: protocolo.
COLLAB_PREFIX = "/collab"
COLLAB_DIR = "collab"              # <datos>/collab/<id>/, reservada: WebDAV no la ve
MAX_OP_BODY = 256 * 1024           # cuerpo de POST .../ops
MAX_DOC_UNITS = 4_000_000          # longitud máxima del documento, en unidades UTF-16
MAX_SESSIONS = 16                  # sesiones abiertas por documento
MAX_DOCS = 64                      # documentos por servidor
OPS_PER_SECOND = 20                # operaciones por segundo y sesión
MAX_SNAPSHOT_BODY = 24 * 1024 * 1024  # 4 000 000 unidades caben en 12 MB UTF-8, 16 MB en base64url
MAX_SMALL_BODY = 4096              # join, cursor, invite
MAX_NAME = 1024                    # nombre visible cifrado, en caracteres base64url
_DIGITS = re.compile(r"[0-9]{1,18}")  # str.isdigit() acepta dígitos Unicode («²») que int() no entiende
_CONTROL = {c: "\\x%02x" % c for c in list(range(0x20)) + list(range(0x7F, 0xA0))}
_COLLAB_QUIET = re.compile(r"^/collab/[A-Za-z0-9_-]{43}/(?:ops|cursor|snapshot|events)$")
_COLLAB_ID = re.compile(r"(/collab/)[A-Za-z0-9_-]{43}")  # el id no se anota: une las líneas de un mismo documento
MAX_LOG_BYTES = 8 * 1024 * 1024    # registro de operaciones desde la instantánea, en memoria y en disco
MAX_BEHIND = 500                   # operaciones como mucho entre la base de un cambio y la revisión actual
SESSION_IDLE = 60.0                # segundos sin conexión de eventos antes de cerrar la sesión
PING_INTERVAL = 20.0               # comentario `: ping` en el flujo de eventos
DOC_IDLE = 30 * 24 * 3600          # documento sin sesiones durante 30 días → se borra
SWEEP_INTERVAL = 600.0             # como mucho una limpieza de documentos caducados cada 10 min
CIPHER_MIN = 38                    # nonce (12) + etiqueta (16) = 28 bytes → 38 caracteres base64url
APPLIED_IDS = 1024                 # ids de operación recordados por documento (en memoria), para no aplicar dos veces

_B64URL = re.compile(r"[A-Za-z0-9_-]+")
_TOKEN = re.compile(r"[A-Za-z0-9_-]{43}")
_SHA256_HEX = re.compile(r"[0-9a-f]{64}")
_OP_ID = re.compile(r"[A-Za-z0-9_-]{16,43}")  # id aleatorio que pone la app a cada cambio

log = logging.getLogger("snotes")


class Config:
    def __init__(self, data: Path, user: str, password: Optional[str], max_upload: int,
                 tls: bool, name: str, port: int):
        self.data = data
        self.user = user
        self.password = password
        self.max_upload = max_upload
        self.tls = tls
        self.name = name
        self.port = port


class PathError(Exception):
    pass


def resolve_dav_path(root: Path, url_path: str) -> Path:
    """Convierte una ruta /dav/... en una ruta dentro de `root`. Rechaza cualquier escape."""
    raw = urllib.parse.urlsplit(url_path).path
    if not (raw + "/").startswith(DAV_PREFIX):
        raise PathError("fuera de /dav/")
    rel = urllib.parse.unquote(raw[len(DAV_PREFIX):] if len(raw) >= len(DAV_PREFIX) else "")
    if "\x00" in rel or "\\" in rel:
        raise PathError("carácter no permitido")
    parts = [p for p in rel.split("/") if p not in ("", ".")]
    for p in parts:
        if p == ".." or ":" in p:
            raise PathError("segmento no permitido")
    # La carpeta de la edición en directo es del servidor: WebDAV no la lee ni la cambia.
    if parts and parts[0].rstrip(". ").lower() == COLLAB_DIR:
        raise PathError("carpeta reservada")
    target = root.joinpath(*parts) if parts else root
    resolved = target.resolve()
    root_resolved = root.resolve()
    if resolved != root_resolved and root_resolved not in resolved.parents:
        raise PathError("fuera de la carpeta de datos")
    reserved = root_resolved / COLLAB_DIR
    if resolved == reserved or reserved in resolved.parents:
        raise PathError("carpeta reservada")
    return resolved


def _disk_full(e: BaseException) -> bool:
    """Sin espacio en el disco (o la cuota del usuario agotada)."""
    return isinstance(e, OSError) and e.errno in (errno.ENOSPC, getattr(errno, "EDQUOT", errno.ENOSPC))


class AuthLimiter:
    """Frena a quien prueba contraseñas. Seguro entre hilos; el reloj y la espera se pueden cambiar en las pruebas."""

    def __init__(self, window: float = AUTH_WINDOW, free: int = AUTH_FREE, block: int = AUTH_BLOCK,
                 max_delay: float = AUTH_MAX_DELAY):
        self.window = window
        self.free = free
        self.block = block
        self.max_delay = max_delay
        self.clock = time.monotonic
        self.sleep = time.sleep
        self.lock = threading.Lock()
        self.failures: collections.deque = collections.deque()  # instantes de los fallos, en orden

    def _prune(self, now: float) -> None:
        while self.failures and self.failures[0] <= now - self.window:
            self.failures.popleft()

    def reserve(self) -> Tuple[Optional[float], int]:
        """Antes de comprobar una contraseña. El intento cuenta ya como fallo, para que muchas peticiones a la
        vez no pasen el tope mientras se comprueban. Devuelve (marca, 0) o, si hay demasiados fallos,
        (None, segundos hasta que deje de haberlos)."""
        with self.lock:
            now = self.clock()
            self._prune(now)
            if len(self.failures) >= self.block:
                wait = self.failures[len(self.failures) - self.block] + self.window - now
                return None, max(1, math.ceil(wait))
            self.failures.append(now)
            return now, 0

    def succeeded(self, mark: float) -> None:
        """La contraseña era buena: se quita solo este intento; los fallos de otros siguen contando."""
        with self.lock:
            try:
                self.failures.remove(mark)
            except ValueError:
                pass  # ya había caducado

    def failed(self) -> None:
        """La contraseña era mala: espera antes de responder, más cuantos más fallos recientes haya.
        La espera ocurre fuera del cerrojo y solo en el hilo de esta petición."""
        with self.lock:
            self._prune(self.clock())
            extra = len(self.failures) - self.free
        if extra > 0:
            self.sleep(min(self.max_delay, float(extra)))


def _env_flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "si", "sí", "on")


def http_date(ts: float) -> str:
    return email.utils.formatdate(ts, usegmt=True)


def etag_for(st: os.stat_result) -> str:
    return '"%x-%x"' % (int(st.st_mtime_ns), st.st_size)


# ── edición en directo: operaciones ────────────────────────────
#
# Una operación es una lista de componentes que recorre el documento entero:
#   entero > 0 → conservar n;  entero < 0 → borrar n;  {"i": n, "d": cifrado} → insertar n.
# El servidor solo mira longitudes: `d` es opaco. Por eso dos inserciones seguidas no se pueden
# fundir en una (su texto va cifrado por separado) y se quedan como dos componentes.


class OpError(ValueError):
    pass


def snapshot_max(length: int) -> int:
    """Lo más que puede medir una instantánea cifrada de `length` unidades: UTF-16 (2 bytes por unidad), nonce y
    etiqueta (28), en base64url, con margen. Así una instantánea de longitud 0 no ocupa 24 MB."""
    return min(MAX_SNAPSHOT_BODY, -(-(2 * length + 28) * 4 // 3) + 64)


def is_cipher(value, max_len: int) -> bool:
    """`value` parece un cifrado AES-GCM en base64url sin relleno (nonce + texto + etiqueta)."""
    return (type(value) is str and CIPHER_MIN <= len(value) <= max_len and len(value) % 4 != 1
            and _B64URL.fullmatch(value) is not None)


def _push_retain(out: list, n: int) -> None:
    if out and type(out[-1]) is int and out[-1] > 0:
        out[-1] += n
    else:
        out.append(n)


def _push_delete(out: list, n: int) -> None:
    if out and type(out[-1]) is int and out[-1] < 0:
        out[-1] -= n
    else:
        out.append(-n)


def _push_insert(out: list, comp: dict) -> None:
    # Inserción y borrado juntos: primero la inserción. Solo puede haber un borrado al final.
    if out and type(out[-1]) is int and out[-1] < 0:
        out.insert(len(out) - 1, comp)
    else:
        out.append(comp)


def normalize(op: list) -> list:
    """Quita ceros, junta componentes seguidos del mismo tipo y pone la inserción antes del borrado."""
    out: list = []
    for c in op:
        if type(c) is dict:
            _push_insert(out, c)
        elif c > 0:
            _push_retain(out, c)
        elif c < 0:
            _push_delete(out, -c)
    return out


def check_op(raw, max_cipher: int = MAX_OP_BODY) -> list:
    """Valida la forma de una operación recibida (JSON ya leído) y la devuelve normalizada."""
    if type(raw) is not list:
        raise OpError("la operación no es una lista")
    for c in raw:
        if type(c) is int:
            if c == 0 or abs(c) > MAX_DOC_UNITS:
                raise OpError("componente fuera de rango")
        elif type(c) is dict:
            if set(c) != {"i", "d"}:
                raise OpError("inserción mal formada")
            n = c["i"]
            if type(n) is not int or n <= 0 or n > MAX_DOC_UNITS:
                raise OpError("inserción fuera de rango")
            if not is_cipher(c["d"], max_cipher):
                raise OpError("texto cifrado no válido")
        else:
            raise OpError("componente desconocido")
    return normalize([dict(c) if type(c) is dict else c for c in raw])


def base_length(op: list) -> int:
    """Longitud del documento sobre el que se aplica (conservar + borrar)."""
    return sum(abs(c) for c in op if type(c) is int)


def target_length(op: list) -> int:
    """Longitud del documento tras aplicarla (conservar + insertar)."""
    return sum(c if type(c) is int else c["i"] for c in op if type(c) is dict or c > 0)


def transform(a: list, b: list) -> Tuple[list, list]:
    """Transformación de ot.js: `a` y `b` sobre el mismo documento dan `a'` y `b'` con
    apply(apply(doc, a), b') == apply(apply(doc, b), a'). Si las dos insertan en el mismo sitio,
    va primero `a`: el servidor pasa como `a` lo que ya tiene y como `b` lo que llega."""
    if base_length(a) != base_length(b):
        raise OpError("las operaciones parten de longitudes distintas")
    a2: list = []
    b2: list = []
    x = a[0] if a else None
    y = b[0] if b else None
    ia = ib = 1
    while x is not None or y is not None:
        if type(x) is dict:
            _push_insert(a2, x)
            _push_retain(b2, x["i"])
            x = a[ia] if ia < len(a) else None
            ia += 1
            continue
        if type(y) is dict:
            _push_retain(a2, y["i"])
            _push_insert(b2, y)
            y = b[ib] if ib < len(b) else None
            ib += 1
            continue
        if x is None or y is None:
            raise OpError("las operaciones parten de longitudes distintas")
        if x > 0 and y > 0:
            m = min(x, y)
            _push_retain(a2, m)
            _push_retain(b2, m)
        elif x < 0 and y < 0:
            m = min(-x, -y)
        elif x < 0:
            m = min(-x, y)
            _push_delete(a2, m)
        else:
            m = min(x, -y)
            _push_delete(b2, m)
        x = x - m if x > 0 else x + m
        y = y - m if y > 0 else y + m
        if x == 0:
            x = a[ia] if ia < len(a) else None
            ia += 1
        if y == 0:
            y = b[ib] if ib < len(b) else None
            ib += 1
    return a2, b2


# ── edición en directo: documentos ─────────────────────────────


class CollabError(Exception):
    """Respuesta de error de /collab/. `close` cierra la conexión (cuerpo sin leer o a medias)."""

    def __init__(self, status: int, msg: str = "", headers: Optional[dict] = None, close: bool = False):
        super().__init__(msg)
        self.status = status
        self.msg = msg
        self.headers = headers or {}
        self.close = close


def _reject_constant(name: str):
    raise ValueError("constante no permitida")


def _no_duplicates(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("clave repetida")
        out[k] = v
    return out


def parse_json(data: bytes):
    """JSON estricto: UTF-8 válido, sin claves repetidas ni NaN/Infinity."""
    return json.loads(data.decode("utf-8"), object_pairs_hook=_no_duplicates,
                      parse_constant=_reject_constant)


def _dumps(obj) -> bytes:
    return json.dumps(obj, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def _is_int(v, lo: int, hi: int) -> bool:
    return type(v) is int and lo <= v <= hi


def new_token() -> str:
    """32 bytes aleatorios en base64url sin relleno (43 caracteres)."""
    return base64.urlsafe_b64encode(secrets.token_bytes(32)).rstrip(b"=").decode("ascii")


def token_hash(token: str) -> Optional[str]:
    """SHA-256 (hex) de los 32 bytes de un token o secreto en base64url; None si no lo es."""
    if not _TOKEN.fullmatch(token):
        return None
    raw = base64.urlsafe_b64decode(token + "=")
    return hashlib.sha256(raw).hexdigest() if len(raw) == 32 else None


def _atomic_write(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _check_meta(meta, doc_id: str) -> bool:
    return (type(meta) is dict and meta.get("id") == doc_id
            and type(meta.get("invite")) is str and _SHA256_HEX.fullmatch(meta["invite"]) is not None
            and type(meta.get("owner")) is str and _SHA256_HEX.fullmatch(meta["owner"]) is not None
            and type(meta.get("seen")) in (int, float))


class CollabSession:
    """Una persona dentro de un documento. Solo vive en memoria: tras reiniciar, hay que volver a unirse."""

    def __init__(self, token_sha: str, by: str, name: str):
        self.hash = token_sha
        self.by = by                      # identificador corto que ven los demás
        self.name = name                  # nombre visible cifrado
        self.streams = 0                  # conexiones de eventos abiertas
        self.stream_gen = 0               # la conexión de eventos más reciente sustituye a las anteriores
        self.last_active = time.monotonic()
        self.ended: Optional[str] = None  # "leave", "expire" o "closed" (documento borrado o invitación nueva)
        self.op_times: collections.deque = collections.deque(maxlen=OPS_PER_SECOND)
        self.cursor_times: collections.deque = collections.deque(maxlen=OPS_PER_SECOND)


class CollabDoc:
    """Un documento compartido. Todo su estado se toca con `cond` tomado."""

    def __init__(self, store: "CollabStore", doc_id: str, meta: dict, snap_rev: int, snap_length: int,
                 ops: List[Tuple[str, bytes]], lengths: List[int]):
        self.store = store
        self.id = doc_id
        self.path = store.root / doc_id
        self.cond = threading.Condition()
        self.invite: str = meta["invite"]
        self.owner: str = meta["owner"]
        self.created = meta.get("created", meta["seen"])
        self.seen = meta["seen"]
        self.snap_rev = snap_rev
        self.ops = ops            # [(by, evento JSON)]; ops[k] lleva de la rev snap_rev+k a snap_rev+k+1
        self.lengths = lengths    # lengths[k]: longitud en la rev snap_rev+k
        self.log_bytes = sum(len(line) + 1 for _, line in ops)
        self.sessions: List[CollabSession] = []
        self.transient: collections.deque = collections.deque(maxlen=256)  # (seq, tipo, datos, excluida)
        self.seq = 0
        self.deleted = False
        # id de operación → revisión en que se aplicó. Un reenvío del mismo cambio (la respuesta se perdió) no se
        # aplica otra vez; y quien vuelve a unirse sabe si lo suyo llegó, aunque ya esté dentro de una instantánea.
        self.applied: collections.OrderedDict = collections.OrderedDict()

    @property
    def rev(self) -> int:
        return self.snap_rev + len(self.ops)

    def length_at(self, rev: int) -> int:
        return self.lengths[rev - self.snap_rev]

    def op_from(self, rev: int) -> list:
        """La operación que lleva de `rev` a `rev + 1`."""
        return json.loads(self.ops[rev - self.snap_rev][1])["op"]

    def save_meta(self) -> None:
        _atomic_write(self.path / "meta.json", _dumps({
            "v": 1, "id": self.id, "invite": self.invite, "owner": self.owner, "rev": self.rev,
            "length": self.lengths[-1], "snapshot": self.snap_rev, "created": self.created,
            "seen": self.seen,
        }))

    def find_session(self, sha: Optional[str]) -> Optional[CollabSession]:
        if sha is None:
            return None
        found = None
        for s in self.sessions:  # sin cortar el bucle: el tiempo no depende de cuál coincide
            if hmac.compare_digest(s.hash, sha):
                found = s
        return found

    def people_json(self) -> bytes:
        return _dumps([{"by": s.by, "name": s.name} for s in self.sessions])

    def broadcast(self, kind: str, data: bytes, exclude: Optional[CollabSession] = None) -> None:
        self.seq += 1
        self.transient.append((self.seq, kind, data, exclude))
        self.cond.notify_all()

    def _sessions_changed(self) -> None:
        self.broadcast("people", self.people_json())
        if not self.sessions:
            self.seen = time.time()
            try:
                self.save_meta()
            except OSError:
                log.warning("No se pudo guardar el estado de un documento compartido.")

    def end_session(self, session: CollabSession, reason: str) -> None:
        session.ended = reason
        if session in self.sessions:
            self.sessions.remove(session)
            self._sessions_changed()

    def expire_sessions(self) -> None:
        now = time.monotonic()
        stale = [s for s in self.sessions
                 if s.streams == 0 and now - s.last_active > self.store.session_idle]
        for s in stale:
            s.ended = "expire"
            self.sessions.remove(s)
        if stale:
            self._sessions_changed()

    def close_all(self) -> None:
        """Cierra todas las sesiones: sus flujos de eventos reciben `closed`."""
        for s in self.sessions:
            s.ended = "closed"
        self.sessions.clear()
        self.seen = time.time()
        self.cond.notify_all()


class CollabStore:
    """Documentos de la edición en directo en <datos>/collab/<id>/: meta.json, snapshot.json y ops.jsonl."""

    session_idle = SESSION_IDLE
    ping_interval = PING_INTERVAL
    doc_idle = DOC_IDLE

    def __init__(self, data: Path):
        self.root = data / COLLAB_DIR
        self.lock = threading.Lock()   # orden de bloqueo: primero este, después el `cond` de un documento
        self.docs: dict = {}           # documentos cargados en memoria
        self.known: set = set()        # todos los documentos en disco
        self.closing = False
        self._last_sweep = time.monotonic()
        self._scan()

    # ── disco ───────────────────────────────────────────────────

    def _scan(self) -> None:
        """Al arrancar: localiza los documentos y borra los caducados y los que quedaron a medio crear."""
        if not self.root.is_dir():
            return
        now = time.time()
        for entry in self.root.iterdir():
            if not entry.is_dir() or not _TOKEN.fullmatch(entry.name):
                continue
            meta_path = entry / "meta.json"
            if not meta_path.is_file():
                shutil.rmtree(entry, ignore_errors=True)
                continue
            try:
                meta = parse_json(meta_path.read_bytes())
            except (OSError, ValueError):
                log.warning("Documento compartido ilegible: se deja como está.")
                continue
            if not _check_meta(meta, entry.name):
                log.warning("Documento compartido ilegible: se deja como está.")
                continue
            if now - meta["seen"] > self.doc_idle:
                shutil.rmtree(entry, ignore_errors=True)
                log.info("Documento compartido sin uso en 30 días: borrado.")
                continue
            self.known.add(entry.name)

    def _load(self, doc_id: str) -> CollabDoc:
        path = self.root / doc_id
        meta = parse_json((path / "meta.json").read_bytes())
        if not _check_meta(meta, doc_id):
            raise ValueError("meta.json no válido")
        snap = parse_json((path / "snapshot.json").read_bytes())
        if not (type(snap) is dict and _is_int(snap.get("rev"), 0, 1 << 62)
                and _is_int(snap.get("length"), 0, MAX_DOC_UNITS)):
            raise ValueError("snapshot.json no válido")
        snap_rev = snap["rev"]
        ops: List[Tuple[str, bytes]] = []
        lengths = [snap["length"]]
        dirty = False
        ops_path = path / "ops.jsonl"
        if ops_path.is_file():
            with ops_path.open("rb") as f:
                for line in f:
                    # Una línea a medias (corte de luz) o incoherente termina el registro.
                    if not line.endswith(b"\n"):
                        dirty = True
                        break
                    line = line[:-1]
                    try:
                        e = parse_json(line)
                        rev = e["rev"]
                        if type(rev) is not int:
                            raise ValueError
                        if rev <= snap_rev:  # anterior a la instantánea: quedó al podar a medias
                            dirty = True
                            continue
                        op = check_op(e["op"])
                        if (rev != snap_rev + len(ops) + 1 or base_length(op) != lengths[-1]
                                or type(e["by"]) is not str):
                            raise ValueError
                    except (ValueError, KeyError, TypeError):
                        dirty = True
                        break
                    ops.append((e["by"], line))
                    lengths.append(target_length(op))
        else:
            dirty = True
        if dirty:
            _atomic_write(ops_path, b"".join(line + b"\n" for _, line in ops))
        return CollabDoc(self, doc_id, meta, snap_rev, snap["length"], ops, lengths)

    def _remove_locked(self, doc: CollabDoc) -> None:
        """Con `self.lock` y `doc.cond` tomados."""
        self.docs.pop(doc.id, None)
        self.known.discard(doc.id)
        doc.deleted = True
        doc.close_all()
        shutil.rmtree(doc.path, ignore_errors=True)

    # ── operaciones del almacén ────────────────────────────────

    def sweep(self, force: bool = False) -> None:
        """Cierra sesiones caducadas y borra documentos sin sesiones durante 30 días.
        Se llama al crear y al unirse: no hay ningún hilo de sondeo."""
        with self.lock:
            now_mono = time.monotonic()
            if not force and now_mono - self._last_sweep < SWEEP_INTERVAL:
                return
            self._last_sweep = now_mono
            now = time.time()
            for doc_id in list(self.known):
                doc = self.docs.get(doc_id)
                if doc is not None:
                    with doc.cond:
                        doc.expire_sessions()
                        if not doc.sessions and now - doc.seen > self.doc_idle:
                            self._remove_locked(doc)
                            log.info("Documento compartido sin uso en 30 días: borrado.")
                    continue
                path = self.root / doc_id
                try:
                    meta = parse_json((path / "meta.json").read_bytes())
                    expired = _check_meta(meta, doc_id) and now - meta["seen"] > self.doc_idle
                except (OSError, ValueError):
                    expired = False
                if expired:
                    self.known.discard(doc_id)
                    shutil.rmtree(path, ignore_errors=True)
                    log.info("Documento compartido sin uso en 30 días: borrado.")

    def create(self, invite: str, length: int, snapshot: str) -> Tuple[str, str]:
        self.sweep()
        with self.lock:
            if len(self.known) >= MAX_DOCS:
                raise CollabError(507, "Se ha alcanzado el máximo de documentos compartidos.")
            doc_id = new_token()
            while doc_id in self.known or (self.root / doc_id).exists():
                doc_id = new_token()
            owner = new_token()
            path = self.root / doc_id
            try:
                if not self.root.is_dir():
                    self.root.mkdir(parents=True, exist_ok=True)
                    try:
                        os.chmod(self.root, 0o700)
                    except OSError:
                        pass
                path.mkdir(mode=0o700)
                _atomic_write(path / "snapshot.json", _dumps({"rev": 0, "length": length, "data": snapshot}))
                _atomic_write(path / "ops.jsonl", b"")
                now = time.time()
                meta = {"id": doc_id, "invite": invite, "owner": token_hash(owner), "created": now,
                        "seen": now}
                doc = CollabDoc(self, doc_id, meta, 0, length, [], [length])
                doc.save_meta()  # el último: sin meta.json, la carpeta se descarta al arrancar
            except OSError:
                shutil.rmtree(path, ignore_errors=True)
                log.warning("No se pudo crear un documento compartido.")
                raise CollabError(500, "No se pudo guardar el documento.")
            self.docs[doc_id] = doc
            self.known.add(doc_id)
        log.info("Documento compartido creado.")
        return doc_id, owner

    def get(self, doc_id: str) -> CollabDoc:
        with self.lock:
            doc = self.docs.get(doc_id)
            if doc is not None:
                return doc
            if doc_id not in self.known:
                raise CollabError(404, "No existe.")
            try:
                doc = self._load(doc_id)
            except (OSError, ValueError, KeyError, TypeError):
                log.warning("Documento compartido ilegible.")
                raise CollabError(500, "No se pudo leer el documento.")
            self.docs[doc_id] = doc
            return doc

    def delete(self, doc: CollabDoc) -> None:
        with self.lock:
            with doc.cond:
                if not doc.deleted:
                    self._remove_locked(doc)
        log.info("Documento compartido borrado.")

    def close(self) -> None:
        """Al apagar: los flujos de eventos terminan."""
        with self.lock:
            self.closing = True
            docs = list(self.docs.values())
        for doc in docs:
            with doc.cond:
                doc.cond.notify_all()


class Handler(BaseHTTPRequestHandler):
    # Sin número de versión ni de Python en la cabecera Server: no se le dice a nadie qué fallos buscar.
    server_version = "SnotesServer"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    # Sin datos durante este tiempo, la conexión se cierra: una conexión muda no ocupa un hilo
    # para siempre. Con TLS cubre también el saludo, que se hace en el hilo de la conexión.
    timeout = 60
    cfg: Config  # se asigna al crear el servidor
    collab: CollabStore  # ídem
    auth_limiter: AuthLimiter  # ídem

    # ── utilidades ──────────────────────────────────────────────

    def version_string(self) -> str:
        return self.server_version  # la de la biblioteca añadiría un espacio y sys_version

    def log_message(self, fmt: str, *args) -> None:  # sin credenciales ni cuerpos
        log.info("%s %s", self.address_string(), _COLLAB_ID.sub(r"\1…", fmt % args).translate(_CONTROL))

    def log_request(self, code="-", size="-") -> None:
        # Edición en directo: cada pulsación y cada movimiento de cursor serían una línea con IP y hora, el ritmo
        # de escritura de cada persona guardado durante semanas. Lo que va bien de ops, cursor, snapshot y events
        # solo se anota en modo de depuración; crear, unirse, salir, cambiar la invitación, borrar y los errores, sí.
        try:
            ok = 200 <= int(code) < 300
        except (TypeError, ValueError):
            ok = False
        if ok and _COLLAB_QUIET.match(urllib.parse.urlsplit(self.path).path):
            log.debug("%s %s %s", self.address_string(),
                      _COLLAB_ID.sub(r"\1…", self.requestline).translate(_CONTROL), code)
            return
        super().log_request(code, size)

    def _send(self, status: int, body: bytes = b"", ctype: str = "text/plain; charset=utf-8",
              headers: Optional[dict] = None) -> None:
        self.send_response(status)
        if body or status not in (204, 304):
            self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if body and self.command != "HEAD":
            self.wfile.write(body)

    def _error(self, status: int, msg: str = "") -> None:
        self._send(status, (msg or HTTPStatus(status).phrase).encode("utf-8"))

    def _discard(self, remaining: int, limit: int) -> None:
        """Lee y tira `remaining` bytes del cuerpo, para que el cliente reciba la respuesta y no un reinicio
        de la conexión. Si pasan de `limit`, o el cuerpo se corta, la conexión se cierra al responder."""
        if remaining > limit:
            self.close_connection = True
            return
        while remaining > 0:
            chunk = self.rfile.read(min(CHUNK, remaining))
            if not chunk:
                self.close_connection = True
                return
            remaining -= len(chunk)

    def _drain(self) -> None:
        """Descarta el cuerpo de una petición rechazada para mantener viva la conexión."""
        length = self.headers.get("Content-Length")
        if length and _DIGITS.fullmatch(length):
            self._discard(int(length), 64 * CHUNK)

    def _credentials_ok(self) -> bool:
        header = self.headers.get("Authorization", "")
        if not header.startswith("Basic "):
            return False
        try:
            decoded = base64.b64decode(header[6:].strip(), validate=True).decode("utf-8")
        except Exception:
            return False
        user, sep, password = decoded.partition(":")
        if not sep:
            return False
        ok_user = hmac.compare_digest(user.encode("utf-8"), self.cfg.user.encode("utf-8"))
        ok_pass = hmac.compare_digest(password.encode("utf-8"), self.cfg.password.encode("utf-8"))
        return ok_user and ok_pass

    def _auth_refusal(self) -> Optional[Tuple[int, bytes, dict]]:
        """None si la petición puede pasar; si no, (estado, cuerpo, cabeceras) de la respuesta.
        Sin cabecera Authorization no hay intento que contar: muchos clientes WebDAV preguntan primero así.
        Con demasiados fallos recientes, 429 sin mirar la contraseña; un fallo espera antes de su 401."""
        if self.cfg.password is None:
            return None
        challenge = {"WWW-Authenticate": 'Basic realm="Snotes", charset="UTF-8"'}
        if self.headers.get("Authorization") is None:
            return 401, "Se necesita autenticarse.".encode("utf-8"), challenge
        mark, retry_after = self.auth_limiter.reserve()
        if mark is None:
            return (429, "Demasiados intentos. Espera un minuto.".encode("utf-8"),
                    {"Retry-After": str(retry_after)})
        if self._credentials_ok():
            self.auth_limiter.succeeded(mark)
            return None
        self.auth_limiter.failed()
        return 401, "Se necesita autenticarse.".encode("utf-8"), challenge

    def _guard(self) -> Optional[Path]:
        """Autenticación y resolución de ruta comunes. Devuelve None si ya respondió."""
        raw = urllib.parse.urlsplit(self.path).path
        if not (raw + "/").startswith(DAV_PREFIX):
            self._drain()
            self._error(404, "No encontrado.")
            return None
        refusal = self._auth_refusal()
        if refusal is not None:
            self._drain()
            status, body, headers = refusal
            self._send(status, body, headers=headers)
            return None
        try:
            return resolve_dav_path(self.cfg.data, self.path)
        except PathError:
            self._drain()
            self._error(403, "Ruta no permitida.")
            return None

    def _href(self, path: Path) -> str:
        rel = path.relative_to(self.cfg.data.resolve()).as_posix()
        href = DAV_PREFIX + ("" if rel == "." else urllib.parse.quote(rel))
        if path.is_dir() and not href.endswith("/"):
            href += "/"
        return href

    # ── edición en directo (/collab/) ───────────────────────────

    _COLLAB_ROUTES = {
        "join": "POST", "ops": "POST", "cursor": "POST", "events": "GET", "snapshot": "PUT",
        "invite": "POST", "leave": "POST",
    }

    def _is_collab(self) -> bool:
        path = urllib.parse.urlsplit(self.path).path
        return path == COLLAB_PREFIX or path.startswith(COLLAB_PREFIX + "/")

    def _collab(self) -> None:
        """Atiende /collab/. Ningún dato de la petición se usa en una ruta de disco sin validar."""
        self._body_read = False
        try:
            if self.headers.get("Origin") is not None:
                raise CollabError(403, "No se admiten peticiones desde una web.")
            parts = urllib.parse.urlsplit(self.path).path.split("/")[1:]
            method = self.command
            if len(parts) == 1:
                if method != "POST":
                    raise CollabError(405, headers={"Allow": "POST"})
                self._collab_create()
                return
            doc_id = parts[1]
            if len(parts) > 3 or not _TOKEN.fullmatch(doc_id):
                raise CollabError(404, "No existe.")
            if len(parts) == 2:
                if method != "DELETE":
                    raise CollabError(405, headers={"Allow": "DELETE"})
                self._collab_delete(doc_id)
                return
            action = parts[2]
            allowed = self._COLLAB_ROUTES.get(action)
            if allowed is None:
                raise CollabError(404, "No existe.")
            if method != allowed:
                raise CollabError(405, headers={"Allow": allowed})
            if action == "join":
                self.collab.sweep()
            getattr(self, "_collab_" + action)(self.collab.get(doc_id))
        except CollabError as e:
            if e.close:
                self.close_connection = True
            elif not self._body_read:
                self._drain()
            headers = dict(e.headers)
            headers["Cache-Control"] = "no-store"
            self._send(e.status, (e.msg or HTTPStatus(e.status).phrase).encode("utf-8"), headers=headers)

    def _reply(self, status: int, body: Optional[bytes] = None) -> None:
        if body is None:
            self._send(status, headers={"Cache-Control": "no-store"})
        else:
            self._send(status, body, "application/json; charset=utf-8", headers={"Cache-Control": "no-store"})

    def _read_json(self, limit: int) -> dict:
        """Cuerpo JSON con Content-Length obligatorio y tope de tamaño."""
        if "chunked" in self.headers.get("Transfer-Encoding", "").lower():
            raise CollabError(411, "Se necesita Content-Length.", close=True)
        length = self.headers.get("Content-Length")
        if length is None or not _DIGITS.fullmatch(length):
            raise CollabError(411, "Se necesita Content-Length.", close=True)
        size = int(length)
        if size > limit:
            raise CollabError(413, "El cuerpo supera el tamaño máximo.")  # se descarta con _drain
        data = self.rfile.read(size)
        self._body_read = True
        if len(data) != size:
            raise CollabError(400, "Cuerpo incompleto.", close=True)
        try:
            body = parse_json(data)
        except (ValueError, RecursionError):
            raise CollabError(400, "JSON no válido.")
        if type(body) is not dict:
            raise CollabError(400, "Se esperaba un objeto JSON.")
        return body

    def _auth_hash(self, scheme: str) -> Optional[str]:
        header = self.headers.get("Authorization", "")
        prefix = scheme + " "
        if not header.startswith(prefix):
            return None
        return token_hash(header[len(prefix):].strip())

    def _session(self, doc: CollabDoc) -> CollabSession:
        """Con `doc.cond` tomado: la sesión de `Authorization: Session <token>`."""
        if doc.deleted:
            raise CollabError(404, "No existe.")
        session = doc.find_session(self._auth_hash("Session"))
        if session is None:
            raise CollabError(401, "Sesión no válida.")
        return session

    def _owner(self, doc: CollabDoc) -> None:
        sha = self._auth_hash("Owner")
        if doc.deleted:
            raise CollabError(404, "No existe.")
        if sha is None or not hmac.compare_digest(sha, doc.owner):
            raise CollabError(401, "No autorizado.")

    @staticmethod
    def _rate(times: collections.deque) -> None:
        now = time.monotonic()
        if len(times) == times.maxlen and now - times[0] < 1.0:
            raise CollabError(429, "Demasiadas peticiones.", headers={"Retry-After": "1"})
        times.append(now)

    def _collab_create(self) -> None:
        refusal = self._auth_refusal()
        if refusal is not None:
            status, body, headers = refusal
            raise CollabError(status, body.decode("utf-8"), headers=headers)
        body = self._read_json(MAX_SNAPSHOT_BODY)
        invite, length, snapshot = body.get("invite"), body.get("length"), body.get("snapshot")
        if type(invite) is not str or not _SHA256_HEX.fullmatch(invite):
            raise CollabError(400, "Invitación no válida.")
        if not _is_int(length, 0, MAX_DOC_UNITS):
            raise CollabError(400, "Longitud no válida.")
        if not is_cipher(snapshot, snapshot_max(length)):
            raise CollabError(400, "Instantánea no válida.")
        doc_id, owner = self.collab.create(invite, length, snapshot)
        self._reply(201, _dumps({"id": doc_id, "owner": owner, "rev": 0}))

    @staticmethod
    def _op_id(raw) -> Optional[str]:
        if raw is None:
            return None
        if type(raw) is not str or not _OP_ID.fullmatch(raw):
            raise CollabError(400, "Identificador de cambio no válido.")
        return raw

    def _collab_join(self, doc: CollabDoc) -> None:
        invite = self._auth_hash("Invite")
        body = self._read_json(MAX_SMALL_BODY)
        name = body.get("name")
        if not is_cipher(name, MAX_NAME):
            raise CollabError(400, "Nombre no válido.")
        pending = self._op_id(body.get("pending"))
        with doc.cond:
            if doc.deleted:
                raise CollabError(404, "No existe.")
            if invite is None or not hmac.compare_digest(invite, doc.invite):
                raise CollabError(401, "Invitación no válida.")
            doc.expire_sessions()
            if len(doc.sessions) >= MAX_SESSIONS:
                raise CollabError(429, "Ya hay demasiadas personas en este documento.",
                                  headers={"Retry-After": str(int(self.collab.session_idle))})
            token = new_token()
            used = {s.by for s in doc.sessions}
            by = secrets.token_urlsafe(6)
            while by in used:
                by = secrets.token_urlsafe(6)
            session = CollabSession(token_hash(token), by, name)
            try:
                snapshot = (doc.path / "snapshot.json").read_bytes()
            except OSError:
                raise CollabError(500, "No se pudo leer el documento.")
            doc.sessions.append(session)
            doc.seen = time.time()
            try:
                doc.save_meta()
            except OSError:
                log.warning("No se pudo guardar el estado de un documento compartido.")
            rev = doc.rev
            ops = [line for _, line in doc.ops]
            people = doc.people_json()
            applied = doc.applied.get(pending) if pending is not None else None
            doc.broadcast("people", people)
        self._reply(200, b"".join((
            b'{"session":', _dumps(token), b',"by":', _dumps(by), b',"rev":', str(rev).encode("ascii"),
            b',"snapshot":', snapshot.strip(), b',"ops":[', b",".join(ops), b'],"people":', people,
            b',"ids":true', b'' if applied is None else b',"applied":' + str(applied).encode("ascii"), b"}",
        )))

    def _collab_ops(self, doc: CollabDoc) -> None:
        with doc.cond:
            self._session(doc)
        body = self._read_json(MAX_OP_BODY)
        base = body.get("rev")
        if not _is_int(base, 0, 1 << 62):
            raise CollabError(400, "Revisión no válida.")
        try:
            op = check_op(body.get("op"))
        except OpError:
            raise CollabError(400, "Operación no válida.")
        op_id = self._op_id(body.get("id"))
        with doc.cond:
            session = self._session(doc)
            done = doc.applied.get(op_id) if op_id is not None else None
            if done is not None:
                # Ya se aplicó (la respuesta se perdió o es un reenvío): se contesta igual, sin aplicarlo otra vez.
                rev = done
            else:
                rev = self._apply_op(doc, session, base, op)
                if op_id is not None:
                    doc.applied[op_id] = rev
                    while len(doc.applied) > APPLIED_IDS:
                        doc.applied.popitem(last=False)
        self._reply(200, _dumps({"rev": rev}))

    def _apply_op(self, doc: CollabDoc, session: CollabSession, base: int, op: list) -> int:
        """Con `doc.cond` tomado: transforma y publica la operación. Devuelve su revisión."""
        if base < doc.snap_rev or base > doc.rev:
            raise CollabError(409, "La revisión ya no está en el servidor: vuelve a unirte.")
        if base_length(op) != doc.length_at(base):
            raise CollabError(400, "La operación no encaja con el documento en esa revisión.")
        self._rate(session.op_times)
        # Antes de transformar: con el registro lleno o una base muy atrasada, transformar contra todo
        # dejaría el documento bloqueado (y la CPU ocupada) para nadie.
        if doc.log_bytes > MAX_LOG_BYTES:
            raise CollabError(503, "Falta una instantánea del documento.", headers={"Retry-After": "5"})
        if doc.rev - base > MAX_BEHIND:
            raise CollabError(409, "El cambio llega demasiado atrasado: vuelve a unirte.")
        # Lo que ya está en el servidor va primero: se transforma lo recibido contra cada operación
        # publicada desde `base`.
        for r in range(base, doc.rev):
            op = transform(doc.op_from(r), op)[1]
        new_length = target_length(op)
        if new_length > MAX_DOC_UNITS:
            raise CollabError(413, "El documento supera el tamaño máximo.")
        rev = doc.rev + 1
        line = _dumps({"rev": rev, "op": op, "by": session.by})
        # Se añade al final sin fsync por operación (una tarjeta SD no aguanta cientos por segundo): un
        # corte de luz puede perder los últimos segundos, y al cargar se descarta una línea a medias.
        try:
            with (doc.path / "ops.jsonl").open("ab") as f:
                f.write(line + b"\n")
        except OSError:
            log.warning("No se pudo guardar una operación de un documento compartido.")
            raise CollabError(500, "No se pudo guardar la operación.")
        doc.ops.append((session.by, line))
        doc.lengths.append(new_length)
        doc.log_bytes += len(line) + 1
        doc.cond.notify_all()
        return rev

    def _collab_cursor(self, doc: CollabDoc) -> None:
        with doc.cond:
            self._session(doc)
        body = self._read_json(MAX_SMALL_BODY)
        rev, anchor, head = body.get("rev"), body.get("a"), body.get("h")
        if not (_is_int(rev, 0, 1 << 62) and _is_int(anchor, 0, MAX_DOC_UNITS)
                and _is_int(head, 0, MAX_DOC_UNITS)):
            raise CollabError(400, "Cursor no válido.")
        with doc.cond:
            session = self._session(doc)
            if rev > doc.rev:
                raise CollabError(409, "Revisión desconocida: vuelve a unirte.")
            self._rate(session.cursor_times)
            doc.broadcast("cursor", _dumps({"by": session.by, "rev": rev, "a": anchor, "h": head}),
                          exclude=session)
        self._reply(204)

    def _collab_snapshot(self, doc: CollabDoc) -> None:
        with doc.cond:
            self._session(doc)
        body = self._read_json(MAX_SNAPSHOT_BODY)
        rev, length, data = body.get("rev"), body.get("length"), body.get("data")
        if not (_is_int(rev, 0, 1 << 62) and _is_int(length, 0, MAX_DOC_UNITS)
                and is_cipher(data, snapshot_max(length))):
            raise CollabError(400, "Instantánea no válida.")
        with doc.cond:
            session = self._session(doc)
            if rev < doc.snap_rev or rev > doc.rev:
                raise CollabError(409, "Hay una instantánea más reciente o la revisión no existe.")
            if length != doc.length_at(rev):
                raise CollabError(400, "La longitud no coincide con el documento en esa revisión.")
            self._rate(session.op_times)
            keep = rev - doc.snap_rev
            remaining = doc.ops[keep:]
            try:
                _atomic_write(doc.path / "snapshot.json", _dumps({"rev": rev, "length": length, "data": data}))
                _atomic_write(doc.path / "ops.jsonl", b"".join(line + b"\n" for _, line in remaining))
            except OSError:
                log.warning("No se pudo guardar la instantánea de un documento compartido.")
                raise CollabError(500, "No se pudo guardar la instantánea.")
            doc.ops = remaining
            doc.lengths = doc.lengths[keep:]
            doc.snap_rev = rev
            doc.log_bytes = sum(len(line) + 1 for _, line in remaining)
            try:
                doc.save_meta()
            except OSError:
                log.warning("No se pudo guardar el estado de un documento compartido.")
            doc.cond.notify_all()
        self._reply(204)

    def _collab_invite(self, doc: CollabDoc) -> None:
        with doc.cond:
            self._owner(doc)
        body = self._read_json(MAX_SMALL_BODY)
        invite = body.get("invite")
        if type(invite) is not str or not _SHA256_HEX.fullmatch(invite):
            raise CollabError(400, "Invitación no válida.")
        with doc.cond:
            self._owner(doc)
            doc.invite = invite
            doc.close_all()
            try:
                doc.save_meta()
            except OSError:
                log.warning("No se pudo guardar el estado de un documento compartido.")
                raise CollabError(500, "No se pudo guardar la invitación.")
        log.info("Invitación de un documento compartido cambiada.")
        self._reply(204)

    def _collab_delete(self, doc_id: str) -> None:
        doc = self.collab.get(doc_id)
        with doc.cond:
            self._owner(doc)
        self._drain()
        self.collab.delete(doc)
        self._reply(204)

    def _collab_leave(self, doc: CollabDoc) -> None:
        with doc.cond:
            session = self._session(doc)
            doc.end_session(session, "leave")
        self._drain()
        self._reply(204)

    def _collab_events(self, doc: CollabDoc) -> None:
        """Server-Sent Events: primero las operaciones posteriores a `since`, después en directo.
        El autor de una operación también la recibe, con su `by`: esa es su confirmación en orden."""
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query, keep_blank_values=True)
        since_raw = query.get("since", [])
        if len(since_raw) > 1 or (since_raw and not _DIGITS.fullmatch(since_raw[0])):
            raise CollabError(400, "`since` no válido.")
        with doc.cond:
            session = self._session(doc)
            since = int(since_raw[0]) if since_raw else doc.rev
            if since < doc.snap_rev or since > doc.rev:
                raise CollabError(409, "La revisión ya no está en el servidor: vuelve a unirte.")
            session.streams += 1
            session.stream_gen += 1
            gen = session.stream_gen
            doc.cond.notify_all()  # una conexión anterior de la misma sesión termina
            sent_rev = since
            sent_seq = doc.seq
        self._drain()
        self.close_connection = True
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            first = True
            while True:
                chunks: List[bytes] = []
                end: Optional[str] = None
                deadline = time.monotonic() + self.collab.ping_interval
                with doc.cond:
                    while True:
                        if self.collab.closing or session.stream_gen != gen or sent_rev < doc.snap_rev:
                            end = "stop"
                        elif doc.deleted or session.ended == "closed":
                            end = "closed"
                        elif session.ended:
                            end = "stop"
                        if end != "stop" and not doc.deleted:
                            if doc.rev > sent_rev:
                                for _, line in doc.ops[sent_rev - doc.snap_rev:]:
                                    chunks.append(b"event: op\ndata: " + line + b"\n\n")
                                sent_rev = doc.rev
                            missed = bool(doc.transient) and doc.transient[0][0] > sent_seq + 1
                            if first or missed:
                                chunks.append(b"event: people\ndata: " + doc.people_json() + b"\n\n")
                                first = False
                            for seq, kind, data, exclude in doc.transient:
                                if seq > sent_seq and exclude is not session and not (missed and kind == "people"):
                                    chunks.append(b"event: " + kind.encode("ascii") + b"\ndata: " + data + b"\n\n")
                            sent_seq = doc.seq
                        if end or chunks:
                            break
                        remaining = deadline - time.monotonic()
                        if remaining <= 0:
                            doc.expire_sessions()  # quien sigue conectado barre a quien se fue
                            chunks.append(b": ping\n\n")
                            break
                        doc.cond.wait(remaining)
                if end == "closed":
                    chunks.append(b"event: closed\ndata: {}\n\n")
                for chunk in chunks:  # por trozos: sin copiar todo el registro de golpe
                    self.wfile.write(chunk)
                if chunks:
                    self.wfile.flush()
                if end:
                    break
        except (OSError, ValueError):
            pass  # la otra parte cerró
        finally:
            with doc.cond:
                session.streams -= 1
                session.last_active = time.monotonic()

    # ── métodos ─────────────────────────────────────────────────

    def do_OPTIONS(self) -> None:
        if self._is_collab():
            self._collab()
            return
        # Como el resto de métodos: 404 fuera de /dav/ y contraseña dentro. La app no usa OPTIONS, y los
        # clientes WebDAV que lo mandan sin credenciales repiten con ellas tras el 401.
        if self._guard() is None:
            return
        self._drain()
        self._send(200, headers={
            "DAV": "1",
            "Allow": "OPTIONS, GET, HEAD, PUT, DELETE, PROPFIND, MKCOL, MOVE",
            "MS-Author-Via": "DAV",
        })

    def do_GET(self) -> None:
        if self._is_collab():
            self._collab()
            return
        target = self._guard()
        if target is None:
            return
        if target.is_dir():
            self._error(405, "Es una carpeta.")
            return
        if not target.is_file():
            self._error(404, "No existe.")
            return
        st = target.stat()
        etag = etag_for(st)
        if self.headers.get("If-None-Match") == etag:
            self._send(304, headers={"ETag": etag})
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(st.st_size))
        self.send_header("Last-Modified", http_date(st.st_mtime))
        self.send_header("ETag", etag)
        self.end_headers()
        if self.command == "HEAD":
            return
        with target.open("rb") as f:
            shutil.copyfileobj(f, self.wfile, CHUNK)

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_PUT(self) -> None:
        if self._is_collab():
            self._collab()
            return
        target = self._guard()
        if target is None:
            return
        if target == self.cfg.data.resolve() or target.is_dir():
            self._drain()
            self._error(405, "No se puede escribir sobre una carpeta.")
            return
        if "chunked" in self.headers.get("Transfer-Encoding", "").lower():
            self.close_connection = True
            self._error(411, "Se necesita Content-Length.")
            return
        length = self.headers.get("Content-Length")
        if length is None or not _DIGITS.fullmatch(length):
            self.close_connection = True
            self._error(411, "Se necesita Content-Length.")
            return
        size = int(length)
        if size > self.cfg.max_upload:
            # Se lee y descarta (o se cierra si es enorme): así el cliente recibe el 413 en vez de un
            # reinicio de la conexión.
            self._drain()
            self._error(413, "El archivo supera el tamaño máximo.")
            return
        if not target.parent.is_dir():
            self._drain()
            self._error(409, "La carpeta de destino no existe.")
            return
        existed = target.exists()
        try:
            fd, tmp_name = tempfile.mkstemp(prefix=".upload-", suffix=".part", dir=str(target.parent))
        except OSError as e:
            if _disk_full(e):
                self._discard(size, self.cfg.max_upload)
                self._error(507, "El disco del servidor está lleno.")
            else:
                self._drain()
                self._error(500, "No se pudo guardar el archivo.")
            return
        remaining = size
        try:
            with os.fdopen(fd, "wb") as out:
                while remaining > 0:
                    chunk = self.rfile.read(min(CHUNK, remaining))
                    if not chunk:
                        raise ConnectionError("cuerpo incompleto")
                    remaining -= len(chunk)  # antes de escribir: si el disco se llena, este trozo ya se leyó
                    out.write(chunk)
                out.flush()
                os.fsync(out.fileno())
            os.replace(tmp_name, target)
        except Exception as e:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            if _disk_full(e):
                # Lo que falta del cuerpo se lee y se tira: si se cerrase sin leerlo, el cliente vería un
                # reinicio de la conexión en vez del 507. `size` ya cabe en max_upload; el tope es por si acaso.
                self._discard(remaining, self.cfg.max_upload)
                self._error(507, "El disco del servidor está lleno.")
            else:
                self.close_connection = True
                self._error(400, "No se pudo recibir el archivo completo.")
            return
        st = target.stat()
        self._send(204 if existed else 201, headers={"ETag": etag_for(st)})

    def do_DELETE(self) -> None:
        if self._is_collab():
            self._collab()
            return
        target = self._guard()
        if target is None:
            return
        if target == self.cfg.data.resolve():
            self._error(403, "No se puede borrar la raíz.")
            return
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()
        else:
            self._error(404, "No existe.")
            return
        self._send(204)

    def do_POST(self) -> None:
        if self._is_collab():
            self._collab()
            return
        self._drain()
        self._error(405, "Método no permitido.")

    def do_MKCOL(self) -> None:
        target = self._guard()
        if target is None:
            return
        if self.headers.get("Content-Length", "0") not in ("", "0"):
            self._drain()
            self._error(415, "MKCOL no admite cuerpo.")
            return
        if target.exists():
            self._error(405, "Ya existe.")
            return
        if not target.parent.is_dir():
            self._error(409, "La carpeta superior no existe.")
            return
        try:
            target.mkdir()
        except OSError as e:
            if not _disk_full(e):
                raise
            self._error(507, "El disco del servidor está lleno.")
            return
        self._send(201)

    def do_MOVE(self) -> None:
        target = self._guard()
        if target is None:
            return
        dest_header = self.headers.get("Destination")
        if not dest_header:
            self._error(400, "Falta Destination.")
            return
        try:
            dest = resolve_dav_path(self.cfg.data, urllib.parse.urlsplit(dest_header).path)
        except PathError:
            self._error(403, "Destino no permitido.")
            return
        if not target.exists():
            self._error(404, "No existe.")
            return
        if target == self.cfg.data.resolve() or dest == self.cfg.data.resolve():
            self._error(403, "No se puede mover la raíz.")
            return
        if not dest.parent.is_dir():
            self._error(409, "La carpeta de destino no existe.")
            return
        overwrite = self.headers.get("Overwrite", "T").upper() != "F"
        existed = dest.exists()
        if existed and not overwrite:
            self._error(412, "El destino ya existe.")
            return
        if existed and dest.is_dir():
            shutil.rmtree(dest)
        os.replace(target, dest)
        self._send(204 if existed else 201)

    def do_PROPFIND(self) -> None:
        target = self._guard()
        if target is None:
            return
        self._drain()  # el cuerpo (si lo hay) se ignora: siempre se devuelven todas las propiedades
        if not target.exists():
            self._error(404, "No existe.")
            return
        depth = self.headers.get("Depth", "1").strip().lower()
        if depth == "infinity":
            self._error(403, "Depth infinity no está permitido.")
            return
        entries = [target]
        if depth == "1" and target.is_dir():
            at_root = target == self.cfg.data.resolve()
            entries += sorted(
                (c for c in target.iterdir() if not c.name.startswith(".upload-")
                 and not (at_root and c.name.lower() == COLLAB_DIR)),
                key=lambda c: c.name,
            )
        parts = ['<?xml version="1.0" encoding="utf-8"?>', '<D:multistatus xmlns:D="DAV:">']
        for e in entries:
            try:
                st = e.stat()
            except OSError:
                continue
            is_dir = e.is_dir()
            name = "" if e == self.cfg.data.resolve() else e.name
            props = [
                "<D:displayname>%s</D:displayname>" % html.escape(name),
                "<D:getlastmodified>%s</D:getlastmodified>" % http_date(st.st_mtime),
                "<D:resourcetype>%s</D:resourcetype>" % ("<D:collection/>" if is_dir else ""),
            ]
            if not is_dir:
                props.append("<D:getcontentlength>%d</D:getcontentlength>" % st.st_size)
                props.append("<D:getetag>%s</D:getetag>" % html.escape(etag_for(st)))
                props.append("<D:getcontenttype>application/octet-stream</D:getcontenttype>")
            parts.append(
                "<D:response><D:href>%s</D:href><D:propstat><D:prop>%s</D:prop>"
                "<D:status>HTTP/1.1 200 OK</D:status></D:propstat></D:response>"
                % (html.escape(self._href(e)), "".join(props))
            )
        parts.append("</D:multistatus>")
        self._send(207, "".join(parts).encode("utf-8"), "application/xml; charset=utf-8")


def _is_local_address(ip: str) -> bool:
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.is_private or a.is_loopback or a.is_link_local


class DiscoveryResponder(threading.Thread):
    """Responde a `SNOTES?` por UDP para que Snotes encuentre el servidor en la red local."""

    def __init__(self, cfg: Config, port: int = DISCOVERY_PORT):
        super().__init__(daemon=True, name="snotes-discovery")
        self.cfg = cfg
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        _reserve_port(self.sock)
        self.sock.bind(("", port))
        self.sock.settimeout(1.0)
        self.port = self.sock.getsockname()[1]
        self._stop = threading.Event()

    def payload(self) -> bytes:
        return json.dumps({
            "app": "snotes-server",
            "name": self.cfg.name,
            "port": self.cfg.port,
            "path": DAV_PREFIX,
            "tls": self.cfg.tls,
            # Para que Snotes diga si hay una versión más nueva del servidor (solo llega a la red local).
            "version": VERSION,
        }).encode("utf-8")

    def run(self) -> None:
        while not self._stop.is_set():
            try:
                data, addr = self.sock.recvfrom(512)
            except socket.timeout:
                continue
            except OSError:
                break
            # Solo se responde a la red local: una dirección pública (o falsificada) no puede usar
            # al servidor para multiplicar tráfico hacia terceros.
            if data.strip() == DISCOVERY_QUERY and _is_local_address(addr[0]):
                try:
                    self.sock.sendto(self.payload(), addr)
                except OSError:
                    pass

    def stop(self) -> None:
        self._stop.set()
        try:
            self.sock.close()
        except OSError:
            pass


def _reserve_port(sock: socket.socket) -> None:
    """En Linux y macOS, SO_REUSEADDR deja volver a arrancar enseguida en el mismo puerto. En Windows significa otra
    cosa: otro programa podría ponerse en el mismo puerto y quedarse con las conexiones (y con la contraseña), así que
    allí el puerto se pide en exclusiva."""
    if os.name == "nt":
        sock.setsockopt(socket.SOL_SOCKET, getattr(socket, "SO_EXCLUSIVEADDRUSE", -5), 1)
    else:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)


class _HTTPServer(ThreadingHTTPServer):
    allow_reuse_address = False  # lo decide _reserve_port según el sistema

    def server_bind(self):
        _reserve_port(self.socket)
        super().server_bind()


def build_server(cfg: Config, bind: str, port: int,
                 tls_context: Optional[ssl.SSLContext] = None) -> ThreadingHTTPServer:
    collab = CollabStore(cfg.data)
    auth_limiter = AuthLimiter()
    handler = type("SnotesHandler", (Handler,), {"cfg": cfg, "collab": collab, "auth_limiter": auth_limiter})
    httpd = _HTTPServer((bind, port), handler)
    httpd.collab = collab  # type: ignore[attr-defined]
    httpd.auth_limiter = auth_limiter  # type: ignore[attr-defined]
    httpd.daemon_threads = True
    if tls_context is not None:
        # El saludo TLS no se hace al aceptar (eso bloquearía el bucle principal ante un cliente
        # que no lo completa), sino en la primera lectura, ya en el hilo de la conexión.
        httpd.socket = tls_context.wrap_socket(httpd.socket, server_side=True, do_handshake_on_connect=False)
    cfg.port = httpd.server_address[1]
    return httpd


def lan_addresses() -> list:
    addrs = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.0.2.1", 9))  # no envía nada: solo elige la interfaz de salida
        addrs.add(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    return sorted(addrs) or ["127.0.0.1"]


def _is_loopback_bind(bind: str) -> bool:
    if bind.strip().lower() == "localhost":
        return True
    try:
        return ipaddress.ip_address(bind.strip()).is_loopback
    except ValueError:
        return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Servidor Snotes: sincronización y respaldos de Snotes en tu red (WebDAV) y "
                    "edición en directo de notas compartidas.")
    ap.add_argument("--data", default=os.environ.get("SNOTES_DATA", str(Path.home() / "snotes-data")),
                    help="carpeta donde se guardan los datos (por defecto ~/snotes-data)")
    ap.add_argument("--bind", default=os.environ.get("SNOTES_BIND", "0.0.0.0"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("SNOTES_PORT", "8787")))
    ap.add_argument("--user", default=os.environ.get("SNOTES_USER", "snotes"))
    ap.add_argument("--password", default=None,
                    help="contraseña (mejor usar la variable de entorno SNOTES_PASSWORD)")
    ap.add_argument("--insecure-no-auth", action="store_true",
                    help="arranca sin contraseña (solo para pruebas en una red de confianza)")
    ap.add_argument("--max-upload", type=int,
                    default=int(os.environ.get("SNOTES_MAX_UPLOAD", str(2 * 1024 ** 3))),
                    help="tamaño máximo por archivo en bytes (por defecto 2 GiB)")
    ap.add_argument("--cert", default=os.environ.get("SNOTES_CERT"), help="certificado TLS (PEM)")
    ap.add_argument("--key", default=os.environ.get("SNOTES_KEY"), help="clave privada TLS (PEM)")
    ap.add_argument("--name", default=os.environ.get("SNOTES_NAME", socket.gethostname()),
                    help="nombre que verá Snotes al buscar servidores")
    ap.add_argument("--no-discovery", action="store_true", default=_env_flag("SNOTES_NO_DISCOVERY"),
                    help="no responder a la búsqueda automática en la red local (también SNOTES_NO_DISCOVERY=1)")
    ap.add_argument("--version", action="version", version="Snotes Server " + VERSION)
    args = ap.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    password = args.password if args.password is not None else os.environ.get("SNOTES_PASSWORD")
    if not password:
        if not args.insecure_no_auth:
            print("Error: falta la contraseña. Define SNOTES_PASSWORD o usa --password.\n"
                  "Para pruebas sin contraseña: --insecure-no-auth.", file=sys.stderr)
            return 2
        password = None
        log.warning("Arrancando SIN contraseña: cualquiera en la red puede leer y escribir.")
    elif len(password) < MIN_PASSWORD:
        # Igual si viene de --password o de SNOTES_PASSWORD (también la del archivo de entorno del servicio).
        print("Error: la contraseña es demasiado corta. Usa al menos %d caracteres, por ejemplo una frase de "
              "varias palabras.\nCámbiala en SNOTES_PASSWORD (o en --password) y vuelve a arrancar el servidor."
              % MIN_PASSWORD, file=sys.stderr)
        return 2

    if bool(args.cert) != bool(args.key):
        print("Error: --cert y --key van juntos.", file=sys.stderr)
        return 2

    data = Path(args.data).expanduser()
    data.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(data, 0o700)
    except OSError:
        pass

    tls_context = None
    if args.cert:
        tls_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        tls_context.minimum_version = ssl.TLSVersion.TLSv1_2
        tls_context.load_cert_chain(args.cert, args.key)

    cfg = Config(data=data, user=args.user, password=password, max_upload=args.max_upload,
                 tls=tls_context is not None, name=args.name, port=args.port)
    httpd = build_server(cfg, args.bind, args.port, tls_context)

    discovery = None
    # Escuchando solo en este equipo (detrás de un proxy o de Tailscale Serve), anunciarse en la red
    # daría una dirección que nadie más puede abrir.
    local_only = _is_loopback_bind(args.bind)
    if local_only:
        args.no_discovery = True
        log.info("Búsqueda en red local desactivada: solo escucha en este equipo.")
    if not args.no_discovery:
        try:
            discovery = DiscoveryResponder(cfg)
            discovery.start()
        except OSError as e:
            log.warning("Búsqueda en red local desactivada: %s", e)

    def shutdown(*_):
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    signal.signal(signal.SIGINT, shutdown)

    scheme = "https" if cfg.tls else "http"
    for ip in (["127.0.0.1"] if local_only else lan_addresses()):
        log.info("Snotes Server %s listo: %s://%s:%d%s (edición en directo en %s/)", VERSION, scheme, ip,
                 cfg.port, DAV_PREFIX, COLLAB_PREFIX)
    log.info("Datos en %s", data)
    try:
        httpd.serve_forever()
    finally:
        httpd.collab.close()
        httpd.server_close()
        if discovery:
            discovery.stop()
        log.info("Servidor detenido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
