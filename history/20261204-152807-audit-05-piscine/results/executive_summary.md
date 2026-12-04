**Risque global modéré** : 23 points retenus, aucun critique, 12 majeurs (2 high, 10 medium) et 11 mineurs (7 low, 4 info).

**Trois actions prioritaires :**
1. Mettre à jour `compression` vers la version corrigée 1.8.2 (déni de service à distance) et générer un lockfile pour figer les dépendances (SEC-001).
2. Empêcher un seul compte de vider tous les créneaux : unicité et plafond de réservations par nageur, avec limitation du débit, et supprimer le compte de démonstration à mot de passe connu (SEC-002, SEC-003).
3. Rendre le site utilisable au clavier et au lecteur d'écran : focus visible sur fond blanc, texte alternatif du plan d'accès, et focus conservé après une réservation (A11Y-001, A11Y-002, A11Y-005).

- **Sécurité** : 10 points (2 high, 5 medium, 3 low). Les bases sont saines (requêtes SQL préparées, mots de passe hachés, `helmet`, JWT vérifié), mais le risque porte sur une dépendance vulnérable, les abus de réservation, l'énumération de comptes et un jeton valable 30 jours.
- **Accessibilité** : 7 points (5 medium, 2 low), concentrés sur le focus clavier, le plan d'accès (sans `alt`, largeur fixe) et les messages de statut.
- **Green IT** : 6 points (2 low, 4 info), sans point majeur : le projet est sobre (3 SVG de 1 Ko, compression, cache et pagination déjà en place), seuls des gains d'optimisation légers sont possibles.
- **Limites** : analyse statique sans lancer le site. Trivy et Semgrep ne sont pas installés sur ce poste : leurs sorties viennent d'un scan précédent du même code (inchangé), et l'API OSV a vérifié les dépendances directes. La page `connexion.html` est référencée mais absente du dépôt et n'a pas été auditée. Aucun point n'a été rejeté à la validation.
