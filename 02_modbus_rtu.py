"""Modbus RTU sur RS-485 : trame, somme de contrôle et durée."""
def crc16(d):
    c = 0xFFFF
    for o in d:
        c ^= o
        for _ in range(8): c = c >> 1 ^ 0xA001 if c & 1 else c >> 1
    return c.to_bytes(2, "little")
def question(esclave, adresse, nombre): d = bytes([esclave, 3]) + adresse.to_bytes(2, "big") + nombre.to_bytes(2, "big"); return d + crc16(d)
def reponse(esclave, valeurs): d = bytes([esclave, 3, 2 * len(valeurs)]) + b"".join(v.to_bytes(2, "big") for v in valeurs); return d + crc16(d)
def duree(octets, bauds): return octets * 11 / bauds * 1e3       # 11 bits par octet : départ, 8 bits, parité, arrêt
if __name__ == "__main__":
    q, r = question(17, 0x6B, 3), reponse(17, [555, 0, 100]); print("question", q.hex(" ")); print("réponse ", r.hex(" ")); print("vérification : le reste vaut", crc16(r).hex(), "sur une trame juste")
    print("\nlire 10 registres sur 12 variateurs, l'un après l'autre")
    for b in (9600, 19200, 115200, 1000000):
        s = max(1.75, 3.5 * 11 / b * 1e3) if b > 19200 else 3.5 * 11 / b * 1e3; t = duree(8, b) + s + 4 + duree(25, b) + s; print(f"  {b:7d} bauds : {t:5.1f} ms par variateur, {12 * t:6.0f} ms le tour complet")
    print("à haut débit, le temps de réponse de l'esclave (4 ms ici) et les silences dominent")
