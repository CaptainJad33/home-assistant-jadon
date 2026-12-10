<p align="center">
  <img src="brand/icon.png" alt="Icône officielle Jadon" width="160">
</p>

# Jadon Pulse — intégration Home Assistant

![Version 1.3.4](https://img.shields.io/badge/version-1.3.4-167d8d)

Une intégration Home Assistant pour suivre l'activité publique de [jadon.fr](https://jadon.fr), directement depuis un appareil Jadon dans Home Assistant.

**Aucun compte, mot de passe, accès phpMyAdmin ou identifiant MySQL n'est nécessaire.** L'intégration lit seulement les pages accessibles publiquement sur le site.

## Ce qui est inclus

### Statistiques du site

| Entité | Description |
|---|---|
| sensor.jadon_joueurs_en_ligne | Nombre de joueurs actuellement connectés |
| sensor.jadon_joueurs_inscrits | Nombre de joueurs inscrits |
| sensor.jadon_jeux_disponibles | Nombre de jeux publiés |
| sensor.jadon_parties_jouees | Nombre total de parties jouées |
| sensor.jadon_scores_aujourd_hui | Scores publiés aujourd'hui |
| sensor.jadon_parties_aujourd_hui | Parties jouées aujourd'hui |

Les identifiants des six capteurs historiques sont conservés.

### Nouveaux capteurs calculés et techniques

| Entité | Description |
|---|---|
| sensor.jadon_pseudos_visibles_en_ligne | Nombre de pseudos présents dans la liste publique |
| sensor.jadon_part_des_inscrits_connectes | Pourcentage des inscrits actuellement en ligne |
| sensor.jadon_parties_par_joueur_inscrit | Total des parties divisé par les joueurs inscrits |
| sensor.jadon_statistiques_disponibles | Nombre de compteurs récupérés, sur 6 |
| sensor.jadon_temps_de_reponse_jadon | Durée de récupération des deux pages, en millisecondes |
| sensor.jadon_derniere_actualisation | Date et heure de la dernière récupération réussie |

Les valeurs calculées restent indisponibles lorsque les données nécessaires ne sont pas publiées, au lieu d'afficher un résultat trompeur.

### Disponibilité et actualisation

- binary_sensor.jadon_site_accessible indique si la dernière récupération a réussi.
- button.jadon_actualiser_maintenant lance une actualisation immédiate.
- Les données sont actualisées toutes les 30 secondes.
- Si une page est temporairement inaccessible, les données de l'autre page continuent d'être utilisées.

Le capteur sensor.jadon_joueurs_en_ligne possède aussi les attributs :
- joueurs_connectes : liste des pseudos publiés dans le pied de page ;
- nombre_pseudos_recuperes : nombre de pseudos extraits ;
- liste_pseudos_lue : indique si la liste publique a bien été trouvée.

Les capteurs exposent également la source, les pages lues, les erreurs de pages, la latence et l'heure de récupération.

## Exemple de carte Lovelace

Ajoute une carte **Manuelle** dans ton tableau de bord :

~~~yaml
type: markdown
title: Joueurs connectés sur Jadon
content: |
  {% set joueurs = state_attr('sensor.jadon_joueurs_en_ligne', 'joueurs_connectes') or [] %}
  {% if joueurs %}
    {% for joueur in joueurs %}
      - 🟢 **{{ joueur }}**
    {% endfor %}
  {% else %}
    Aucun joueur connecté
  {% endif %}
~~~

## Installation avec HACS

1. Ouvre **HACS → Intégrations**.
2. Ouvre le menu **⋮ → Dépôts personnalisés**.
3. Ajoute le dépôt https://github.com/CaptainJad33/home-assistant-jadon avec la catégorie **Intégration**.
4. Installe **Jadon**, puis redémarre Home Assistant.
5. Va dans **Paramètres → Appareils et services → Ajouter une intégration → Jadon**.
6. Saisis https://jadon.fr.

## Confidentialité et fonctionnement

L'intégration ne se connecte jamais à la base SQL du site et ne tente pas d'utiliser une API privée. Elle lit les pages publiques / et /games.php, analyse les compteurs visibles et extrait les pseudos uniquement depuis la liste publique du pied de page.

Les diagnostics Home Assistant n'incluent pas les pseudos. Aucun historique de joueurs n'est créé ou envoyé ailleurs.

## Développement

Les tests du parseur se lancent avec :

~~~bash
python -m unittest discover -s tests -v
~~~
