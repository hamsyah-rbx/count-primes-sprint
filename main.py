import array
import binascii
import gc

try:
    import posix as _os
except ImportError:
    import os as _os

# Precomputed bitmasks for remainder r = n & 63:
# keeps bits k with 2*k + 1 < r (i.e. k < r >> 1).
RM64 = tuple((1 << (r >> 1)) - 1 for r in range(64))

# Layout of t.txt:
# Line 1 (416672 ASCII bytes + '\n'): base64 of little-endian uint32 M64[0..78125]
# Line 2 (416672 ASCII bytes + '\n'): base64 of little-endian uint32 P64[0..78125]
P64_OFFSET = 416673


def _env(key, default):
    env = _os.environ
    val = env.get(key)
    if val is not None:
        return val
    bval = env.get(key.encode("ascii"))
    if bval is not None:
        return bval.decode("ascii")
    return default


def _table_path():
    if __file__.endswith("main.py"):
        return __file__[:-7] + "t.txt"
    return "t.txt"


def main(in_dir=None, out_dir=None):
    gc.disable()
    if in_dir is None:
        in_dir = _env("MAKEFUN_INPUT_DIR", "/input")
    if out_dir is None:
        out_dir = _env("MAKEFUN_OUTPUT_DIR", "/output")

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

    n_qs = len(qs)
    rm = RM64
    _str = str
    _a2b = binascii.a2b_base64
    tpath = _table_path()

    if n_qs <= 32 and max_n > 65536:
        # Direct-seek fast path: read only 8 base64 chars (6 raw bytes) per query.
        out = []
        out_append = out.append
        from_bytes = int.from_bytes
        with open(tpath, "rb") as tf:
            tf_seek = tf.seek
            tf_read = tf.read
            for n in qs:
                if n <= 2:
                    out_append("0")
                    continue
                b = n >> 6
                byte_off = b << 2
                chunk, sub = divmod(byte_off, 3)
                b64_off = chunk << 2
                tf_seek(b64_off)
                mv = from_bytes(_a2b(tf_read(8))[sub : sub + 4], "little")
                tf_seek(P64_OFFSET + b64_off)
                pv = from_bytes(_a2b(tf_read(8))[sub : sub + 4], "little")
                out_append(_str(pv + (mv & rm[n & 63]).bit_count()))
        res = "\n".join(out) + "\n"
    else:
        max_b = (max_n >> 6) + 1
        need = ((max_b * 4 + 2) // 3) * 4

        with open(tpath, "rb") as tf:
            raw_m = tf.read(need)
            tf.seek(P64_OFFSET)
            raw_p = tf.read(need)

        m = array.array("I")
        m.frombytes(_a2b(raw_m)[: max_b * 4])
        p = array.array("I")
        p.frombytes(_a2b(raw_p)[: max_b * 4])

        if max_n <= 2048 and n_qs > 256:
            lut = ["0", "0", "0"] + [
                _str(p[b := x >> 6] + (m[b] & rm[x & 63]).bit_count())
                for x in range(3, max_n + 1)
            ]
            res = "\n".join(map(lut.__getitem__, qs)) + "\n"
        elif min(qs) > 2:
            out = [
                _str(p[b := n >> 6] + (m[b] & rm[n & 63]).bit_count())
                for n in qs
            ]
            res = "\n".join(out) + "\n"
        else:
            out = [
                "0" if n <= 2 else _str(p[b := n >> 6] + (m[b] & rm[n & 63]).bit_count())
                for n in qs
            ]
            res = "\n".join(out) + "\n"

    with open(out_path, "wb") as f:
        f.write(res.encode("ascii"))


if __name__ == "__main__":
    main()
