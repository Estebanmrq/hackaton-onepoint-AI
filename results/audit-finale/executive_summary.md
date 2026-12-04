**Risque global : critique.** N'importe quel visiteur, sans compte, peut exécuter du code sur le serveur (SEC-001), lire la table des membres, mots de passe compris, via une injection SQL (SEC-002) et télécharger la base SQLite et le code source servis comme fichiers statiques (SEC-003). L'audit retient 42 problèmes : 3 critical, 14 high, 17 medium et 8 low.

**Les 3 actions prioritaires :**
1. Fermer les trois accès sans authentification : supprimer l'`eval()` (SEC-001), passer la recherche en requête paramétrée (SEC-002) et ne servir que `public/` (SEC-003).
2. Révoquer la clé d'API et le secret de session commités dans `.env` (SEC-005), échapper les commentaires (SEC-004, XSS stocké) et mettre à jour ejs 3.1.6 (SEC-008).
3. Alléger la page d'accueil : remplacer l'image de 3,3 Mo et les avatars de 1 Mo (GREEN-001, GREEN-002), supprimer le polling toutes les 2 s (GREEN-004) et les appels de géocodage en boucle (GREEN-003).

**État par axe :**
- **Sécurité** : 15 findings (3 critical, 5 high, 6 medium, 1 low). S'y ajoutent un IDOR sur les profils (SEC-006), des mots de passe en SHA-1 sans sel (SEC-007) et 5 dépendances vulnérables trouvées par l'API OSV.
- **Accessibilité** : 14 findings (5 high, 7 medium, 2 low). Les champs de recherche n'ont pas d'étiquette (A11Y-001), la navigation est faite d'icônes seules (A11Y-002), des informations passent uniquement par la couleur (A11Y-003, A11Y-004) et le focus clavier est supprimé (A11Y-005).
- **Green IT** : 13 findings (4 high, 4 medium, 5 low). L'essentiel du poids vient des images, du polling et de bibliothèques chargées sur toutes les pages pour un usage minime (moment, Leaflet, Font Awesome, axios).

**Limites :** il n'y a pas de lockfile, donc Trivy et OSV-Scanner ne voient pas les dépendances. Les versions du `package.json` ont été vérifiées via l'API OSV. L'analyse est statique : le site n'a pas été lancé. Aucun finding n'a été rejeté par la validation.

_Résumé rédigé à partir de ce rapport après l'interruption du run, juste avant l'étape « résumé » de `/audit`._
