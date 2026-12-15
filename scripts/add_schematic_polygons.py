#!/usr/bin/env python3
"""Add SCHEMATIC extent polygons around each region centroid.

The polygons are irregular rings generated deterministically from the
entity id (seeded jitter), sized by attributes.size_class. They are
explicitly labelled `schematic_not_official_boundary` and must never be
presented as legal appellation boundaries. Real boundaries require
authoritative GIS sources per region (future work).
Run: python3 scripts/add_schematic_polygons.py
"""
from __future__ import annotations

import hashlib
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "data" / "seed" / "regions.json"

RADIUS_KM = {"S": 45.0, "M": 95.0, "L": 180.0}


def ring(centroid, entity_id: str, radius_km: float, n: int = 11):
    lon0, lat0 = centroid
    seed = int.from_bytes(hashlib.sha256(entity_id.encode()).digest()[:4], "big")
    rng = random.Random(seed)
    # elongate along a deterministic bearing so neighbouring shapes differ
    bearing = rng.uniform(0, math.pi)
    pts = []
    for i in range(n):
        ang = 2 * math.pi * i / n
        jitter = rng.uniform(0.55, 1.25)
        # ellipse radii (km) along/across bearing
        a, b = radius_km * 1.35, radius_km * 0.8
        x = a * math.cos(ang) * jitter
        y = b * math.sin(ang) * jitter
        # rotate by bearing
        rx = x * math.cos(bearing) - y * math.sin(bearing)
        ry = x * math.sin(bearing) + y * math.cos(bearing)
        lat = lat0 + ry / 111.0
        lon = lon0 + rx / (111.0 * max(0.2, math.cos(math.radians(lat0))))
        pts.append([round(lon, 4), round(lat, 4)])
    pts.append(pts[0][:])  # close ring
    return pts


def main() -> int:
    count = 0
    targets = [TARGET] + sorted(
        p for p in (ROOT / "data" / "seed").glob("*.json")
        if p.name not in ("wineries.json", "images.json") and p != TARGET
    )
    for target in targets:
        if not target.exists():
            continue
        data = json.loads(target.read_text(encoding="utf-8"))
        for ent in data.get("entities", []):
            attrs = ent.get("attributes") or {}
            centroid = attrs.get("centroid")
            if not centroid or ent.get("entity_type") == "country":
                continue
            size = attrs.get("size_class", "M")
            attrs["schematic_extent"] = {
                "kind": "schematic_not_official_boundary",
                "note": "示意范围（由中心点生成的近似轮廓，非官方/法定边界）",
                "size_class": size,
                "approx_radius_km": RADIUS_KM.get(size, 95.0),
                "polygon": ring(centroid, ent["id"], RADIUS_KM.get(size, 95.0)),
            }
            count += 1
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Added schematic polygons to {count} entities")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
