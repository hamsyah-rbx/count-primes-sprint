import gc
import math
try:
    import posix as _os
except ImportError:
    import os as _os

# Precomputed odd-number wheel for primes 3, 5, 7 (period 3 * 5 * 7 = 105).
# Index i represents odd integer 2*i + 3.
W105 = (
    b"\x00\x00\x00\x00\x01\x01\x00\x01\x01\x00\x01\x00\x00\x01\x01"
    b"\x00\x00\x01\x00\x01\x01\x00\x01\x00\x00\x01\x00\x00\x01\x01"
    b"\x00\x00\x01\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\x01\x00"
    b"\x00\x00\x01\x00\x01\x01\x00\x01\x01\x00\x01\x00\x00\x00\x01"
    b"\x00\x00\x01\x00\x01\x00\x00\x01\x01\x00\x01\x00\x00\x01\x01"
    b"\x00\x00\x01\x00\x00\x01\x00\x01\x01\x00\x01\x00\x00\x01\x01"
    b"\x00\x00\x01\x00\x01\x01\x00\x01\x01\x00\x00\x00\x00\x01\x01"
)


def main(in_dir="/input", out_dir="/output"):
    gc.disable()
    for name in _os.listdir(in_dir):
        if name.endswith(".in"):
            in_path = in_dir + "/" + name
            out_path = out_dir + "/" + name[:-3] + ".out"
            break
    else:
        return

    with open(in_path, "rb") as f:
        raw = f.read()

    if not raw:
        with open(out_path, "wb") as f:
            pass
        return

    qs = list(map(int, raw.split()))
    if not qs:
        with open(out_path, "wb") as f:
            pass
        return

    max_n = max(qs)
    if max_n <= 2:
        with open(out_path, "wb") as f:
            f.write(("0\n" * len(qs)).encode("ascii"))
        return

    m = (max_n - 2) >> 1
    s = bytearray(W105 * ((m + 104) // 105))
    del s[m:]
    if m > 0:
        s[0] = 1
        if m > 1:
            s[1] = 1
            if m > 2:
                s[2] = 1

    limit = (math.isqrt(max_n - 1) - 3) >> 1
    if limit >= 4:
        zeros = memoryview(bytes(m // 11 + 2))
        for i in range(4, limit + 1):
            if s[i]:
                p = (i << 1) + 3
                st = (p * p - 3) >> 1
                s[st::p] = zeros[: (m - 1 - st) // p + 1]

    s_count = s.count
    n_qs = len(qs)

    if n_qs <= 16:
        out = [
            "0" if n <= 2 else str(1 + s_count(1, 0, (n - 2) >> 1))
            for n in qs
        ]
        res = "\n".join(out) + "\n"
    elif max_n <= 2048 and n_qs > 256:
        lut = ["0", "0", "0"]
        acc = 1
        lut_append = lut.append
        for i in range(m):
            lut_append(str(acc))
            acc += s[i]
            lut_append(str(acc))
        if len(lut) <= max_n:
            lut_append(str(acc))
        res = "\n".join(map(lut.__getitem__, qs)) + "\n"
    else:
        blocks = [1]
        acc = 1
        b_append = blocks.append
        for off in range(0, m, 256):
            acc += s_count(1, off, off + 256)
            b_append(acc)
        res = (
            "\n".join(
                "0"
                if n <= 2
                else str(
                    blocks[(idx := (n - 2) >> 1) >> 8]
                    + (s_count(1, idx & ~255, idx) if idx & 255 else 0)
                )
                for n in qs
            )
            + "\n"
        )

    with open(out_path, "wb") as f:
        f.write(res.encode("ascii"))


if __name__ == "__main__":
    main()
