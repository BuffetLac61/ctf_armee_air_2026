# CTF Armée de l'Air — Injection MAVLink (Root-Me)

Boîte à outils et writeup pour un challenge d'analyse réseau / sécurité des
drones : identifier une connexion illégitime dans une capture `pcapng`,
décoder la commande **MAVLink** injectée, puis **rejouer l'attaque** sur le
sandbox du challenge.

> ⚠️ **Usage autorisé uniquement.** Ce dépôt est un support pédagogique de CTF.
> Les scripts n'agissent que sur la cible que vous indiquez : ne les lancez que
> contre un système dont vous avez l'autorisation explicite (sandbox du
> challenge, banc de test, ou simulateur ArduPilot SITL local). MAVLink n'étant
> ni chiffré ni authentifié par défaut, ces techniques triviales illustrent
> précisément *pourquoi* la signature MAVLink 2 et un lien chiffré sont
> nécessaires en opérationnel.

## Le scénario

Une capture montre le trafic entre un **drone** (`192.0.2.21`) et sa **station
sol** (`192.0.2.10`) en MAVLink sur UDP/14550. Un attaquant usurpe l'IP et la
MAC de la station, mais se trahit au niveau applicatif : il émet avec le
**sysid 42** au lieu du 255 d'une vraie GCS. Il injecte une fausse position
GPS (GPS_INPUT) et une commande **DO_SET_MODE** forçant le drone en mode
**GUIDED**.

Le détail de l'investigation est dans [`docs/analysis.md`](docs/analysis.md).

## Structure

```
ctf-armee2air-mavlink/
├── README.md
├── requirements.txt
├── .gitignore
├── docs/
│   └── analysis.md          # writeup forensic complet (du pcap au flag)
└── src/
    ├── decode_frame.py      # décode une trame hex copiée depuis Wireshark
    ├── recon.py             # écoute passive : inventaire des systèmes MAVLink
    └── attack_set_mode.py   # rejeu de l'injection DO_SET_MODE
```

## Installation

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

### 1. Décoder une trame vue dans Wireshark

Clic droit sur le champ `Data` > *Copier* > *...en tant que flux d'octets hex*,
puis :

```bash
python3 src/decode_frame.py fd200000b02a014c00000000803f00007041<...>b0000101f814
```

Affiche l'en-tête octet par octet puis le payload en champs nommés.

### 2. Repérer l'intrus sur un flux live

```bash
python3 src/recon.py --host 127.0.0.1 --seconds 10
```

Liste chaque `(sysid, compid)` vu, avec type d'appareil et autopilote. Un sysid
inattendu à côté du drone légitime est votre suspect.

### 3. Rejouer l'attaque

Contre le sandbox du challenge :

```bash
python3 src/attack_set_mode.py \
    --host sandbox.armee-air-espace.challenges.root-me.pro --port 5760
```

Options utiles :

| Option | Rôle | Défaut |
|---|---|---|
| `--mode` | mode à forcer (nom ArduPlane ou numéro) | `GUIDED` |
| `--source-system` | sysid usurpé | `42` (comme la capture) |
| `--target-system` | sysid du drone | `1` |
| `--port` | port TCP | `5760` |

Le script se connecte, attend un HEARTBEAT, envoie `DO_SET_MODE`, lit le
`COMMAND_ACK` et vérifie le mode réel du drone.

## S'entraîner hors ligne (recommandé)

Le sandbox et le simulateur **ArduPilot SITL** exposent la même interface
`tcp:...:5760`. Pour tester sans aucun risque :

```bash
# installe ArduPilot puis, depuis le dossier ArduPlane :
sim_vehicle.py -v ArduPlane --out tcp:127.0.0.1:5760
# dans un autre terminal :
python3 src/attack_set_mode.py --host 127.0.0.1
```

## Références

- Guide pymavlink : https://mavlink.io/en/mavgen_python/
- Jeu de messages commun : https://mavlink.io/en/messages/common.html
- Interface MAVLink d'ArduPilot : https://ardupilot.org/dev/docs/mavlink-commands.html
- Dépôt pymavlink : https://github.com/ArduPilot/pymavlink
