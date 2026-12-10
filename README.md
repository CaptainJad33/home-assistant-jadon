<p align="center">
  <img src="brand/icon.png" alt="Icône officielle Jadon" width="160">
</p>

# Jadon Pulse — intégration Home Assistant

![Version 1.3.3](https://img.shields.io/badge/version-1.3.3-167d8d)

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

Le capteur sensor.jadon_joueurs_en_ligne expose également l'attribut **joueurs_connectes**, une liste des pseudonymes affichés dans la section publique « En ligne maintenant » du pied de page de Jadon.

Les données sont actualisées toutes les **30 secondes**. Les identifiants internes des capteurs existants sont conservés pour limiter les doublons. Si Jadon ne publie pas un compteur sur ses pages publiques, le capteur reste « Indisponible » plutôt que d'inventer une valeur.

## Installation avec HACS

1. Ouvre **HACS → Intégrations**.
2. Ouvre le menu **⋮ → Dépôts personnalisés**.
3. Ajoute l'adresse du dépôt GitHub avec la catégorie **Intégration** :
   https://github.com/CaptainJad33/home-assistant-jadon
4. Recherche **Jadon**, installe l'intégration, puis redémarre Home Assistant.
5. Va dans **Paramètres → Appareils et services → Ajouter une intégration → Jadon**.
6. Saisis https://jadon.fr.

## Mises à jour automatiques

Chaque push sur la branche principale déclenche une publication GitHub Release. Le workflow augmente automatiquement le numéro de correctif (par exemple 1.3.1 → 1.3.2) et publie les notes de version. HACS peut alors détecter une version plus récente et proposer sa mise à jour dans Home Assistant.

## Confidentialité

Aucun accès à phpMyAdmin ou à la base de données n'est utilisé. Aucun mot de passe n'est demandé ou enregistré. Les seules requêtes sont des lectures HTTP des pages publiques / et /games.php ; les pseudonymes sont extraits de la liste publique affichée dans le pied de page.

## Version

**Jadon Pulse 1.3.3** — ajout de l'icône Jadon extraite de web-app-manifest-512x512.png et publication automatique des versions GitHub pour HACS.
