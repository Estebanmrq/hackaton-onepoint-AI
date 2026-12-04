Le risque global est critique : le site ne devrait pas être mis en ligne en l'état (44 findings, dont 3 critiques, 11 élevés, 21 moyens et 9 faibles).
Priorité 1 : révoquer le jeton administrateur visible par tous les visiteurs et le retirer du site (SEC-002).
Priorité 2 : empêcher qu'une contribution externe exécute du code avec les secrets de mise en ligne (SEC-001).
Priorité 3 : rendre la navigation principale utilisable au clavier (A11Y-001).
Sécurité : 15 findings (2 critiques, 3 élevés, 7 moyens, 3 faibles), avec aussi une injection de code possible dans les événements (SEC-003).
Accessibilité : 14 findings (1 critique, 5 élevés, 7 moyens, 1 faible) ; navigation, filtre et connexion sont les points les plus gênants.
Green IT : 15 findings (aucun critique, 3 élevés, 7 moyens, 5 faibles), dont environ 11 Mo d'images en tête de page (GREEN-002) et des requêtes en boucle (GREEN-001).
Limites : analyse statique (site non lancé), serveur d'API absent du dépôt, OSV-Scanner sans objet faute de lockfile (dépendances transitives non analysées).
Aucun finding rejeté ; un second audit de la même cible a tourné en même temps, les résultats peuvent mêler les deux exécutions.
