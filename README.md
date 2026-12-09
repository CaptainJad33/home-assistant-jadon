<p align="center">
  <img src="logo.svg" alt="Logo Jadon" width="440">
</p>

# Jadon Pulse — intégration Home Assistant

![Version 1.3.0](https://img.shields.io/badge/version-1.3.0-167d8d)

Intégration Home Assistant pour afficher les statistiques publiques de [jadon.fr](https://jadon.fr). Elle ne demande **aucun identifiant, aucun mot de passe et aucun accès MySQL** : elle lit uniquement les pages publiques du site.

## Capteurs

| Capteur | Source |
|---|---|
| Jeux disponibles | Compteur de la page d'accueil |
| Joueurs inscrits | Compteur de la page d'accueil |
| Scores aujourd'hui | Compteur de la page d'accueil |
| Joueurs en ligne | Compteur public de /games.php |
| Parties aujourd'hui | Compteur « Aujourd'hui » de /games.php |
| Parties jouées | Total « Parties jouées » de /games.php |

Les données sont actualisées toutes les **30 secondes**. Les identifiants internes des capteurs existants sont conservés pour limiter les doublons lors de la mise à jour. Si Jadon ne publie pas un compteur sur ses pages publiques, le capteur reste « Indisponible » plutôt que d'inventer une valeur.

## Installation avec HACS

1. Ouvre **HACS → Intégrations**.
2. Ouvre le menu **⋮ → Dépôts personnalisés**.
3. Ajoute l'adresse du dépôt GitHub avec la catégorie **Intégration** :
   https://github.com/CaptainJad33/home-assistant-jadon
4. Recherche **Jadon**, installe l'intégration, puis redémarre Home Assistant.
5. Va dans **Paramètres → Appareils et services → Ajouter une intégration → Jadon**.
6. Saisis https://jadon.fr.

## Mise à jour depuis une ancienne version

Après l'installation de cette version, vérifie dans **Paramètres → Appareils et services → Jadon** que l'intégration est bien chargée. Les identifiants internes des six capteurs sont préservés pour éviter de recréer inutilement les entités.

## Dépannage

- **Un capteur indique Indisponible** : vérifie que les pages publiques sont accessibles depuis Home Assistant. Les attributs des capteurs indiquent les pages consultées et la fréquence de mise à jour.
- **La page ne répond pas** : vérifie que Home Assistant peut accéder à https://jadon.fr.
- **Les valeurs semblent anciennes** : le site peut mettre ses propres pages en cache ; l'intégration réessaie toutes les 30 secondes.

## Confidentialité

Aucun accès à phpMyAdmin ou à la base de données n'est utilisé. Aucun mot de passe n'est demandé ou enregistré. Les seules requêtes sont des lectures HTTP des pages publiques / et /games.php.

## Version

**Jadon Pulse 1.3.0** — correction des compteurs de parties, parsing des compteurs français avec espaces, et logo JadonX dans le dépôt.
