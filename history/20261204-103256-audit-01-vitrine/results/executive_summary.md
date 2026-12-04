**Risque global critique** : 44 points retenus, dont 3 critiques, 37 majeurs (14 high, 23 medium) et 4 mineurs (4 low).

**Trois actions prioritaires :**
1. Sécuriser l'espace bénévoles et les données personnelles/médicales : déplacer l'authentification côté serveur, révoquer les secrets exposés dans le code client et imposer HTTPS (SEC-001, SEC-002, SEC-005).
2. Rendre les parcours essentiels utilisables au clavier et au lecteur d'écran : remplacer les boutons en `<div>` par de vrais `<button>` et associer des `<label>` aux champs du formulaire d'inscription (A11Y-001, A11Y-002).
3. Réduire massivement le poids et les requêtes réseau : compresser et convertir les images (plus de 11 Mo au total), supprimer le polling permanent et remplacer les dépendances lourdes (GREEN-001, GREEN-002, GREEN-007).

- **Sécurité** : 14 points (2 critical, 3 high, 7 medium, 2 low), marqués par une authentification contournable côté client, une clé API et un mot de passe en dur, deux failles XSS DOM, des échanges en HTTP clair, une configuration Nginx permissive et 4 dépendances npm vulnérables.
- **Accessibilité** : 15 points (1 critical, 4 high, 9 medium, 1 low), bloquant la navigation et les formulaires au clavier et au lecteur d'écran, avec de multiples échecs de contraste vérifiés.
- **Green IT** : 15 points (7 high, 7 medium, 1 low), pénalisés par des images PNG surdimensionnées, une vidéo 4K en lecture automatique, du polling continu, l'absence de cache/compression Nginx et des librairies lourdes chargées sur chaque page.
- **Limites** : analyse statique sans lancer le site ni accéder au code serveur de l'API externe (`api.club-tilleuls.example`). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste et ont été compensés par l'API OSV (`package.json` sans lockfile) et une revue manuelle exhaustive. Aucun point n'a été rejeté à la validation.
