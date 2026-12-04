**Risque global élevé sur un site vitrine statique** : 17 points retenus, aucun critique, 16 majeurs (7 high, 9 medium) et 1 mineur (1 low).

**Trois actions prioritaires :**
1. Corriger la faille d'injection de script côté navigateur sur le message d'accueil et révoquer ou sécuriser la clé Google Maps exposée dans le code public (SEC-001, SEC-002).
2. Réduire drastiquement le poids de la page et la consommation réseau en compressant et redimensionnant les images (4,7 Mo au total) et en supprimant le rechargement automatique des horaires chaque seconde (GREEN-001, GREEN-002, GREEN-003).
3. Rendre utilisables au clavier et au lecteur d'écran le bouton « Commander » et le formulaire d'inscription à la gazette (A11Y-001, A11Y-002).

- **Sécurité** : 4 points (2 high, 1 medium, 1 low), dominés par une faille XSS DOM via l'URL et une clé Google Maps en dur, complétés par l'absence d'intégrité SRI sur jQuery et de politique CSP.
- **Accessibilité** : 7 points (2 high, 5 medium), bloquant des actions clés au clavier et au lecteur d'écran (bouton en `<div>`, champ sans étiquette, contrastes très insuffisants, focus masqué, langue et `alt` manquants).
- **Green IT** : 6 points (3 high, 3 medium), marqués par deux images PNG très lourdes, un polling HTTP continu toutes les secondes, et des ressources externes (jQuery non minifié, 3 polices Google Fonts, carte Google Maps) chargées inutilement.
- **Limites** : analyse statique uniquement (site non lancé, pas de mesure réseau réelle ni de test au lecteur d'écran). Les scanners Trivy, Semgrep et OSV-Scanner étaient absents sur le poste d'exécution et ont été compensés par une revue de code complète (`osv-api` non requis faute de `package.json`). Aucun point n'a été rejeté à la validation.
