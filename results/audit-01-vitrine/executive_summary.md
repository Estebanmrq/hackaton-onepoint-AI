**Risque global critique** : 42 points retenus, dont 3 critiques, 33 majeurs (14 high, 19 medium) et 6 mineurs (6 low).

**Trois actions prioritaires :**
1. Sécuriser l'espace bénévoles et les données médicales : déplacer l'authentification côté serveur, révoquer la clé Brevo et le mot de passe exposés dans `js/config.js`, et imposer HTTPS (SEC-001, SEC-002, SEC-005).
2. Rendre les parcours utilisables au clavier et au lecteur d'écran : remplacer les contrôles en `<div>` (`onclick`) par des `<button>` natifs et associer des `<label>` aux champs du formulaire d'inscription (A11Y-001, A11Y-002).
3. Réduire la charge réseau et le poids des pages : convertir et redimensionner les images PNG (plus de 11 Mo cumulés), supprimer la vidéo 4K en boucle et le polling à 2 s, et activer le cache/la compression Nginx (GREEN-001, GREEN-002, GREEN-006).

- **Sécurité** : 15 points (2 critical, 4 high, 6 medium, 3 low), marqués par une authentification côté client contournable, des secrets et clés API en clair, deux failles XSS DOM, des échanges HTTP non chiffrés et 4 dépendances npm vulnérables (`jquery`, `lodash`, `moment`, `bootstrap`).
- **Accessibilité** : 15 points (1 critical, 4 high, 9 medium, 1 low), pénalisés par des boutons en `<div>`, des champs de formulaire sans étiquette, de multiples contrastes insuffisants vérifiés par calcul et un focus masqué.
- **Green IT** : 12 points (6 high, 4 medium, 2 low), dus aux photographies PNG très lourdes, à la vidéo 4K en lecture automatique, à 5 requêtes `/actualites` redondantes, au polling permanent et à `Cache-Control: no-store` / `gzip off`.
- **Limites** : analyse statique sans lancer le site ni accéder au code du backend externe (`api.club-tilleuls.example`). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste et ont été compensés par l'API OSV (`package.json` sans lockfile) et une revue manuelle complète. Aucun point n'a été rejeté à la validation.
