# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Contexte

Projet fil rouge du cours Django (S5) à l'IFNTI de Sokodé : une application de suivi des stages
(entreprises → offres → candidatures → stages). Le dépôt ne contient que le code ; les énoncés
de TP sont sur Moodle. Le code, les messages, les tests et les commentaires sont en **français**.

Les étudiants repartent des tags `tpN-depart` / `tpN-corrige` : le dépôt est un support
pédagogique, donc le code reste simple (vues-fonctions, pas de CBV ni d'abstractions superflues).

## Méthode : TDD strict

Toute évolution suit le cycle, dans cet ordre, sans raccourci :

1. **Test d'abord** : on écrit le test avant tout code métier.
2. **ROUGE** : on lance le test et on le voit échouer, pour la bonne raison. C'est le « test du test » : un test qui n'a jamais été rouge ne prouve rien.
3. **VERT** : on écrit le minimum de code pour que le test passe.
4. **REFACTOR** : on nettoie le code métier, les tests restant verts.

Ne jamais écrire le code métier avant d'avoir vu le test rouge. Le but est d'éviter le code
inutile : seul ce qu'un test exige est écrit. Pas besoin de laisser de trace du cycle (pas de
commit par étape).

## Commandes

Python 3.14 et `uv` (pas de pip/virtualenv manuel) :

```bash
uv sync
uv run manage.py migrate
uv run manage.py loaddata demo        # données fictives (stages/fixtures/demo.json)
uv run manage.py runserver
uv run pytest                         # toute la suite
uv run pytest tests/test_acces.py::test_nom   # un seul test
uv run pytest --cov=stages --cov-report=term-missing
uv run ruff check . && uv run ruff format .
```

## Architecture

Une seule app Django, `stages` (projet : `suivi_stages`), URLs sous le namespace `stages:`.

- `stages/models/` : un fichier par modèle, réexportés dans `__init__.py`. `Personne` est une classe
  **abstraite** (nom, prénom, sexe, date de naissance, email unique) dont héritent `Etudiant`,
  `EnseignantReferent` et `TuteurEntreprise`. Chacun a un `OneToOneField` vers `User` : tout
  acteur du domaine a un compte.
- `stages/views/` : une vue-fonction par action, regroupées par ressource (`offre`, `entreprise`,
  `candidature`), réexportées via `views/__init__.py` pour `urls.py`.
- `stages/forms.py` : `ModelForm`s ; la vue fixe elle-même ce qui ne doit pas venir du client
  (l'étudiant et l'offre d'une candidature).
- Templates dans `stages/templates/stages/` (héritent de `base.html`).

### Autorisations

Authentification et droits sont en place pour les candidatures et la publication d'offres, via **groupes + permissions** Django :
- groupe `etudiants` → `add_candidature` ; groupe `tuteurs` → `change_candidature` et `add_offre`
  (créés par la commande `uv run manage.py creer_groupes`, idempotente, qui y range aussi les
  comptes existants ; les fixtures de test les créent de leur côté).
- `@login_required` + `@permission_required(..., raise_exception=True)` (403 sans la permission).
- `LOGIN_URL = "login"` : les vues d'authentification sont sous `/comptes/`, pas `/accounts/`.
- Le **filtrage par propriété** se fait dans la requête : `changer_statut_candidature` fait un
  `get_object_or_404(..., offre__entreprise__tuteurs__user=request.user)` — un tuteur d'une autre
  entreprise obtient un 404, pas un 403.
- `publier_offre` n'a pas d'identifiant dans l'URL : `get_object_or_404(Entreprise, tuteurs__user=request.user)`
  déduit l'entreprise du tuteur connecté, qui ne publie donc que pour la sienne (404 s'il n'est tuteur d'aucune).
- `candidater` retrouve l'étudiant par `request.user`, jamais par un champ du formulaire.

Les autres vues ne sont pas encore protégées : le README décrit
l'état voulu à chaque tag ; le mettre à jour quand une séance fait évoluer le code.

### Logique métier

`Offre.places_restantes` ne compte que les candidatures au statut `RETENUE` et plancher à 0
(une offre surbookée n'a jamais de places négatives). `Offre.clean()` refuse une offre qui finit
avant de commencer (`tests/test_piege.py`).

## Tests

`pytest-django` ; les fixtures partagées (`entreprise`, `offre`, `etudiants`, `tuteur`,
`tuteur_concurrent`, groupes) sont dans `tests/conftest.py`. Les fixtures d'utilisateurs créent
elles-mêmes les groupes et les permissions : un test d'accès doit les demander explicitement.
