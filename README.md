# Jadon — intégration Home Assistant

Intégration personnalisée pour afficher dans Home Assistant les statistiques publiques de https://jadon.fr.

Elle lit uniquement les pages HTML publiques du site. **Aucune connexion à MariaDB, aucun mot de passe et aucune API PHP ne sont nécessaires.**

## Statistiques

| Entité Home Assistant | Source publique |
|---|---|
| sensor.jadon_joueurs_inscrits | Compteur Joueurs de la page d'accueil |
| sensor.jadon_jeux_disponibles | Compteur Jeux de la page d'accueil |
| sensor.jadon_scores_aujourd_hui | Compteur Scores aujourd'hui de la page d'accueil |
| sensor.jadon_joueurs_en_ligne | Compteur Joueurs actifs de /games.php |
| sensor.jadon_parties_aujourd_hui | Compteur Parties aujourd'hui de /games.php |
| sensor.jadon_parties_jouees | Somme des compteurs de parties par jeu affichés dans /highscores.php |

Les pages sont relues toutes les **30 secondes**. Si un compteur n'est pas publié sur le site, son entité reste indisponible (unknown) plutôt que d'afficher une valeur inventée.

## Installation avec HACS

1. Ouvre **HACS → Intégrations**.
2. Ouvre le menu ⋮ puis **Dépôts personnalisés**.
3. Ajoute l'adresse https://github.com/CaptainJad33/home-assistant-jadon avec la catégorie **Intégration**.
4. Recherche **Jadon**, installe l'intégration, puis redémarre Home Assistant.
5. Va dans **Paramètres → Appareils et services → Ajouter une intégration**, recherche **Jadon** et saisis https://jadon.fr.

## Installation manuelle

1. Télécharge l'archive ZIP de ce dépôt et décompresse-la.
2. Copie le dossier custom_components/jadon dans /config/custom_components/ sur Home Assistant.
3. Vérifie que le fichier manifest.json est présent dans ce dossier.
4. Redémarre Home Assistant.
5. Ajoute l'intégration **Jadon** depuis **Paramètres → Appareils et services** et saisis https://jadon.fr.

## Fonctionnement et limites

- Pages lues : /, /games.php et /highscores.php.
- Actualisation : 30 secondes.
- Aucune dépendance Python externe : le parseur HTML utilise la bibliothèque standard de Python et le client HTTP de Home Assistant.
- Le total des parties est calculé en additionnant les compteurs par jeu affichés sur la page publique des scores.
- Si Jadon change les noms ou la structure HTML de ses compteurs, le parseur pourra nécessiter une mise à jour.
- Les compteurs publics peuvent avoir un léger retard par rapport à la base de données.

Cette intégration ne contient aucun fichier du site Jadon, export SQL, mot de passe ni donnée privée de joueur.
