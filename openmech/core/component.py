"""Mattoncini Lego: Component, Port, Assembly.

Un Component è un pezzo (o un piccolo gruppo di pezzi rigidi tra loro) costruito da una
funzione parametrica. Ha:
- parts: mesh con nome, nel sistema di riferimento locale del componente;
- ports: punti di montaggio (origine + asse + riferimento angolare) a cui si aggancia
  un altro componente;
- params: i parametri con cui è stato costruito;
- info: fascia di affidabilità, fonti, gruppo di colore, note.

Un Assembly monta componenti uno sull'altro facendo coincidere le porte (mate) e resta
gerarchico: ogni istanza ha la sua trasformazione, così una pagina 3D può muovere i pezzi
(pistoni, ingranaggi) senza ricostruire nulla.
"""
from __future__ import annotations

import copy
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

import numpy as np
import trimesh

TF = trimesh.transformations


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


@dataclass
class Port:
    """Punto di montaggio.

    origin: punto (mm) nel sistema del componente.
    axis:   asse del giunto (rotazione o scorrimento), versore.
    ref:    direzione dell'angolo zero, perpendicolare ad axis (se omessa, si sceglie +Y o +Z).
    kind:   'shaft' (albero), 'bore' (foro), 'pin' (perno), 'face' (faccia d'appoggio), 'axis'.
    """
    origin: tuple
    axis: tuple = (1, 0, 0)
    ref: tuple | None = None
    kind: str = "axis"
    note: str = ""

    def __post_init__(self):
        self.origin = tuple(float(c) for c in self.origin)
        a = _unit(self.axis)
        self.axis = tuple(a)
        if self.ref is None:
            r = np.array([0, 1.0, 0]) if abs(a[1]) < 0.9 else np.array([0, 0, 1.0])
        else:
            r = np.asarray(self.ref, float)
        r = _unit(r - a * np.dot(r, a))
        self.ref = tuple(r)

    def frame(self):
        """Matrice 4x4 con colonne (axis, ref, axis×ref, origin)."""
        a, r = np.array(self.axis), np.array(self.ref)
        M = np.eye(4)
        M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = a, r, np.cross(a, r), self.origin
        return M

    def transformed(self, T):
        T = np.asarray(T)
        o = T @ np.r_[self.origin, 1]
        return Port(o[:3], T[:3, :3] @ self.axis, T[:3, :3] @ self.ref, self.kind, self.note)


@dataclass
class Component:
    name: str
    parts: dict = field(default_factory=dict)      # nome -> trimesh.Trimesh
    ports: dict = field(default_factory=dict)      # nome -> Port
    params: dict = field(default_factory=dict)
    info: dict = field(default_factory=dict)       # band, sources, group, note

    # ------------------------------------------------------------ utilità
    def copy(self):
        return Component(self.name, {k: m.copy() for k, m in self.parts.items()},
                         copy.deepcopy(self.ports), copy.deepcopy(self.params), copy.deepcopy(self.info))

    def transformed(self, T):
        c = self.copy()
        for m in c.parts.values():
            m.apply_transform(T)
        c.ports = {k: p.transformed(T) for k, p in c.ports.items()}
        return c

    def subset(self, part_names, name=None, ports=None):
        """Nuovo componente con solo alcune parti (es. il solo sole di un epicicloidale),
        per poterle muovere come istanze separate in un assieme."""
        part_names = [part_names] if isinstance(part_names, str) else list(part_names)
        keep = self.ports if ports is None else {k: self.ports[k] for k in ports}
        return Component(name or f"{self.name}.{'+'.join(part_names)}", {k: self.parts[k] for k in part_names},
                         copy.deepcopy(keep), self.params, {**self.info, "groups": {k: g for k, g in self.info.get("groups", {}).items() if k in part_names}})

    def merged(self, name=None):
        """Tutte le parti fuse in una sola mesh."""
        return trimesh.util.concatenate(list(self.parts.values()))

    def bounds(self):
        return trimesh.util.concatenate(list(self.parts.values())).bounds

    def manifest(self):
        return dict(name=self.name, params=_jsonable(self.params), info=_jsonable(self.info),
                    parts={k: dict(vertices=len(m.vertices), bounds=np.round(m.bounds, 2).tolist())
                           for k, m in self.parts.items()},
                    ports={k: asdict(p) for k, p in self.ports.items()})

    def export(self, path, smooth_angle=35):
        """Scrive <path>.glb e <path>.json (manifesto con porte, parametri e fonti)."""
        sc = trimesh.Scene()
        for k, m in self.parts.items():
            sc.add_geometry(shade(m, smooth_angle), node_name=k, geom_name=k)
        write_glb(sc, path)
        Path(str(_base(path)) + ".json").write_text(json.dumps(self.manifest(), indent=1, ensure_ascii=False))
        return path


def shade(m, angle=35):
    """Normali smussate sotto 'angle' gradi: senza normali il modello esce nero in three.js."""
    m = m.copy()
    m.merge_vertices()
    return trimesh.graph.smooth_shade(m, angle=np.radians(angle))


def _base(path):
    p = Path(path)
    return p.with_suffix("") if p.suffix == ".glb" else p


def write_glb(scene, path):
    data = scene.export(file_type="glb", include_normals=True)
    b = _base(path)
    b.parent.mkdir(parents=True, exist_ok=True)
    Path(str(b) + ".glb").write_bytes(data)
    return data


def _jsonable(x):
    if isinstance(x, dict):
        return {k: _jsonable(v) for k, v in x.items() if not str(k).startswith("_")}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return x.round(6).tolist()
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    return x


# ================================================================ assiemi
def mate_transform(child_port: Port, parent_port: Port, angle=0.0, flip=False, offset=0.0):
    """Trasformazione che porta child_port su parent_port.

    angle: rotazione del figlio attorno all'asse comune (rad), misurata dal riferimento.
    flip:  assi opposti (es. un pezzo montato "a specchio").
    offset: scostamento lungo l'asse comune (mm).
    """
    Fp = parent_port.frame()
    Fc = child_port.frame()
    Rot = TF.rotation_matrix(angle, (1, 0, 0))
    if flip:
        Rot = Rot @ TF.rotation_matrix(np.pi, (0, 1, 0))
    Tr = TF.translation_matrix((offset, 0, 0))
    return Fp @ Tr @ Rot @ np.linalg.inv(Fc)


@dataclass
class Instance:
    name: str
    comp: Component
    T: np.ndarray
    parent: str | None = None

    def port(self, k):
        return self.comp.ports[k].transformed(self.T)


class Assembly:
    """Gruppo di istanze di componenti. Le istanze dello stesso componente condividono la mesh."""

    def __init__(self, name, info=None, params=None):
        self.name = name
        self.inst: dict[str, Instance] = {}
        self.ports: dict[str, Port] = {}
        self.info = info or {}
        self.params = params or {}

    def add(self, name, comp, T=None):
        self.inst[name] = Instance(name, comp, np.eye(4) if T is None else np.asarray(T, float))
        return self.inst[name]

    def mate(self, name, comp, port, to, angle=0.0, flip=False, offset=0.0):
        """Aggiunge 'comp' facendo coincidere la sua porta 'port' con 'to'.
        to: Port nel sistema dell'assieme, oppure (istanza, porta)."""
        if isinstance(to, tuple):
            to = self.inst[to[0]].port(to[1])
        T = mate_transform(comp.ports[port], to, angle, flip, offset)
        return self.add(name, comp, T)

    def port(self, inst, k):
        return self.inst[inst].port(k)

    def add_assembly(self, prefix, asm, T=None):
        """Copia dentro questo assieme tutte le istanze di un altro (nomi 'prefix_istanza')."""
        T = np.eye(4) if T is None else np.asarray(T, float)
        for i in asm.inst.values():
            self.add(f"{prefix}_{i.name}", i.comp, T @ i.T)
        for k, p in asm.ports.items():
            self.ports[f"{prefix}_{k}"] = p.transformed(T)

    def expose(self, name, inst, k):
        """Rende una porta di un'istanza porta dell'assieme (per montarlo su altro)."""
        self.ports[name] = self.port(inst, k)

    # ------------------------------------------------------------ uscite
    def to_component(self, sep="."):
        """Assieme appiattito in un unico Component (parti 'istanza.parte')."""
        parts = {}
        for i in self.inst.values():
            for k, m in i.comp.parts.items():
                mm = m.copy()
                mm.apply_transform(i.T)
                parts[f"{i.name}{sep}{k}"] = mm
        groups = {}
        for i in self.inst.values():
            for k, g in i.comp.info.get("groups", {}).items():
                groups[f"{i.name}{sep}{k}"] = g
        return Component(self.name, parts, copy.deepcopy(self.ports), dict(self.params), {**self.info, "groups": groups})

    def manifest(self):
        comps = {}
        for i in self.inst.values():
            comps.setdefault(id(i.comp), i.comp)
        groups = {}
        for c in comps.values():
            groups.update(c.info.get("groups", {}))
        info = {**self.info, "groups": {**groups, **self.info.get("groups", {})}}
        return dict(
            name=self.name, params=_jsonable(self.params), info=_jsonable(info),
            instances={i.name: dict(component=i.comp.name, matrix=np.round(i.T, 6).tolist(),
                                    parts=list(i.comp.parts)) for i in self.inst.values()},
            ports={k: asdict(p) for k, p in self.ports.items()},
        )

    def export(self, path, smooth_angle=35):
        """GLB gerarchico: un nodo per istanza (con la sua matrice), figli = parti "istanza__parte"
        (il doppio trattino basso perché three.js toglie i punti dai nomi dei nodi).
        Le geometrie di componenti ripetuti (es. 4 pistoni) sono scritte una sola volta."""
        sc = trimesh.Scene()
        done = {}
        for i in self.inst.values():
            sc.graph.update(frame_from=sc.graph.base_frame, frame_to=i.name, matrix=i.T)
            for k, m in i.comp.parts.items():
                gname = f"{i.comp.name}.{k}" if id(i.comp) not in done or k not in done[id(i.comp)] else done[id(i.comp)][k]
                if id(i.comp) not in done or k not in done[id(i.comp)]:
                    # nomi unici se due componenti diversi hanno lo stesso nome
                    base, n = gname, 1
                    while gname in sc.geometry:
                        n += 1
                        gname = f"{base}~{n}"
                    sc.geometry[gname] = shade(m, smooth_angle)
                    done.setdefault(id(i.comp), {})[k] = gname
                sc.graph.update(frame_from=i.name, frame_to=f"{i.name}__{k}", matrix=np.eye(4), geometry=gname)
        write_glb(sc, path)
        Path(str(_base(path)) + ".json").write_text(json.dumps(self.manifest(), indent=1, ensure_ascii=False))
        return path
