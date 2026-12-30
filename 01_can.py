"""Une trame CAN, bit par bit : construction, arbitrage, et détection des erreurs."""
import random
bits = lambda v, n: [v >> k & 1 for k in range(n - 1, -1, -1)]
def crc15(b):
    r = 0
    for x in b: h = x ^ (r >> 14 & 1); r = (r << 1 & 0x7FFF) ^ (0x4599 if h else 0)
    return r
def bourrage(b):                                         # après cinq bits égaux, on insère un bit contraire
    s, n = [], 0
    for x in b:
        n = n + 1 if s and s[-1] == x else 1; s.append(x)
        if n == 5: s.append(1 - x); n = 1
    return s
def debourrage(s):
    b, n, saute, der = [], 0, False, None
    for x in s:
        if saute:
            if x == der: return None                     # six bits égaux : erreur de bourrage
            saute, n, der = False, 1, x; continue
        n = n + 1 if x == der else 1; der = x; b.append(x); saute = n == 5
    return b
def trame(ident, donnees):
    c = [0] + bits(ident, 11) + [0, 0, 0] + bits(len(donnees), 4) + [k for o in donnees for k in bits(o, 8)]; return bourrage(c + bits(crc15(c), 15))
def lire(s):
    b = debourrage(s)
    if b is None or len(b) < 34: return "bourrage"
    n = int("".join(map(str, b[15:19])), 2); fin = 19 + 8 * n
    if n > 8 or len(b) != fin + 15: return "longueur"
    if int("".join(map(str, b[fin:])), 2) != crc15(b[:fin]): return "CRC"
    return int("".join(map(str, b[1:12])), 2), [int("".join(map(str, b[19 + 8 * k:27 + 8 * k])), 2) for k in range(n)]
if __name__ == "__main__":
    t = trame(0x181, [0x10, 0x27, 0, 0]); print(f"trame 181h, 4 octets : {len(t)} bits avec le bourrage, +13 de fin et de pause\n  ", "".join(map(str, t))); print("   relue :", lire(t))
    print("arbitrage : trois nœuds parlent au même instant"); N = {"moteur": 0x081, "codeur": 0x181, "écran": 0x5C0}; encore = dict(N)
    for k in range(11):
        v = {n: bits(i, 11)[k] for n, i in encore.items()}; bus = min(v.values()); perdus = [n for n, x in v.items() if x != bus]
        if perdus: print(f"   bit {k + 1:2d} : le bus vaut {bus}, {', '.join(perdus)} se tait")
        encore = {n: i for n, i in encore.items() if v[n] == bus}
    print("   gagnant :", *encore, ", sans avoir perdu un seul bit"); r = random.Random(1)
    for e in (1, 2, 3, 5, 12):
        n, rate = 20000, 0
        for _ in range(n):
            d = [r.randrange(256) for _ in range(4)]; s = trame(0x181, d)
            for k in r.sample(range(1, len(s)), e): s[k] ^= 1
            x = lire(s); rate += isinstance(x, tuple)
        print(f"{e:2d} bits faux : {rate} trames acceptées à tort sur {n}")
