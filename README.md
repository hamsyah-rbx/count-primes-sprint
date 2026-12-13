# Count Primes Under N — Wheel Sieve Block-Prefix Solver

[![make.fun · u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46](https://make.fun/badge/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46.svg)](https://make.fun/bounty/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46)
[![rank](https://make.fun/badge/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46/hamsyah-rbx/count-primes-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46)
[![reward](https://make.fun/badge/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46/hamsyah-rbx/count-primes-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46)

Entry for the [Count Primes Under N, Least CPU Wins](https://make.fun/bounty/u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-count-primes-under-n-least-cpu-wins-ee771b46) bounty on [make.fun](https://make.fun).

## Approach

- **Zero pure-Python stdlib imports on Linux**: Uses built-in `gc`, `math`, and C extension `posix` directly with `gc.disable()`.
- **Precomputed mod-105 odd wheel (`W105`)**: Eliminates multiples of 2, 3, 5, and 7 at initialization via a 105-byte literal, then sieves odd primes from `p = 11` upward with zero-allocation `memoryview` slice assignments.
- **Adaptive query fast-paths**:
  - `max_n <= 2`: constant-time zero output.
  - `len(qs) <= 16`: direct C-level `bytearray.count` without building prefix blocks.
  - `max_n <= 2048` and `len(qs) > 256`: compact string lookup table mapped in C.
  - General large queries: 256-entry block prefix sum (`blocks[idx >> 8] + s.count(1, idx & ~255, idx)`) for O(1) answers.

## Run

```bash
python3 main.py
```

Reads `/input/<id>.in` and writes `/output/<id>.out`.
