"""Le pire temps de réponse de chaque message CAN : la formule, puis la simulation."""
import math, random
def longueur(o): return 47 + 8 * o + (34 + 8 * o - 1) // 4             # bits au pire, bourrage compris
def pire(M, debit):                                                    # M : (nom, octets, période en ms), du plus au moins prioritaire
    R, bit = [], 1 / debit; C = [longueur(o) * bit for _, o, _ in M]
    for i in range(len(M)):
        B = max(C[i:]); fini, k, Rm, L = False, 0, 0, B                # B : une trame déjà partie ne s'interrompt pas
        while True:                                                    # durée de la période d'occupation
            L2 = B + sum(math.ceil(L / M[j][2] - 1e-9) * C[j] for j in range(i + 1))
            if L2 > 1e4: return None
            if abs(L2 - L) < 1e-9: break
            L = L2
        for q in range(math.ceil(L / M[i][2] - 1e-9)):
            w = B + q * C[i]
            while True:
                w2 = B + q * C[i] + sum(math.ceil((w + bit) / M[j][2] - 1e-9) * C[j] for j in range(i))
                if abs(w2 - w) < 1e-9: break
                w = w2
            Rm = max(Rm, w - q * M[i][2] + C[i])
        R.append(Rm)
    return R
def charge(M, debit): return sum(longueur(o) / debit / T for _, o, T in M)
def simuler(M, debit, duree=60000, graine=0, aligne=False):
    r = random.Random(graine); n = len(M); proch = [0. if aligne else r.uniform(0, m[2]) for m in M]; file = [[] for _ in M]; t, W = 0., [0.] * n
    while t < duree:
        for i in range(n):
            while proch[i] <= t + 1e-12: file[i].append(proch[i]); proch[i] += M[i][2]
        k = next((i for i in range(n) if file[i]), None)
        if k is None: t = min(proch); continue
        t += longueur(M[k][1]) / debit; W[k] = max(W[k], t - file[k].pop(0))
    return W
ROBOT = [("arrêt", 1, 10), ("synchro", 0, 5)] + [(f"consigne moteur {k}", 8, 5) for k in range(1, 5)] + [(f"mesure moteur {k}", 8, 5) for k in range(1, 5)] + [("centrale inertielle", 8, 10), ("batterie", 6, 100), ("températures", 8, 200), ("diagnostic", 8, 500)]
if __name__ == "__main__":
    for d in (500, 1000):                                # bits par ms = kbit/s
        R = pire(ROBOT, d); print(f"{d} kbit/s, charge {100 * charge(ROBOT, d):.0f} %")
        if R is None: print("   le bus est saturé"); continue
        S = [max(x) for x in zip(*[simuler(ROBOT, d, 20000, g) for g in range(12)], simuler(ROBOT, d, 20000, aligne=True))]
        for (n, _, T), a, b in zip(ROBOT, R, S):
            if n[-1] in "234" and n[-2] == " ": continue
            print(f"   {n:20s} période {T:3d} ms   pire calculé {a:5.2f} ms   pire vu {b:5.2f} ms   {'' if a <= T else 'TROP TARD'}")
