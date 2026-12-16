# Deploiement continu avec Argo CD (partie de MIM)

Argo CD surveille le dossier `k8s/` de la branche `main`.
Des que `main` change (par exemple le commit `deploy: ...` du pipeline),
Argo CD applique la nouvelle version dans K3s, sans commande manuelle.

## A faire une seule fois par l'equipe infra (sur la VM K3s)

1. Installer Argo CD :

       kubectl create namespace argocd
       kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
       kubectl -n argocd rollout status deploy/argocd-repo-server --timeout=300s

2. Declarer l'application (le depot et l'image GHCR sont publics :
   pas de cle ni de mot de passe a ajouter) :

       kubectl apply -f argocd/application.yaml

3. Verifier, puis envoyer la sortie de ces commandes a MIM :

       kubectl get pods -n argocd
       kubectl get application -n argocd smart-factory
       kubectl get deploy,svc,job,pods -n default

   Attendu : `SYNC STATUS = Synced`, `HEALTH STATUS = Healthy`,
   le pod `mosquitto` en `Running` et le Job `sim-load` en `Complete`.

## Comment ca marche ensuite
- Push sur `main` -> le pipeline publie l'image et met a jour `k8s/simulators-job.yaml`.
- Argo CD voit le changement (en 3 minutes maximum) et redeploie.
- Le Job `sim-load` est un hook `PostSync` : il est supprime puis relance
  a chaque synchronisation, une fois Mosquitto pret.
- `selfHeal` : une modification faite a la main dans le cluster est annulee.
- `prune` : un fichier supprime de `k8s/` est supprime du cluster.
- Retour arriere : `git revert` du commit `deploy: ...`.

## En cas de probleme
    kubectl describe application -n argocd smart-factory
    kubectl logs -n default job/sim-load
