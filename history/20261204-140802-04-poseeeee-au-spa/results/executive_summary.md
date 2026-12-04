**Risque global critique** : 40 points retenus, dont 3 critiques, 28 majeurs (12 high, 16 medium) et 9 mineurs (9 low).

**Trois actions prioritaires :**
1. Corriger la faille critique CI/CD (`pull_request_target` exécutant le code de la PR avec les secrets) et révoquer immédiatement le jeton JWT administrateur codé en dur côté client (SEC-001, SEC-002).
2. Remplacer la navigation et les contrôles en `<div>` cliquables par de vrais `<button>` ou `<nav>`/`<a>`, et ajouter l'attribut `lang` ainsi que des `<label>` sur les formulaires (A11Y-001, A11Y-002, A11Y-003).
3. Supprimer la boucle infinie de requêtes sur `/evenements` et compresser/convertir les bandeaux PNG de plus de 3 Mo chargés sur toutes les vues (GREEN-001, GREEN-002).

- **Sécurité** : 14 points (2 critical, 4 high, 4 medium, 4 low), dominés par une compromission possible du workflow GitHub Actions, un jeton admin exposé dans `src/config.js`, des secrets FTP affichés en clair dans les logs, une faille XSS et 3 dépendances npm vulnérables (`axios`, `lodash`, `moment`).
- **Accessibilité** : 13 points (1 critical, 5 high, 5 medium, 2 low), rendant la navigation principale, les filtres et le formulaire de connexion inutilisables au clavier ou au lecteur d'écran.
- **Green IT** : 13 points (3 high, 7 medium, 3 low), marqués par des bandeaux PNG très lourds, une boucle infinie d'appels API, un polling de 5 s et l'accumulation de bibliothèques lourdes (`@fortawesome/fontawesome-free`, `bootstrap`, `moment`, `lodash`, `jquery`, `chart.js`).
- **Limites** : analyse statique sans lancer l'application React/Vite (contrastes sur images de fond et accessibilité réelle du `<canvas>` non mesurables). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur ce poste et ont été compensés par l'API OSV (`package.json` sans lockfile) et une revue manuelle complète. Aucun point n'a été rejeté à la validation.
