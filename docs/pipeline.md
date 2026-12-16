# Pipeline CI/CD (partie de MIM)

## Ce que fait le pipeline
Fichier : `.github/workflows/ci.yml`. Il se lance a chaque push et a chaque pull request.

1. Verifie le code Python de `simulators/` (ruff, erreurs uniquement).
2. Construit l'image Docker a partir de `simulators/Dockerfile`.
3. Publie l'image sur GHCR : `ghcr.io/helkourd5841-hash/smart-factory-sim:sha-<commit>`.
4. Ecrit cette version dans `k8s/simulators-job.yaml` et fait un commit signe `github-actions[bot]`.

Les etapes 3 et 4 ne tournent que sur un push, pas sur une pull request.

## Ce que ca change pour l'equipe
- Plus besoin de `docker build` ni de `docker save | k3s ctr images import` a la main.
- Apres chaque push, le robot ajoute un commit `deploy: ...` : faites **toujours `git pull`** avant de travailler.
- La version qui doit tourner est celle ecrite dans `k8s/` (Git = source de verite).
- Retour arriere : `git revert` du commit `deploy: ...`.

## Regles respectees
- Jamais de tag `latest` : chaque image porte le numero du commit.
- Aucun secret dans Git : le pipeline utilise le jeton temporaire `GITHUB_TOKEN`.
- Permissions minimales : lire/ecrire le depot et publier des images, rien d'autre.

## Reste a faire (depend de l'equipe infra)
- Installer Argo CD dans le K3s de la VM de reference, pour qu'il deploie `k8s/` automatiquement.
- Donner a K3s l'acces a l'image GHCR (depot prive).
