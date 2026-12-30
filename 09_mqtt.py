import time; from mqtt import Serveur, Client, convient, paquet, texte
b = Serveur(); recus = []; ecran = Client(b.port, "ecran", recu=lambda s, m: recus.append((s, m)))
robot = Client(b.port, "robot1", testament=("atelier/robot1/etat", "hors ligne")); robot.publier("atelier/robot1/etat", "en ligne", garde=True); time.sleep(.1)
ecran.abonner("atelier/+/etat"); time.sleep(.05); print("l'écran s'abonne après coup et reçoit quand même :", recus)
ecran.abonner("atelier/robot1/batterie"); robot.publier("atelier/robot1/batterie", 87); robot.publier("atelier/robot1/temperature", 41); time.sleep(.1); print("un seul des deux messages l'intéresse :", recus[-1], len(recus), "reçus en tout")
robot.arracher(); time.sleep(.1); print("câble arraché, le serveur annonce :", recus[-1])
print("motifs :", {f: convient(f, "atelier/robot1/etat") for f in ("atelier/#", "atelier/+/etat", "atelier/+", "#", "atelier/robot2/etat")})
p = paquet(0x30, texte("atelier/robot1/batterie") + b"87"); print(f"message complet : {len(p)} octets pour 2 octets utiles :", p.hex(" "))
