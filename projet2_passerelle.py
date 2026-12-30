"""Projet 2 : relier un vieux variateur Modbus RTU (port série) à un tableau de bord MQTT."""
import os, pty, select, threading, time, tty, random; from importlib import import_module; from mqtt import Serveur, Client
M = import_module("02_modbus_rtu"); r = random.Random(3)
class Variateur(threading.Thread):                       # un vrai port série virtuel : l'autre bout croit parler à un appareil
    def __init__(self): super().__init__(daemon=True); self.fd, e = pty.openpty(); tty.setraw(self.fd); tty.setraw(e); self.port = os.ttyname(e); self.garde = e; self.mesures = [1450, 32, 415]; self.muet = False; self.bruit = 0.
    def run(self):
        while True:
            d = os.read(self.fd, 64)
            if self.muet or len(d) != 8 or M.crc16(d[:6]) != d[6:] or d[0] != 5: continue
            a, n = int.from_bytes(d[2:4], "big"), int.from_bytes(d[4:6], "big"); rep = bytearray(M.reponse(5, self.mesures[a:a + n]))
            if r.random() < self.bruit: rep[r.randrange(len(rep))] ^= 1 << r.randrange(8)
            os.write(self.fd, rep[:4]); time.sleep(.002); os.write(self.fd, rep[4:])        # la réponse arrive en deux morceaux
def interroger(fd, esclave, adresse, n, attente=.05, essais=3):
    for e in range(essais):
        while select.select([fd], [], [], 0)[0]: os.read(fd, 256)                            # on jette les restes
        os.write(fd, M.question(esclave, adresse, n)); d, fin = b"", time.time() + attente
        while len(d) < 5 + 2 * n and (t := fin - time.time()) > 0:
            if select.select([fd], [], [], t)[0]: d += os.read(fd, 64)
        if len(d) == 5 + 2 * n and d[0] == esclave and M.crc16(d[:-2]) == d[-2:]: return [int.from_bytes(d[3 + 2 * k:5 + 2 * k], "big") for k in range(n)], e
    return None, essais
b = Serveur(); v = Variateur(); v.start(); fd = os.open(v.port, os.O_RDWR | os.O_NOCTTY); vus = []
ecran = Client(b.port, "ecran", recu=lambda s, m: vus.append((s, m))); ecran.abonner("atelier/pompe/#"); pont = Client(b.port, "passerelle", testament=("atelier/pompe/etat", "passerelle perdue"))
NOMS, dernier, etat = ("vitesse", "courant", "tension"), {}, None
def cycle():
    global etat
    x, reprises = interroger(fd, 5, 0, 3); e = "en ligne" if x else "variateur muet"
    if e != etat: pont.publier("atelier/pompe/etat", e, garde=True); etat = e
    for n, y in zip(NOMS, x or []):
        if n not in dernier or abs(y - dernier[n]) > .01 * dernier[n]: pont.publier(f"atelier/pompe/{n}", y, garde=True); dernier[n] = y   # on n'envoie que ce qui change
    return x, reprises
cycle(); time.sleep(.05); print("premier tour :", vus); vus.clear()
for _ in range(50): v.mesures[0] = 1450 + r.randint(-5, 5); cycle()
time.sleep(.05); print("50 tours, vitesse presque stable :", len(vus), "message(s) au lieu de 150"); v.bruit = .3; n = [cycle() for _ in range(200)]; print("30 % des réponses abîmées :", sum(x is not None for x, _ in n), "lectures justes sur 200,", sum(k for _, k in n), "reprises, valeurs aberrantes :", sum(x is not None and not (1440 <= x[0] <= 1460 and x[1:] == [32, 415]) for x, _ in n))
v.bruit = 0; v.muet = True; vus.clear(); cycle(); time.sleep(.05); print("variateur débranché :", vus[-1]); v.muet = False; cycle(); time.sleep(.05); print("rebranché :", vus[-1]); pont.arracher(); time.sleep(.1); print("passerelle arrêtée net :", vus[-1])
