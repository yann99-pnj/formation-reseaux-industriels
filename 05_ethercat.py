"""Temps de cycle : une trame par appareil, ou une seule trame qui traverse tout le monde ?"""
def fil(octets, mbit=100): return (max(octets, 46) + 18 + 8 + 12) * 8 / mbit                 # µs, en-têtes, préambule et silence compris
def separees(n, sortie, entree): return n * (fil(sortie) + fil(entree)) + 2 * n * 5           # 5 µs de commutateur par trame
def ethercat(n, sortie, entree):
    utile = 2 + n * max(sortie, entree) + 12 * max(1, -(-n * max(sortie, entree) // 1400)); trames = -(-utile // 1486); return sum(fil(min(1486, utile - 1486 * k)) for k in range(trames)) + n * 1.0 + 2 * n * .1    # environ 1 µs par appareil traversé
print("appareils   trames séparées   trame traversante   (12 octets dans chaque sens)")
for n in (4, 16, 50, 100): a, b = separees(n, 12, 12), ethercat(n, 12, 12); print(f"{n:6d}      {a:9.0f} µs      {b:9.0f} µs        {a / b:4.1f} fois plus vite")
u = 12 * 2 / ((46 + 18 + 8 + 12) * 2); print(f"part utile : {100 * u:.0f} % avec des trames séparées, {100 * 50 * 24 / 2 / ((2 + 612 + 18 + 8 + 12)):.0f} % en une seule trame pour 50 appareils")
