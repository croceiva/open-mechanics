"""Uscite per le pagine web e cache dei calcoli lenti."""
from __future__ import annotations

import base64
import gzip
import hashlib
import json
import os
import pickle
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(os.environ.get("OPENMECH_BUILD", ROOT / "build"))


def glb_to_gztxt(glb_path, out_path=None):
    """GLB -> gzip + base64 in un file di testo (gli artifact non pubblicano .glb).
    Nel browser si decodifica con DecompressionStream (vedi openmech/viewer/om-loader.js).
    Per riavere il GLB: base64 -d file.gz.txt | gunzip > file.glb"""
    glb_path = Path(glb_path)
    out_path = Path(out_path or glb_path.with_suffix(".gz.txt"))
    out_path.write_text(base64.b64encode(gzip.compress(glb_path.read_bytes(), 9)).decode())
    return out_path


def gztxt_to_glb(txt_path, out_path):
    Path(out_path).write_bytes(gzip.decompress(base64.b64decode(Path(txt_path).read_text())))
    return out_path


def cached(tag, params, fn):
    """Calcola fn() una volta per combinazione di parametri e la salva in build/cache.
    Serve per i profili degli ingranaggi generati per inviluppo (decine di secondi)."""
    key = hashlib.sha1(json.dumps([tag, params], sort_keys=True, default=str).encode()).hexdigest()[:16]
    f = BUILD / "cache" / f"{tag}-{key}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    out = fn()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(pickle.dumps(out))
    return out
