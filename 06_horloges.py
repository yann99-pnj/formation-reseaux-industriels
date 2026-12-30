"""Mettre des horloges d'accord (PTP) : quatre dates, un décalage, un délai."""
import numpy as np
r = np.random.default_rng(0)
def synchroniser(asym=0., gigue=.05, derive=40e-6, duree=60., periode=1., asserv=True):
    dec, cor, freq, E = 350., 0., 0., []                 # µs ; l'horloge de l'esclave dérive de 40 ppm
    for k in range(int(duree / periode)):
        dec += (derive * 1e6 + freq) * periode; aller, retour = 5 + asym + abs(r.normal(0, gigue)), 5 + abs(r.normal(0, gigue)); t = k * periode * 1e6
        t1 = t; t2 = t + aller + dec; t3 = t2 + 100; t4 = t3 - dec + retour
        e = ((t2 - t1) - (t4 - t3)) / 2                  # décalage estimé : juste si l'aller vaut le retour
        dec -= e if k == 0 or not asserv else .7 * e; freq -= .3 * e / periode * asserv; E.append(dec)
    return np.array(E)
print(f"sans rien faire : 40 µs d'écart de plus chaque seconde, 3,5 s par jour")
for nom, k in (("corriger chaque seconde", dict(asserv=False)), ("corriger aussi la fréquence", {}), ("switch ordinaire, gigue 5 µs", dict(gigue=5.)), ("câble asymétrique de 2 µs", dict(asym=2.))): e = synchroniser(**k)[20:]; print(f"  {nom:30s} écart typique {np.sqrt((e ** 2).mean()):6.2f} µs, moyen {e.mean():+5.2f} µs")
