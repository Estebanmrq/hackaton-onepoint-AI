**Risque global : critique.** Toute personne qui s'inscrit sur le site peut prendre le contrôle du serveur (SEC-001). Au total, l'audit retient 44 problèmes : 1 critical, 13 high, 20 medium et 10 low.

**Les 3 actions prioritaires :**
1. Bloquer les injections de code et de requêtes : SEC-001 (exécution de code), SEC-002 (injection NoSQL), SEC-003 (SSRF) et SEC-004 (XSS stocké).
2. Supprimer les comptes et secrets publics : comptes admin par défaut (SEC-007), clé privée TLS commitée (SEC-012), mots de passe stockés en clair (SEC-008).
3. Ajouter les contrôles d'accès manquants (SEC-005, SEC-006), puis mettre à jour les dépendances vulnérables (SEC-009, SEC-010, SEC-011).

**État par axe :**
- **Sécurité** : 15 findings (1 critical, 11 high, 3 medium). C'est l'axe le plus urgent.
- **Accessibilité** : 15 findings (2 high, 11 medium, 2 low). Avec un lecteur d'écran, les formulaires d'inscription et de cotisations n'ont pas d'étiquette (A11Y-001, A11Y-002). Les contrastes sont aussi insuffisants.
- **Green IT** : 14 findings (6 medium, 8 low), aucun high. Gains rapides : compression HTTP (GREEN-001), cache des fichiers statiques (GREEN-002) et favicon de 326 Ko (GREEN-004).

**Limites :** Trivy, Semgrep, OSV-Scanner et les deux inventaires ont tous tourné, mais Semgrep a eu 10 erreurs d'analyse. L'analyse est seulement statique : le site n'a pas été lancé. Aucun finding n'a été rejeté. La sécurité est plafonnée à 15 findings, et plusieurs problèmes medium ou low ne figurent que dans les notes de l'axe.
