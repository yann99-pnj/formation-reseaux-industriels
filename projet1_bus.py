"""Projet 1 : dimensionner le bus CAN d'un bras à six moteurs, puis l'agrandir sans rien casser."""
from importlib import import_module
C = import_module("04_reponse_can")
def bras(n, T, capteurs=True): return [("arrêt", 1, 10), ("synchro", 0, T)] + [(f"consigne {k}", 8, T) for k in range(1, n + 1)] + [(f"mesure {k}", 8, T) for k in range(1, n + 1)] + ([("effort", 8, T), ("pince", 4, 20), ("diagnostic", 8, 500)] if capteurs else [])
def verdict(M, d):
    if C.charge(M, d) >= 1: return "saturé", None
    R = C.pire(M, d); return ("tient" if all(r <= m[2] for r, m in zip(R, M)) else "RATE"), max(r / m[2] for r, m in zip(R, M))
print("bras à six axes : débit et période de commande"); print("             " + "".join(f"{T:>14d} ms" for T in (1, 2, 4, 5, 10)))
for d in (250, 500, 1000):
    print(f"{d:5d} kbit/s " + "".join("{:>17s}".format(f"{100 * C.charge(bras(6, T), d):.0f} % {verdict(bras(6, T), d)[0]}") for T in (1, 2, 4, 5, 10)))
print("\ncombien d'axes à 1 Mbit/s ?")
for T in (2, 4, 5): print(f"  période {T} ms : {max(n for n in range(1, 40) if verdict(bras(n, T), 1000)[0] == 'tient')} axes")
mauvais = sorted(bras(6, 4), key=lambda m: -m[2]); R = C.pire(mauvais, 1000); B = C.pire(bras(6, 4), 1000)
print("\nordre des priorités (4 ms, 1 Mbit/s), pire temps de réponse"); [print(f"  {n:12s} bien rangé {B[[m[0] for m in bras(6, 4)].index(n)]:.2f} ms   à l'envers {R[[m[0] for m in mauvais].index(n)]:.2f} ms") for n in ("arrêt", "consigne 6", "mesure 6")]
fou = [("bavard", 8, .15)] + bras(6, 4); print("\nun nœud en panne envoie sans cesse avec la priorité la plus haute : charge", f"{100 * C.charge(fou, 1000):.0f} %,", verdict(fou, 1000)[0]); W = C.simuler(fou, 1000, 5000); print(f"  l'arrêt attend jusqu'à {W[1]:.2f} ms, la mesure 6 {'ne part plus jamais' if W[14] == 0 else f'jusqu’à {W[14]:.0f} ms'}")
