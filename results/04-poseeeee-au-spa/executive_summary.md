**Risque global : critique.** Le site ne devrait pas être mis en ligne en l'état (41 findings : 3 critical, 12 high, 19 medium, 7 low).

1. **Fermer l'accès administrateur exposé** : un jeton d'administration est lisible par tout visiteur ; le révoquer et le retirer du site (SEC-001).
2. **Sécuriser la publication** : une contribution externe pourrait exécuter du code avec les identifiants d'hébergement ; corriger la chaîne de déploiement et changer ces identifiants (SEC-002, SEC-004).
3. **Rendre la navigation utilisable au clavier** : les onglets principaux ne le sont pas (A11Y-001).

- **Sécurité** : 15 findings (2 critical, 3 high, 6 medium, 4 low), dont une injection de code possible et des échanges non chiffrés (SEC-003, SEC-005).
- **Accessibilité** : 14 findings (1 critical, 6 high, 6 medium, 1 low) : clavier, formulaire de connexion, images et contrastes à corriger.
- **Green IT** : 12 findings (3 high, 7 medium, 2 low) : environ 11 Mo d'images de bandeau et des requêtes répétées sans nécessité (GREEN-001, GREEN-002, GREEN-003).

**Limites** : analyse statique, site non lancé, API serveur absente du dépôt ; sans fichier de verrouillage des dépendances, OSV-Scanner n'a pas tourné et les dépendances indirectes ne sont pas auditées. Aucun finding rejeté.
