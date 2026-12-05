"""
layouts.py - five ways to store the same particle system.

The MSR'23 study of HPC performance bugs (Azad et al., 2023) found that data
locality optimization was the single largest group of performance fixes
(42 of 186 commits), and that the "data structure optimization" fixes inside
that group almost all did the same thing: replace a pointer-linked container
(std::list, std::forward_list) with a contiguous one (std::vector,
std::array).  This module rebuilds that progression in Python so it can be
measured.

Each layout stores N particles with position (x, y, z), velocity
(vx, vy, vz) and mass m, and implements the same three kernels:

    kinetic_energy()  -> sum of 0.5 * m * |v|^2   (reads 4 of 7 fields)
    total_mass()      -> sum of m                  (reads 1 of 7 fields)
    step(dt)          -> x += vx*dt, ...           (reads 6, writes 3 fields)

Layouts, from worst to best locality:

    LinkedParticles   singly linked list of node objects (like std::forward_list)
    ObjectParticles   Python list of Particle objects (like std::vector<Particle*>)
    SlotsParticles    same, but Particle uses __slots__ (smaller objects)
    ArrayAoS          one NumPy structured array (like std::vector<struct Particle>)
    ArraySoA          one NumPy float64 array per field (structure of arrays)

The first three are executed by the interpreter one particle at a time; the
last two keep every value unboxed in contiguous memory and run the kernels as
NumPy vector operations.
"""

from __future__ import annotations

import random

import numpy as np

FIELDS = ("x", "y", "z", "vx", "vy", "vz", "m")


def make_state(n: int, seed: int = 532) -> dict[str, np.ndarray]:
    """Reproducible initial state shared by every layout (one array per field)."""
    rng = np.random.default_rng(seed)
    return {
        "x": rng.uniform(0.0, 1.0, n),
        "y": rng.uniform(0.0, 1.0, n),
        "z": rng.uniform(0.0, 1.0, n),
        "vx": rng.normal(0.0, 1.0, n),
        "vy": rng.normal(0.0, 1.0, n),
        "vz": rng.normal(0.0, 1.0, n),
        "m": rng.uniform(0.5, 2.0, n),
    }


# --------------------------------------------------------------------------- pointer-based layouts


class Particle:
    """Plain Python object: a dict of attributes plus a boxed float per field."""

    def __init__(self, x, y, z, vx, vy, vz, m):
        self.x, self.y, self.z = x, y, z
        self.vx, self.vy, self.vz = vx, vy, vz
        self.m = m


class SlotParticle:
    """Same fields, no per-instance __dict__: smaller and one less indirection."""

    __slots__ = FIELDS

    def __init__(self, x, y, z, vx, vy, vz, m):
        self.x, self.y, self.z = x, y, z
        self.vx, self.vy, self.vz = vx, vy, vz
        self.m = m


class Node:
    """A linked-list node that carries a particle's fields directly."""

    __slots__ = FIELDS + ("next",)

    def __init__(self, x, y, z, vx, vy, vz, m):
        self.x, self.y, self.z = x, y, z
        self.vx, self.vy, self.vz = vx, vy, vz
        self.m = m
        self.next = None


def _rows(state):
    cols = [state[f].tolist() for f in FIELDS]
    return zip(*cols)


class LinkedParticles:
    """Singly linked list.  `shuffled=True` links the nodes in a random order,
    so walking the list jumps around the heap instead of following allocation
    order - the situation a long-lived linked list drifts into after many
    inserts and deletes."""

    name = "linked list"

    def __init__(self, state, shuffled: bool = False, seed: int = 7):
        nodes = [Node(*row) for row in _rows(state)]
        order = list(range(len(nodes)))
        if shuffled:
            random.Random(seed).shuffle(order)
        self.head = None
        for i in reversed(order):           # head ends up as nodes[order[0]]
            nodes[i].next = self.head
            self.head = nodes[i]
        self.order = order                  # position k in the list is particle order[k]
        self.n = len(nodes)

    def kinetic_energy(self):
        total = 0.0
        node = self.head
        while node is not None:
            total += 0.5 * node.m * (node.vx * node.vx + node.vy * node.vy + node.vz * node.vz)
            node = node.next
        return total

    def total_mass(self):
        total = 0.0
        node = self.head
        while node is not None:
            total += node.m
            node = node.next
        return total

    def step(self, dt):
        node = self.head
        while node is not None:
            node.x += node.vx * dt
            node.y += node.vy * dt
            node.z += node.vz * dt
            node = node.next

    def positions(self):
        """x, y, z in original particle order (for correctness checks)."""
        out = np.empty((self.n, 3))
        node, k = self.head, 0
        while node is not None:
            out[self.order[k]] = (node.x, node.y, node.z)
            node, k = node.next, k + 1
        return out


class ObjectParticles:
    """A Python list is already an array - but an array of *pointers* to
    separately allocated objects, each holding pointers to boxed floats."""

    name = "list of objects"
    cls = Particle

    def __init__(self, state):
        self.items = [self.cls(*row) for row in _rows(state)]

    def kinetic_energy(self):
        total = 0.0
        for p in self.items:
            total += 0.5 * p.m * (p.vx * p.vx + p.vy * p.vy + p.vz * p.vz)
        return total

    def total_mass(self):
        total = 0.0
        for p in self.items:
            total += p.m
        return total

    def step(self, dt):
        for p in self.items:
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.z += p.vz * dt

    def positions(self):
        return np.array([(p.x, p.y, p.z) for p in self.items])


class SlotsParticles(ObjectParticles):
    name = "list of __slots__ objects"
    cls = SlotParticle


# --------------------------------------------------------------------------- contiguous layouts

PARTICLE_DTYPE = np.dtype([(f, np.float64) for f in FIELDS])   # 56 bytes per record


class ArrayAoS:
    """Array of structures: one contiguous block of 56-byte records.  Reading
    one field still drags the other six through the cache, because a record's
    fields share cache lines."""

    name = "NumPy AoS (structured array)"

    def __init__(self, state):
        self.data = np.empty(len(state["x"]), dtype=PARTICLE_DTYPE)
        for f in FIELDS:
            self.data[f] = state[f]

    def kinetic_energy(self):
        d = self.data
        return float(0.5 * np.sum(d["m"] * (d["vx"] ** 2 + d["vy"] ** 2 + d["vz"] ** 2)))

    def total_mass(self):
        return float(np.sum(self.data["m"]))

    def step(self, dt):
        d = self.data
        d["x"] += d["vx"] * dt
        d["y"] += d["vy"] * dt
        d["z"] += d["vz"] * dt

    def positions(self):
        d = self.data
        return np.column_stack((d["x"], d["y"], d["z"]))


class ArraySoA:
    """Structure of arrays: every field is its own dense float64 array, so a
    kernel streams exactly the bytes it needs and nothing else."""

    name = "NumPy SoA (array per field)"

    def __init__(self, state):
        self.f = {k: np.array(state[k], dtype=np.float64) for k in FIELDS}
        self._tmp = np.empty_like(self.f["x"])   # scratch buffer reused by step()

    def kinetic_energy(self):
        f = self.f
        return float(0.5 * np.sum(f["m"] * (f["vx"] * f["vx"] + f["vy"] * f["vy"] + f["vz"] * f["vz"])))

    def total_mass(self):
        return float(np.sum(self.f["m"]))

    def step(self, dt):
        f, tmp = self.f, self._tmp
        for pos, vel in (("x", "vx"), ("y", "vy"), ("z", "vz")):
            np.multiply(f[vel], dt, out=tmp)     # no temporary allocation per call
            f[pos] += tmp

    def positions(self):
        return np.column_stack((self.f["x"], self.f["y"], self.f["z"]))


ALL_LAYOUTS = {
    "linked": LinkedParticles,
    "linked_shuffled": lambda s: LinkedParticles(s, shuffled=True),
    "objects": ObjectParticles,
    "slots": SlotsParticles,
    "aos": ArrayAoS,
    "soa": ArraySoA,
}

LABEL = {
    "linked": "linked list (allocation order)",
    "linked_shuffled": "linked list (shuffled links)",
    "objects": "list of objects",
    "slots": "list of __slots__ objects",
    "aos": "NumPy AoS",
    "soa": "NumPy SoA",
}
