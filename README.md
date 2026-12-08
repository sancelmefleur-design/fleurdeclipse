# fleurdeclipse.com

Page de Fleur Sancelme : podcasts, vidéos et livres.

* `index.html` : la page (livres et textes écrits à la main dedans).
* `build.py` : relit chaque jour les flux RSS des podcasts et de YouTube et écrit `data.json`.
* `.github/workflows/site.yml` : lance `build.py` et publie le site sur GitHub Pages, chaque jour et à chaque modification.
* Ajouter un livre : mettre la couverture dans `couv/` et ajouter une ligne dans les listes `X` et `genres` de `index.html`.
