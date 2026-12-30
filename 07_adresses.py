import ipaddress as ip
R = ip.ip_network("192.168.10.0/24"); print("réseau de l'atelier", R, ":", R.num_addresses - 2, "appareils au plus, masque", R.netmask)
print("découpé en quatre :"); [print(f"  {s}   de {list(s.hosts())[0]} à {list(s.hosts())[-1]}, diffusion {s.broadcast_address}   {n}") for s, n in zip(R.subnets(new_prefix=26), ("automates", "robots", "caméras", "supervision"))]
def parle(a, b, m): return ip.ip_address(b) in ip.ip_network(f"{a}/{m}", strict=False)
for a, b, m in (("192.168.10.20", "192.168.10.70", 24), ("192.168.10.20", "192.168.10.70", 26), ("192.168.10.20", "192.168.11.5", 24)): print(f"{a}/{m} joint {b} {'directement' if parle(a, b, m) else 'seulement par un routeur'}")
