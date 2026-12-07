import colorsys
import json
from dataclasses import dataclass

import numpy as np

from . import config as C
from .errors import DataError


def default_color(i):
    r, g, b = colorsys.hsv_to_rgb((i * 0.61803398875) % 1.0, 0.85, 1.0 if i % 2 == 0 else 0.8)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def _read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _norm(text):
    return "".join(ch for ch in str(text).lower() if ch.isalnum())


@dataclass
class Catalog:
    items: list
    info: dict
    ids: list
    set_names: list
    set_keys: list
    set_idx: np.ndarray
    set_group: list
    groups: list
    set_gidx: np.ndarray
    group_shapes: list
    set_icons: list
    set_colors: list
    set_search: list

    def set_totals(self):
        return np.bincount(self.set_idx, minlength=len(self.set_names))

    def matching_sets(self, query):
        tokens = [_norm(t) for t in str(query).split()]
        tokens = [t for t in tokens if t]
        if not tokens:
            return list(range(len(self.set_names)))
        return [i for i, hay in enumerate(self.set_search) if all(t in hay for t in tokens)]


def load_catalog(data_dir):
    items = _read_json(data_dir / "cards_latlng.json") or []
    for item in items:
        item.setdefault("group", C.DEFAULT_GROUP)
    have = {item["id"] for item in items}
    extras = _read_json(data_dir / "extras.json") or []
    items += [x for x in extras if x["id"] not in have]
    if not items:
        raise DataError("the map data has no locations (cards_latlng.json / extras.json)")

    info = {str(k): v for k, v in (_read_json(data_dir / "cards_info.json") or {}).items()}
    for item in items:
        if "description" in item or "files" in item:
            info.setdefault(str(item["id"]), {}).update(
                description=item.get("description", ""), files=item.get("files", []))

    categories = _read_json(data_dir / "categories.json") or []
    meta = {(c.get("group"), c.get("title")): c for c in categories}
    by_title = {}
    for c in categories:
        by_title.setdefault(_norm(c.get("title", "")), c)

    pairs = [(item["group"], str(item.get("set", ""))) for item in items]
    unique = list(dict.fromkeys(pairs))

    def sort_key(pair):
        c = meta.get(pair) or by_title.get(_norm(pair[1])) or {}
        return (c.get("group_order", 500), c.get("order", 100000))

    unique.sort(key=sort_key)
    position = {pair: i for i, pair in enumerate(unique)}
    set_names = [name for _, name in unique]
    repeated = {n for n in set_names if set_names.count(n) > 1}
    set_keys = [f"{group} / {name}" if name in repeated else name for group, name in unique]
    set_group = [group for group, _ in unique]
    groups = list(dict.fromkeys(set_group))

    icons, colors = [], []
    for pair in unique:
        c = meta.get(pair) or by_title.get(_norm(pair[1])) or {}
        icons.append(c.get("icon"))
        colors.append(c.get("color"))

    titles = [set() for _ in unique]
    for item, pair in zip(items, pairs):
        titles[position[pair]].add(str(item.get("title", "")))
    search = [_norm(group + " " + name + " " + " ".join(sorted(t)))
              for (group, name), t in zip(unique, titles)]

    return Catalog(
        items=items,
        info=info,
        ids=[item["id"] for item in items],
        set_names=set_names,
        set_keys=set_keys,
        set_idx=np.array([position[p] for p in pairs]),
        set_group=set_group,
        groups=groups,
        set_gidx=np.array([groups.index(g) for g in set_group]),
        group_shapes=[C.GROUP_SHAPES.get(g, "circle") for g in groups],
        set_icons=icons,
        set_colors=colors,
        set_search=search,
    )
