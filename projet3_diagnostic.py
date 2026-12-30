"""Projet 3 : un médecin pour le bus. Il apprend ce qui est normal, puis nomme la panne."""
import random, statistics as st
PLAN = {0x080: (5, 0), 0x201: (5, 8), 0x202: (5, 8), 0x181: (5, 8), 0x182: (5, 8), 0x300: (10, 8), 0x700: (100, 1)}   # identifiant : période (ms), octets
def journal(duree=4000, panne=None, graine=0, debut=1500):
    r = random.Random(graine); J = []
    for i, (T, n) in PLAN.items():
        t, k = r.uniform(0, T), 0
        while t < duree:
            actif = panne and t > debut; der = r.gauss(0, .08); garde = True
            if actif and panne == "nœud perdu" and i in (0x182, 0x202): garde = False
            if actif and panne == "horloge lente" and i == 0x300: t += 2.5
            if actif and panne == "faux contact" and i == 0x181 and r.random() < .35: garde = False
            if garde: J.append((t + der, i, (k // 256 if 0 else k % 256) if not (actif and panne == "calcul figé" and i == 0x201) else 77))
            t += T; k += 1
    if panne == "intrus":
        t = debut
        while t < duree: J.append((t, 0x201, r.randrange(256))); t += r.uniform(3, 9)
    if panne == "inconnu": J += [(debut + 50 * k, 0x3A5, 0) for k in range(int((duree - debut) / 50))]
    return sorted(J)
def apprendre(J): return {i: st.median(b - a for a, b in zip(x, x[1:])) for i in {j[1] for j in J} if len(x := [t for t, k, _ in J if k == i]) > 3}
def ausculter(J, N, fen=400):
    """Regarde des fenêtres de 0,4 s. Rend le premier symptôme et sa date."""
    t = 0
    while t + fen <= J[-1][0]:
        F = [j for j in J if t <= j[0] < t + fen]; S = []
        for i in {j[1] for j in F} - set(N): S.append(f"identifiant inconnu {i:03X}h")
        for i, T in N.items():
            x = [(a, c) for a, k, c in F if k == i]; att = fen / T
            if att < 3.5: continue
            if not x: S.append(f"{i:03X}h absent"); continue
            sauts = [(b[1] - a[1]) % 256 for a, b in zip(x, x[1:])]; m = st.median(b[0] - a[0] for a, b in zip(x, x[1:])) if len(x) > 2 else 0
            if len(x) > 1.2 * att: S.append(f"{i:03X}h trop fréquent, compteur incohérent" if sum(s != 1 for s in sauts) > len(sauts) / 4 else f"{i:03X}h trop fréquent")
            elif all(s == 0 for s in sauts) and len(sauts) > 3: S.append(f"{i:03X}h compteur figé")
            elif any(s > 1 for s in sauts) and len(x) < .95 * att: S.append(f"{i:03X}h trames manquantes ({sum(s - 1 for s in sauts if s > 1)} trous)")
            elif m > 1.15 * T: S.append(f"{i:03X}h ralenti : {m:.1f} ms au lieu de {T:.1f}")
        if S: return t + fen, S
        t += fen / 4
    return None, []
CAUSE = [("inconnu", "un appareil non prévu est branché"), ("incohérent", "deux émetteurs avec le même identifiant : intrus ou adresse en double"), ("figé", "le nœud émet, mais son programme est bloqué"), ("absent", "nœud éteint ou câble coupé"), ("manquantes", "faux contact, bout de ligne, parasites"), ("ralenti", "nœud surchargé ou mal réglé")]
if __name__ == "__main__":
    N = apprendre(journal(graine=99)); fausses = sum(ausculter(journal(graine=100 + g), N)[0] is not None for g in range(100)); print(f"bus sain : {fausses} fausse alerte sur 100 enregistrements de 4 s"); print("panne provoquée à 1500 ms")
    for p in ("nœud perdu", "calcul figé", "horloge lente", "faux contact", "intrus", "inconnu"):
        R = [ausculter(journal(panne=p, graine=g), N) for g in range(40)]; ok = [t for t, _ in R if t and t > 1500]; s = R[0][1]; print(f"  {p:14s} vue {len(ok)}/40, en {st.mean(ok) - 1500:3.0f} ms : {'; '.join(s[:2])}\n                   → {next(c for m, c in CAUSE if any(m in x for x in s))}")
