# Private 5G Smart Factory

Mini-usine intelligente : capteurs IoT et AGV simulés, MQTT, plateforme Edge K3s, avec deux slices :
- **Slice 1 (capteurs IoT)** : priorité à la fiabilité (MQTT QoS 1)
- **Slice 2 (AGV)** : priorité à la faible latence (QoS 0)

## Versions utilisées
| Outil | Version |
|---|---|
| K3s | v1.31.4+k3s1 |
| Python | 3.12.3 |
| paho-mqtt | 2.1.0 |
| matplotlib | 3.9.2 |
| Mosquitto (image) | eclipse-mosquitto:2.0.20 |
| Image simulateurs | smart-factory-sim:0.2.1 |

## Structure
- `k8s/` : manifestes Kubernetes (Mosquitto, Job des simulateurs)
- `simulators/` : simulateurs IoT/AGV, générateur de charge, Dockerfile
- `scripts/` : collecte des mesures, calcul des KPIs, graphiques
- `traffic-manager/` : Traffic Manager (Membre B)
- `docs/` : documentation, `contrat-messages.md` (format des messages)

## Prérequis
- Ubuntu avec accès `sudo`
- `sudo apt install -y curl git docker.io python3-venv python3-pip mosquitto-clients`

## Installation (VM de référence)
1. Installer K3s :
   `curl -sfL https://get.k3s.io | INSTALL_K3S_VERSION="v1.31.4+k3s1" sh -`
2. Déployer Mosquitto : `kubectl apply -f k8s/mosquitto.yaml`
   (accessible sur le port NodePort 31883)
3. Construire et importer l'image des simulateurs :
   `cd simulators && sudo docker build -t smart-factory-sim:0.2.1 .`
   `sudo docker save smart-factory-sim:0.2.1 | sudo k3s ctr images import -`
4. Lancer les simulateurs : `kubectl apply -f k8s/simulators-job.yaml`

## Lancer une mesure
1. Environnement Python : `python3 -m venv .venv && source .venv/bin/activate && pip install -r simulators/requirements.txt -r scripts/requirements.txt`
2. Collecteur : `DURATION=30 python3 scripts/collector.py`
3. En parallèle : `cd simulators && NB_IOT=5 NB_AGV=2 COUNT=20 python3 load_generator.py`
4. KPIs : `python3 scripts/kpis.py`
5. Graphiques : `python3 scripts/plot_kpis.py` (image dans `results/kpis.png`)

## Variables d'environnement
`MQTT_HOST`, `MQTT_PORT`, `NB_IOT`, `NB_AGV`, `COUNT`, `INTERVAL`, `DURATION`, `LOG_DIR`.

## Règles
- Mêmes versions partout, jamais de tag `latest`.
- Aucun mot de passe ni token dans Git.
- Tous les tests de latence se font sur la VM de référence (celle avec K3s).

## Traffic Manager
À compléter par le Membre B.

## Pipeline CI/CD
Voir `docs/pipeline.md`. Apres chaque push, faites `git pull` (le pipeline ajoute un commit).
