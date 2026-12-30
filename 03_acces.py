"""Qui a le droit de parler ? Quatre règles sur le même câble : attente moyenne et pire cas."""
import numpy as np
N, TM, DUREE = 10, .5, 60000.                            # 10 stations, message de 0,5 ms, une minute simulée (ms)
def arrivees(charge, r): return [np.cumsum(r.exponential(N * TM / charge, int(DUREE / (N * TM) * charge * 1.4) + 20)) for _ in range(N)]
def simuler(regle, charge, graine=0):
    r = np.random.default_rng(graine); A = arrivees(charge, r); A = [a[a < DUREE] for a in A]; i = [0] * N; t, W, tour, perdus = 0., [], 0, 0
    while t < DUREE:
        pret = [k for k in range(N) if i[k] < len(A[k]) and A[k][i[k]] <= t]
        if regle == "maître":                            # le maître interroge chacun à son tour, même s'il n'a rien à dire
            k = tour % N; tour += 1; t += .12
            if k in pret: W.append(t - A[k][i[k]]); i[k] += 1; t += TM
        elif regle == "jeton":
            k = tour % N; tour += 1; t += .04
            if k in pret: W.append(t - A[k][i[k]]); i[k] += 1; t += TM
        elif not pret: t = min((A[k][i[k]] for k in range(N) if i[k] < len(A[k])), default=DUREE)
        elif regle == "priorité": k = pret[0]; W.append(t - A[k][i[k]]); i[k] += 1; t += TM
        else:                                            # chacun tente sa chance ; deux à la fois : collision, tout est perdu
            e = [k for k in pret if r.random() < .25]
            if len(e) == 1: k = e[0]; W.append(t - A[k][i[k]]); i[k] += 1; t += TM
            else: t += .05 if not e else TM * .4
    return np.mean(W), np.percentile(W, 99), np.max(W)
print("attente en ms : moyenne / 99 % / pire   (un message dure 0,5 ms)"); print(f"{'charge':28s}{'20 %':>26s}{'50 %':>26s}{'80 %':>26s}")
for g, nom in (("maître", "maître-esclave"), ("jeton", "jeton qui circule"), ("priorité", "priorité (CAN)"), ("hasard", "au hasard, avec collisions")): print(f"{nom:28s}" + "".join("{:>26s}".format("/".join(f"{x:.1f}" for x in simuler(g, c))) for c in (.2, .5, .8)))
