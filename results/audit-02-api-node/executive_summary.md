**Risque global critique** : 34 points retenus, dont 5 critiques, 24 majeurs (11 high, 13 medium) et 5 mineurs (5 low).

**Trois actions prioritaires :**
1. Supprimer immédiatement `node-serialize` et l'exécution de commandes OS dans l'export, puis remplacer `jwt.decode()` par `jwt.verify()` pour restaurer le contrôle d'accès (SEC-001, SEC-002, SEC-003).
2. Corriger les injections SQL par concaténation et mettre à jour ou remplacer les dépendances critiques/majeures (`nodemailer`, `jsonwebtoken`, `lodash`, `moment`, `body-parser`) (SEC-004, SEC-005, SEC-010).
3. Éliminer les requêtes SQL en boucle (N+1) et réduire la fréquence du job de rappels de 10 s (GREEN-001, GREEN-002), tout en ajoutant `alt` et `lang` au gabarit d'e-mail (A11Y-001).

- **Sécurité** : 15 points (5 critical, 8 high, 2 medium), exposant l'API à l'exécution de code à distance, au contournement complet de l'authentification, aux injections SQL, à la fuite de secrets commités dans `.env` et à de nombreuses dépendances obsolètes.
- **Accessibilité** : 8 points (1 high, 5 medium, 2 low), limités au seul gabarit HTML d'e-mail de confirmation (`alt` manquant, absence de `lang`, tableau de mise en page, contrastes et titres).
- **Green IT** : 11 points (2 high, 6 medium, 3 low), pénalisés par des requêtes N+1, un polling toutes les 10 s, des `SELECT *` sans pagination, l'absence de compression/cache et des dépendances lourdes (`moment`, `lodash`, `nodemon` en prod).
- **Limites** : analyse statique sans exécuter le serveur Node.js ni mesurer la charge réelle. Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste (pas de lockfile npm non plus) et ont été compensés par l'API OSV et une revue complète du code ; les dépendances secondaires ont été regroupées (SEC-015) pour respecter le plafond de 15 points. Aucun point n'a été rejeté à la validation.
