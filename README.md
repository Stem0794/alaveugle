# À l’aveugle — Présidentielle 2027

Jeu de cartes pour évaluer des propositions politiques sans voir leur auteur avant les résultats. Site actuel : https://mesures-2027-a-l-aveugle.matteseal6.chatgpt.site

## Développement

Projet statique, sans installation de dépendances. Ouvrir `dist/index.html` avec un serveur local (le chargement de `corpus.json` utilise `fetch`). Pour reconstruire les données :

```bash
python build_corpus.py
```

`build_corpus.py` lit `ratio2027-source.json`, `presitracker-source.json` et `swipe2027-source.csv`, puis écrit `dist/corpus.json`. `card_copy.py` ajoute `cardTitle` pour l’affichage en jeu et `cardReview` pour le suivi éditorial. Le `title` original, le détail et le lien source restent conservés. `dist/app.js` gère le tirage équilibré, les swipes et le score regroupé par parti.

## État éditorial (29 novembre 2026)

4 783 lignes actuelles et 1 580 archives sont conservées. Parmi les lignes actuelles : 747 ont une normalisation, 8 une reformulation éditoriale, 4 020 reprennent encore le libellé de la source (`source-unreviewed`), et 8 sont signalées ambiguës et exclues du tirage. Les normalisations ne valent pas validation individuelle du sens. Les 17 doublons stricts restent dans le catalogue ; le mode intégral compte 4 758 cartes jouables.

Les programmes et positions peuvent évoluer. Le corpus et les paraphrases ne garantissent ni l’exhaustivité ni la neutralité complète. Voir `AUDIT_CORPUS.md` pour les contrôles de provenance ; son chiffre historique de cartes jouables précède l’exclusion des huit lignes ambiguës.

## Publication

`.openai/hosting.json` indique le répertoire statique `dist` du site existant. La branche GitHub est une copie du projet ; une mise à jour sur GitHub ne déploie pas automatiquement le site.
