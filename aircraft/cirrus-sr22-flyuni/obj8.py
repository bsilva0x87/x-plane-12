"""Minimal X-Plane OBJ8 reader used to paint liveries in 3D space.

It reads the vertex table, the index table and the TRIS commands of an OBJ8 file, applies the static
part of every animation (each dataref is taken at 0, the parked pose with doors closed) and returns
triangles in aircraft coordinates: x right, y up, z aft, in meters.

`uv_maps()` rasterizes those triangles in texture space, so every texel knows the 3D point and the
surface normal it lands on. Decals can then be laid out in a side view, in meters, and projected back
onto the texture.
"""

from __future__ import annotations

import math

import numpy as np


def _rot(axis, deg):
    x, y, z = axis
    n = math.sqrt(x * x + y * y + z * z) or 1.0
    x, y, z = x / n, y / n, z / n
    a = math.radians(deg)
    c, s, t = math.cos(a), math.sin(a), 1 - math.cos(a)
    m = np.eye(4)
    m[:3, :3] = [
        [t * x * x + c, t * x * y - s * z, t * x * z + s * y],
        [t * x * y + s * z, t * y * y + c, t * y * z - s * x],
        [t * x * z - s * y, t * y * z + s * x, t * z * z + c],
    ]
    return m


def _trans(v):
    m = np.eye(4)
    m[:3, 3] = v
    return m


def _interp(keys, at=0.0):
    """Value of a keyframe table [(dataref_value, output)] at dataref == at."""
    keys = sorted(keys, key=lambda k: k[0])
    if at <= keys[0][0]:
        return keys[0][1]
    if at >= keys[-1][0]:
        return keys[-1][1]
    for (v0, o0), (v1, o1) in zip(keys, keys[1:]):
        if v0 <= at <= v1:
            f = 0.0 if v1 == v0 else (at - v0) / (v1 - v0)
            return o0 + (o1 - o0) * f if not isinstance(o0, np.ndarray) else o0 + (o1 - o0) * f
    return keys[0][1]


def read_obj8(path):
    """Return (positions[N,3,3], normals[N,3,3], uvs[N,3,2]) for every triangle."""
    vt, idx = [], []
    tris = []  # (offset, count, matrix)
    stack = [np.eye(4)]
    pending_rot = None
    pending_trans = None
    with open(path, encoding="latin-1") as fh:
        for line in fh:
            p = line.split()
            if not p:
                continue
            k = p[0]
            if k == "VT":
                vt.append([float(v) for v in p[1:9]])
            elif k == "IDX10":
                idx.extend(int(v) for v in p[1:11])
            elif k == "IDX":
                idx.append(int(p[1]))
            elif k == "ANIM_begin":
                stack.append(stack[-1].copy())
            elif k == "ANIM_end":
                stack.pop()
            elif k == "ANIM_trans":
                a = np.array([float(v) for v in p[1:4]])
                b = np.array([float(v) for v in p[4:7]])
                if len(p) >= 9:
                    v = _interp([(float(p[7]), a), (float(p[8]), b)])
                else:
                    v = a
                stack[-1] = stack[-1] @ _trans(v)
            elif k == "ANIM_rotate":
                axis = [float(v) for v in p[1:4]]
                r1, r2 = float(p[4]), float(p[5])
                if len(p) >= 8:
                    deg = _interp([(float(p[6]), r1), (float(p[7]), r2)])
                else:
                    deg = r1
                stack[-1] = stack[-1] @ _rot(axis, deg)
            elif k == "ANIM_rotate_begin":
                pending_rot = ([float(v) for v in p[1:4]], [])
            elif k == "ANIM_rotate_key":
                pending_rot[1].append((float(p[1]), float(p[2])))
            elif k == "ANIM_rotate_end":
                axis, keys = pending_rot
                stack[-1] = stack[-1] @ _rot(axis, _interp(keys))
                pending_rot = None
            elif k == "ANIM_trans_begin":
                pending_trans = []
            elif k == "ANIM_trans_key":
                pending_trans.append((float(p[1]), np.array([float(v) for v in p[2:5]])))
            elif k == "ANIM_trans_end":
                stack[-1] = stack[-1] @ _trans(_interp(pending_trans))
                pending_trans = None
            elif k == "TRIS":
                tris.append((int(p[1]), int(p[2]), stack[-1].copy()))

    vt = np.array(vt)
    idx = np.array(idx)
    pos, nrm, uv = [], [], []
    for off, cnt, m in tris:
        ids = idx[off:off + cnt]
        v = vt[ids]
        p4 = np.c_[v[:, 0:3], np.ones(len(v))] @ m.T
        n3 = v[:, 3:6] @ m[:3, :3].T
        pos.append(p4[:, :3])
        nrm.append(n3)
        uv.append(v[:, 6:8])
    pos = np.concatenate(pos).reshape(-1, 3, 3)
    nrm = np.concatenate(nrm).reshape(-1, 3, 3)
    uv = np.concatenate(uv).reshape(-1, 3, 2)
    return pos, nrm, uv


def uv_maps(pos, nrm, uv, size):
    """Rasterize triangles in texture space.

    Returns (P[size,size,3], N[size,size,3], covered[size,size]) where row 0 is the top of the image
    (t = 1). Where UV islands overlap, the last triangle wins.
    """
    P = np.zeros((size, size, 3), np.float32)
    N = np.zeros((size, size, 3), np.float32)
    cov = np.zeros((size, size), bool)
    px = uv[:, :, 0] * size - 0.5
    py = (1.0 - uv[:, :, 1]) * size - 0.5
    for i in range(len(uv)):
        x0, x1, x2 = px[i]
        y0, y1, y2 = py[i]
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(d) < 1e-12:
            continue
        xmin = max(int(math.floor(min(x0, x1, x2))), 0)
        xmax = min(int(math.ceil(max(x0, x1, x2))), size - 1)
        ymin = max(int(math.floor(min(y0, y1, y2))), 0)
        ymax = min(int(math.ceil(max(y0, y1, y2))), size - 1)
        if xmin > xmax or ymin > ymax:
            continue
        gx, gy = np.meshgrid(np.arange(xmin, xmax + 1), np.arange(ymin, ymax + 1))
        a = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / d
        b = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / d
        c = 1.0 - a - b
        e = -0.02  # small margin so island edges get covered
        m = (a >= e) & (b >= e) & (c >= e)
        if not m.any():
            continue
        a, b, c = a[m], b[m], c[m]
        yy, xx = gy[m], gx[m]
        P[yy, xx] = a[:, None] * pos[i, 0] + b[:, None] * pos[i, 1] + c[:, None] * pos[i, 2]
        nn = a[:, None] * nrm[i, 0] + b[:, None] * nrm[i, 1] + c[:, None] * nrm[i, 2]
        N[yy, xx] = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        cov[yy, xx] = True
    return P, N, cov
