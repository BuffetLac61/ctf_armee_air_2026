# Analyse forensic — injection MAVLink

Writeup de l'investigation sur la capture `datalink-20261109-063430.pcapng`,
menant à l'identification de l'intrus puis au rejeu de l'attaque.

## 1. Contexte de la capture

- Transport : **UDP**, port source et destination **14550** (port standard des
  stations sol MAVLink).
- Deux hôtes légitimes :
  - `192.0.2.21` — le **drone** (MAC `02:00:5e:00:02:15`)
  - `192.0.2.10` — la **station sol** / GCS (MAC `02:00:5e:00:02:0a`)
- Le gros du trafic est un flux de télémétrie de `.21` vers `.10` toutes les
  quelques millisecondes.

## 2. Qui est le drone, qui est la station ?

Déduit du contenu d'un paquet de télémétrie émis par `.21` :

| Indice | Observation |
|---|---|
| msgid 30 = **ATTITUDE** | message émis par un appareil en vol, pas par une station |
| **sysid 1 / compid 1** | valeur par défaut d'un autopilote (le composant 1) |
| Volume & cadence | flux continu `.21 → .10`, typique d'un drone vers sa GCS |

Conclusion : `.21` = drone, `.10` = station sol.

## 3. Pourquoi le filtre `ip.src` ne révèle rien

MAVLink sur UDP n'a ni poignée de main ni authentification de couche réseau.
L'en-tête IP et l'adresse MAC peuvent être **forgés** (ex. avec Scapy).
L'attaquant a copié l'IP **et** la MAC de la station sol, donc un filtre du
type `!(ip.src == ...)` ne sort rien. La distinction est à chercher **dans la
couche applicative MAVLink**, que l'attaquant a moins soignée.

## 4. Identification de l'intrus

En ajoutant des colonnes personnalisées (Wireshark ≥ 4.4) sur les tranches
d'octets du champ `data.data` :

| Colonne | Expression |
|---|---|
| sysid | `data.data[5]` |
| compid | `data.data[6]` |
| seq | `data.data[4]` |
| msgid | `data.data[7:3]` |

Le trafic légitime du drone est en **sysid 1**. Apparaît un flux parallèle en
**sysid 42** (`0x2a`) — c'est l'intrus. Il usurpe l'IP/MAC de la station mais
signe ses messages MAVLink avec sa propre identité applicative.

Deux familles de messages viennent du sysid 42 :

- **GPS_INPUT** (msgid 232, `0xE8`), ~5 Hz : injection d'une fausse position GPS.
- Un **COMMAND_LONG** isolé (msgid 76, `0x4C`) : la commande cœur de l'attaque.

Indices complémentaires :

- **Rupture de séquence** : les GPS_INPUT suivent leur propre compteur ; la
  commande arrive avec un `seq` qui ne s'inscrit pas dans cette suite → émetteur
  logiciel distinct.
- **CRC valide** : le checksum des trames se recalcule correctement → l'attaquant
  utilise une vraie librairie MAVLink, pas des octets tapés à la main.

## 5. La commande injectée

Trame COMMAND_LONG décodée :

```
fd 20 00 00 b0 2a 01 4c 00 00 | payload (32o) | f8 14
magic len flags  seq sys cmp  msgid
```

- Émetteur : **sysid 42 / compid 1**
- Destinataire : **target_system 1 / target_component 1** (l'autopilote)
- Commande : **176 = MAV_CMD_DO_SET_MODE**
- param1 = `1.0` → `MAV_MODE_FLAG_CUSTOM_MODE_ENABLED`
- param2 = `15.0` → **custom_mode 15 = GUIDED** (sur ArduPlane)
- Checksum `f8 14` : **valide** (recalculé).

Sens de l'attaque : forcer le drone en mode **GUIDED**, dans lequel il obéit
aux ordres de position externes — à combiner avec le flux GPS_INPUT falsifié
pour le détourner.

## 6. Flag

Format attendu `RM{AAAA-MM-JJThh:mm:ssZ:MAV_CMD_...}`, horodatage du paquet de
commande **en UTC** (Wireshark affiche l'heure locale par défaut ; le nom du
fichier `...-063430` confirme le décalage de +1 h en novembre) :

```
RM{2026-11-09T06:41:27Z:MAV_CMD_DO_SET_MODE}
```

## 7. Rejeu

Voir `../src/attack_set_mode.py`. En TCP (port 5760 du sandbox / de SITL) on se
connecte en client : pas besoin d'usurper l'IP, l'identité d'attaquant se joue
au niveau MAVLink via `source_system=42`. Le script reconstruit la trame
COMMAND_LONG **octet pour octet** identique à celle de la capture.
