"""
patterns.py - memory access pattern kernels on contiguous NumPy arrays.

layouts.py changes *where data lives*.  This module keeps the data structure
fixed (one dense float64 array) and changes only *the order in which it is
touched*, which isolates the cache effect from interpreter overhead.  Each
function corresponds to a sub-category of the MSR'23 locality fixes:

    strided_sum         spatial locality: how much of each cache line is used
    gather_sum          working-set size vs cache capacity (random access)
    row_sum / col_sum   traversal order of a 2-D array (row-major storage)
    transpose_*         "improve register/cache utilization via blocking"
    laplacian / renumber
                        "reordering memory reference to improve temporal and
                        spatial locality" on an unstructured mesh
"""

from __future__ import annotations

import numpy as np

# --------------------------------------------------------------------------- 1. stride


def strided_sum(a: np.ndarray, stride: int) -> float:
    """Sum every `stride`-th element.  With 8-byte floats and 128-byte cache
    lines, stride 1 uses all 16 values of each line; stride >= 16 uses one."""
    return float(a[::stride].sum())


# --------------------------------------------------------------------------- 2. working set


def gather_sum(a: np.ndarray, idx: np.ndarray) -> float:
    """Indirect read a[idx[0]], a[idx[1]], ... (the access pattern of any
    pointer- or index-based data structure)."""
    return float(np.take(a, idx).sum())


# --------------------------------------------------------------------------- 3. traversal order


def row_sum(m: np.ndarray) -> float:
    """Visit a C-ordered (row-major) matrix one row at a time: unit stride."""
    total = 0.0
    for i in range(m.shape[0]):
        total += m[i, :].sum()
    return total


def col_sum(m: np.ndarray) -> float:
    """Same arithmetic, same number of calls, but one column at a time:
    consecutive elements are a whole row (n * 8 bytes) apart."""
    total = 0.0
    for j in range(m.shape[1]):
        total += m[:, j].sum()
    return total


# --------------------------------------------------------------------------- 4. blocking


def transpose_naive(a: np.ndarray, out: np.ndarray) -> np.ndarray:
    """out = a.T, one source row at a time.  Reads are sequential but every
    write lands in a different row of `out`, i.e. a different cache line."""
    for i in range(a.shape[0]):
        out[:, i] = a[i, :]
    return out


def transpose_blocked(a: np.ndarray, out: np.ndarray, tile: int) -> np.ndarray:
    """out = a.T, tile by tile.  A tile x tile block of source and destination
    is small enough to stay in cache while it is copied, so each cache line
    that is brought in is fully used before it is evicted."""
    n, m = a.shape
    for i0 in range(0, n, tile):
        i1 = min(i0 + tile, n)
        for j0 in range(0, m, tile):
            j1 = min(j0 + tile, m)
            out[j0:j1, i0:i1] = a[i0:i1, j0:j1].T
    return out


# --------------------------------------------------------------------------- 5. mesh renumbering


def lattice_neighbors(n: int) -> np.ndarray:
    """6-point stencil on an n x n x n periodic lattice, nodes numbered
    lexicographically (i*n*n + j*n + k).  Returns an (n^3, 6) int64 array:
    the adjacency structure of a structured-looking unstructured mesh."""
    i, j, k = np.meshgrid(np.arange(n), np.arange(n), np.arange(n), indexing="ij")
    i, j, k = i.ravel(), j.ravel(), k.ravel()

    def nid(a, b, c):
        return (a % n) * n * n + (b % n) * n + (c % n)

    return np.stack([nid(i - 1, j, k), nid(i + 1, j, k),
                     nid(i, j - 1, k), nid(i, j + 1, k),
                     nid(i, j, k - 1), nid(i, j, k + 1)], axis=1).astype(np.int64)


def morton_order(n: int) -> np.ndarray:
    """Lexicographic node ids sorted along a Z-order (Morton) curve: nodes that
    are close in space get ids that are close in memory in all 3 directions."""
    i, j, k = np.meshgrid(np.arange(n), np.arange(n), np.arange(n), indexing="ij")
    i, j, k = (v.ravel().astype(np.uint64) for v in (i, j, k))
    code = np.zeros(n ** 3, dtype=np.uint64)
    for bit in range(int(np.ceil(np.log2(max(n, 2))))):
        b = np.uint64(bit)
        code |= ((i >> b) & np.uint64(1)) << np.uint64(3 * bit + 2)
        code |= ((j >> b) & np.uint64(1)) << np.uint64(3 * bit + 1)
        code |= ((k >> b) & np.uint64(1)) << np.uint64(3 * bit)
    return np.argsort(code, kind="stable")


def renumber(nbr: np.ndarray, x: np.ndarray, order: np.ndarray):
    """Relabel the mesh so that new node p is old node order[p].
    Returns (new neighbor table, new value array, inverse permutation)."""
    inv = np.empty_like(order)
    inv[order] = np.arange(len(order))
    return inv[nbr[order]], x[order], inv


def laplacian(nbr: np.ndarray, x: np.ndarray) -> np.ndarray:
    """y_i = sum_{j in N(i)} x_j - 6 x_i : a sparse matrix-vector product whose
    speed depends only on how scattered the x_j reads are."""
    return x[nbr].sum(axis=1) - 6.0 * x
