"""Pourquoi une ligne RS-485 a besoin d'une résistance à chaque bout : le signal rebondit."""
import numpy as np
Z0, V = 120., 2e8                                       # impédance du câble (ohms), vitesse (m/s)
def recevoir(L, bauds, Rfin, Rsource=54., bits=(0, 1, 0, 1, 1, 0, 0, 1), perte=.004):
    """Tension au bout du câble. Le front fait l'aller, rebondit, revient, et ainsi de suite."""
    gfin = 1. if Rfin is None else (Rfin - Z0) / (Rfin + Z0); gs = (Rsource - Z0) / (Rsource + Z0); T = L / V; tb = 1 / bauds; dt = min(tb / 200, T / 5); t = np.arange(0, len(bits) * tb, dt)
    b = np.array(bits)[np.minimum((t / tb).astype(int), len(bits) - 1)] * 4. - 2.; v = np.zeros(len(t)); a = 10 ** (-perte * L / 20)
    for k in range(40):
        d = int(round((2 * k + 1) * T / dt))
        if d >= len(t): break
        g = Z0 / (Z0 + Rsource) * a ** (2 * k + 1) * (gs * gfin) ** k * (1 + gfin); v[d:] += g * (b[:len(t) - d] - b[0]); 
    u = Z0 / (Z0 + Rsource) * b[0]; return t, v + u * (1 if Rfin is None else 2 * Rfin / (Rfin + Z0)), b
if __name__ == "__main__":
    print("coefficient de réflexion : 120 ohms", (120 - Z0) / (120 + Z0), ", 60 ohms", round((60 - Z0) / (60 + Z0), 2), ", bout ouvert 1.0")
    print("plus grand rebond juste après un front, en % du niveau final, et temps pour se calmer à 5 %")
    for L in (10, 100, 400):
        for nom, R in (("ouvert", None), ("120 ohms", 120.)):
            t, v, b = recevoir(L, 20e3, R, bits=(0, 1), perte=.004); i = len(t) - 1; fin, deb = v[i], v[len(t) // 2 - 1]; w = v[len(t) // 2:]; tt = t[len(t) // 2:] - t[len(t) // 2] - L / V; ec = abs(w - fin) / abs(fin - deb); m = (tt > 0) & (ec > .05)
            print(f"  {L:4d} m  {nom:9s} dépassement {100 * max(0, (w.max() - fin) / (fin - deb)):3.0f} %   calme après {1e6 * (tt[m].max() if m.any() else 0):5.2f} µs" + (f"   (un bit à 1 Mbit/s dure 1 µs)" if L == 100 and R else ""))
