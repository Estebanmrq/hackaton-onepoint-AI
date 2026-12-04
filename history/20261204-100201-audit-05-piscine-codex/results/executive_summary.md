# Synthèse exécutive — audit Codex : `projets/audit-05-piscine`

Audit indépendant de la version `b24e4b4`, réalisé le 4 décembre 2026. La revue a exploité les artefacts `raw/audit-05-piscine/` et lu le code cible sans le lancer.

**Risque global : modéré à élevé**, surtout à cause de la dépendance `compression` connue vulnérable et de la configuration de démarrage qui accepte le secret JWT d’exemple. 8 constats sont retenus : 3 sécurité, 3 accessibilité et 2 écoconception. Aucun finding critique.

## Actions prioritaires

1. Mettre `compression` à jour vers 1.8.2 ou ultérieur et figer les dépendances dans un lockfile.
2. Refuser le placeholder `JWT_SECRET` et retirer le compte démo fixe du démarrage standard.
3. Corriger l’annonce des confirmations et le maintien du focus après réservation.
4. Ajouter la pagination côté client et empêcher le cache de servir des places disponibles périmées après réservation.

## Limites et observations hors des trois axes

- Analyse statique uniquement; aucun serveur, test ou code de la cible n’a été exécuté.
- Le README recommande `npm ci`, mais aucun `package-lock.json` n’est présent : cette commande ne peut pas satisfaire son contrat sans lockfile.
- `src/db.js` ouvre `./data/piscine.db` sans créer le dossier `data/`; le dépôt ne contient pas ce dossier. Le démarrage documenté peut donc échouer sur une copie vierge.
- Le README indique que le projet ne doit pas être déployé. Les remarques de configuration de production restent donc conditionnelles.
- Le plan d’accès est accompagné de l’adresse et des lignes de bus en texte; son alt manquant n’est pas repris comme finding distinct.
