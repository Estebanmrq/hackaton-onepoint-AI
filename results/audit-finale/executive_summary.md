**Risque global critique** : en l'état, un visiteur anonyme peut exécuter du code sur le serveur et lire la base de données. L'application ne doit pas être exposée sur un réseau avant correction.

**3 actions prioritaires :**
1. Supprimer l'`eval()` sur le filtre de recherche (SEC-001) et paramétrer la requête SQL de recherche (SEC-002).
2. Ne plus servir la racine du projet comme dossier statique, car la base et le code source sont téléchargeables (SEC-003).
3. Retirer le `.env` du dépôt et changer la clé d'API et le secret de session exposés (SEC-005).

**État par axe** (38 findings : 3 critical, 14 high, 17 medium, 4 low) :
- **Sécurité** : 15 findings, dont 3 critical et 6 high (injections, XSS stocké SEC-004, IDOR SEC-006, dépendances vulnérables SEC-007 et SEC-008, mots de passe mal hachés SEC-009).
- **Accessibilité** : 11 findings, aucun critique et 4 high. La navigation n'a pas de nom accessible (A11Y-001), le focus clavier est invisible, et la disponibilité des places n'est indiquée que par la couleur.
- **Green IT** : 12 findings, aucun critique et 4 high. Images très lourdes (GREEN-001, 3,3 Mo), appels de géocodage en série inutiles, et une requête vers le serveur toutes les 2 s, même quand l'onglet est masqué.

**Limites** : l'analyse est statique, le site n'a pas été lancé. OSV-Scanner n'a pas pu tourner faute de lockfile, et c'est l'API OSV qui a analysé les dépendances de `package.json`. Trivy n'a rien remonté. Plusieurs findings graves viennent de la lecture du code (confiance `likely`). Aucun finding n'a été rejeté à la validation.
