# Private 5G Smart Factory - Edge Monitoring Dashboard

Dashboard de supervision de la plateforme Edge, développé
avec Streamlit, Plotly, Python, MQTT et Kubernetes.

## Fonctionnalités

- Overview : compteurs, débit MQTT et état des pods.
- IoT Monitoring : température, vibrations et capteurs.
- AGV Monitoring : position, vitesse et batterie.
- Traffic Manager : classification, séquences et latences récentes.
- Performance Analysis : comparaison FIFO et PRIORITY
  pour les scénarios T1, T2 et T3.

## Prérequis

- Python 3.10 ou supérieur.
- Python venv et pip.
- Cluster Kubernetes/K3s opérationnel.
- Broker Mosquitto accessible.
- Traffic Manager déployé.
- kubectl configuré avec les permissions de lecture
  des pods et des logs.

## Installation

Depuis la racine du dépôt :

```bash
cd dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuration MQTT

Modifier le fichier .env selon votre architecture :

```env
MQTT_HOST=127.0.0.1
MQTT_PORT=31883
```

Cette configuration correspond à un broker Mosquitto
exposé en NodePort sur la même VM que le dashboard.

Vérifier le service :

```bash
kubectl get svc mosquitto -n default
```

Adapter le host et le port si nécessaire.

Topics MQTT utilisés :

- factory/iot/+/data
- factory/agv/+/telemetry

## Lancement

Depuis le dossier dashboard :

```bash
streamlit run dashboard.py --server.address 0.0.0.0 --server.port 8501
```

## Accès depuis le PC hôte

Si la VM utilise VirtualBox en mode NAT, ajouter
une règle de redirection de ports :

- Nom : Dashboard
- Protocole : TCP
- IP hôte : 127.0.0.1
- Port hôte : 8501
- IP invité : adresse IP de la VM
- Port invité : 8501

Ouvrir ensuite dans le navigateur du PC :

http://localhost:8501

## Test de fonctionnement

1. Ouvrir le dashboard.
2. Vérifier MQTT Broker Connected.
3. Lancer les simulateurs de la plateforme.
4. Vérifier les compteurs et les graphiques.

Pour le scénario T1 :

- 5 capteurs IoT.
- 1 AGV.
- 100 messages par équipement.
- 600 messages attendus.

## Résultats historiques

Les KPI sont chargés depuis :

results/traffic_manager_kpis.csv

## Limitations

- Les données MQTT sont stockées en mémoire.
- Les compteurs sont réinitialisés au redémarrage.
- Le débit correspond aux messages reçus par le dashboard.
- Les KPI récents du Traffic Manager proviennent des logs.
- Les commandes Kubernetes utilisent le namespace default
  et le deployment traffic-manager.
- Adapter ces paramètres si l'architecture est différente.
- Le dashboard ne possède pas de système d'authentification.
  Ne pas exposer directement sur Internet.

## Technologies

Python, Streamlit, Plotly, Pandas, Paho MQTT,
Mosquitto, Kubernetes et K3s.
