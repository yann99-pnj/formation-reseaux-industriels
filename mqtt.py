"""Un petit MQTT 3.1.1 écrit à la main : serveur et client, sur de vraies connexions TCP (qualité de service 0)."""
import socket, struct, threading
def taille(n):
    s = b""
    while True:
        o, n = n % 128, n // 128; s += bytes([o | (128 if n else 0)])
        if not n: return s
def texte(s): s = s.encode(); return struct.pack(">H", len(s)) + s
def paquet(typ, corps): return bytes([typ]) + taille(len(corps)) + corps
def exact(s, n):
    d = b""
    while len(d) < n:
        x = s.recv(n - len(d))
        if not x: raise ConnectionError
        d += x
    return d
def lire(s):
    typ = exact(s, 1)[0]; n = k = 0
    while True:
        o = exact(s, 1)[0]; n |= (o & 127) << 7 * k; k += 1
        if o < 128: break
    return typ, exact(s, n)
def convient(filtre, sujet):                             # + : un étage quelconque ;  # : tout ce qui suit
    f, s = filtre.split("/"), sujet.split("/")
    for k, x in enumerate(f):
        if x == "#": return True
        if k >= len(s) or x not in ("+", s[k]): return False
    return len(f) == len(s)
class Serveur:
    def __init__(self, port=0): self.s = socket.create_server(("127.0.0.1", port)); self.port = self.s.getsockname()[1]; self.abonnes, self.gardes, self.verrou = [], {}, threading.Lock(); threading.Thread(target=self.accueillir, daemon=True).start()
    def accueillir(self):
        while True: c, _ = self.s.accept(); threading.Thread(target=self.servir, args=(c,), daemon=True).start()
    def diffuser(self, sujet, message, garde=False):
        with self.verrou:
            if garde: self.gardes[sujet] = message
            for c, f in list(self.abonnes):
                if convient(f, sujet): c.sendall(paquet(0x30, texte(sujet) + message))
    def servir(self, c):
        testament, propre = None, False
        try:
            while True:
                typ, d = lire(c)
                if typ == 0x10:                          # CONNECT, avec un message d'adieu éventuel
                    p = 10
                    def champ():
                        nonlocal p
                        n = struct.unpack(">H", d[p:p + 2])[0]; x = d[p + 2:p + 2 + n]; p += 2 + n; return x
                    champ()
                    if d[7] & 4: testament = champ().decode(), champ(), bool(d[7] & 0x20)
                    c.sendall(b"\x20\x02\x00\x00")
                elif typ == 0x82:                        # SUBSCRIBE
                    n = struct.unpack(">H", d[2:4])[0]; f = d[4:4 + n].decode()
                    with self.verrou:
                        c.sendall(b"\x90\x03" + d[:2] + b"\x00"); self.abonnes.append((c, f))
                        for s, m in self.gardes.items():
                            if convient(f, s): c.sendall(paquet(0x31, texte(s) + m))
                elif typ & 0xF0 == 0x30: n = struct.unpack(">H", d[:2])[0]; self.diffuser(d[2:2 + n].decode(), d[2 + n:], typ & 1)
                elif typ == 0xC0: c.sendall(b"\xd0\x00")
                elif typ == 0xE0: propre = True; break
        except (ConnectionError, OSError): pass
        with self.verrou: self.abonnes = [a for a in self.abonnes if a[0] is not c]
        if testament and not propre: self.diffuser(*testament)
        c.close()
class Client:
    def __init__(self, port, nom, testament=None, recu=None):
        self.s = socket.create_connection(("127.0.0.1", port)); drap = 2 | ((4 | 0x20) if testament else 0); d = texte("MQTT") + bytes([4, drap, 0, 60]) + texte(nom)
        if testament: d += texte(testament[0]) + texte(testament[1])
        self.s.sendall(paquet(0x10, d)); assert lire(self.s) == (0x20, b"\0\0"); self.recu = recu; self.pret = threading.Event()
        if recu: threading.Thread(target=self.ecouter, daemon=True).start()
    def ecouter(self):
        try:
            while True:
                typ, d = lire(self.s)
                if typ == 0x90: self.pret.set()
                elif typ & 0xF0 == 0x30: n = struct.unpack(">H", d[:2])[0]; self.recu(d[2:2 + n].decode(), d[2 + n:].decode())
        except (ConnectionError, OSError): pass
    def abonner(self, filtre): self.pret.clear(); self.s.sendall(paquet(0x82, b"\0\1" + texte(filtre) + b"\0")); self.pret.wait(2)
    def publier(self, sujet, message, garde=False): self.s.sendall(paquet(0x31 if garde else 0x30, texte(sujet) + str(message).encode()))
    def quitter(self): self.s.sendall(b"\xe0\x00"); self.s.close()
    def arracher(self): self.s.shutdown(socket.SHUT_RDWR); self.s.close()                  # le câble est coupé : pas d'au revoir
