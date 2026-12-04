**Risque global modéré** : 19 points retenus, aucun critique, 6 majeurs (2 high, 4 medium) et 13 mineurs (9 low, 4 info).

**Trois actions prioritaires :**
1. Mettre à jour la bibliothèque de compression, vulnérable à une mise hors service à distance, et figer les dépendances avec un lockfile (SEC-001, SEC-005).
2. Empêcher un seul compte de réserver toutes les places, et éviter qu'un anonyme bloque la connexion de tous les nageurs (SEC-003, SEC-002).
3. Rendre le plan d'accès lisible par les lecteurs d'écran et le focus clavier visible et conservé après une réservation (A11Y-001, A11Y-002, A11Y-003).

- **Sécurité** : 10 points (1 high, 2 medium, 6 low, 1 info). Les bases sont saines (requêtes SQL préparées, mots de passe hachés), mais le risque porte sur une dépendance vulnérable et sur des abus des réservations et de la connexion.
- **Accessibilité** : 4 points (1 high, 2 medium, 1 low), concentrés sur le plan d'accès et la navigation au clavier.
- **Green IT** : 5 points mineurs seulement (2 low, 3 info) et aucun point majeur. Seuls des gains d'optimisation légers sont possibles.
- **Limites** : analyse statique, sans lancer le site. Faute de lockfile, OSV-Scanner n'a rien pu analyser : les dépendances directes ont été vérifiées par l'API OSV, mais pas les dépendances transitives. La page `connexion.html` est absente du dépôt et n'a pas été auditée. Aucun point n'a été rejeté à la validation.
