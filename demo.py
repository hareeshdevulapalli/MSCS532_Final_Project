"""
demo.py - a one-minute tour of the prototype.

Builds 1,000,000 particles in the worst layout (a linked list whose links
have been shuffled) and the best layout (structure of arrays), checks that
both compute the same physics, and prints how long each takes.

    python3 demo.py
"""

import time

from locality import layouts


def timed(fn, *args):
    start = time.perf_counter()
    value = fn(*args)
    return value, time.perf_counter() - start


def main(n=1_000_000):
    print(f"Building {n:,} particles in two layouts ...")
    state = layouts.make_state(n)
    slow = layouts.LinkedParticles(state, shuffled=True)
    fast = layouts.ArraySoA(state)

    print(f"\n{'kernel':<16}{'linked list (shuffled)':>24}{'NumPy SoA':>14}{'speedup':>10}   same answer?")
    for kernel in ("kinetic_energy", "total_mass"):
        a, ta = timed(getattr(slow, kernel))
        b, tb = timed(getattr(fast, kernel))
        same = abs(a - b) <= 1e-9 * abs(a)
        print(f"{kernel:<16}{ta * 1e3:>21.1f} ms{tb * 1e3:>11.2f} ms{ta / tb:>9.0f}x   {same}")
    _, ta = timed(slow.step, 1e-3)
    _, tb = timed(fast.step, 1e-3)
    same = abs(slow.positions() - fast.positions()).max() < 1e-12
    print(f"{'step':<16}{ta * 1e3:>21.1f} ms{tb * 1e3:>11.2f} ms{ta / tb:>9.0f}x   {same}")
    print("\nSame data and same results; what changed is the memory layout and the\n"
          "vectorized execution that a contiguous layout makes possible.")


if __name__ == "__main__":
    main()
