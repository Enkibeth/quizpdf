# QuizPDF

**Local PDF-to-JSON converter for text-based multiple-choice quizzes.** Extracts answer keys from the exact text color of each option. No account, AI or upload. See [the sample PDF](examples/demo.pdf) and [the expected JSON](examples/demo.json).

Transforme un PDF textuel de QCM corrigés dans un format simple en JSON réutilisable. Les bonnes réponses sont repérées grâce à la couleur exacte du texte. Le fichier est lu localement : aucun compte, appel à une IA, accès réseau ou téléversement.

## Essayer

Prérequis : Python 3.10+ et Poppler avec l’exécutable `pdftohtml` (par exemple le paquet `poppler-utils` sur Debian/Ubuntu). ReportLab n’est nécessaire que pour régénérer le PDF de démonstration ; le PDF fictif est déjà inclus.

```bash
python quizpdf.py examples/demo.pdf
python -m unittest discover -s tests -v
```

Le PDF doit avoir une seule colonne, un énoncé par ligne (`Q1 : …`), puis un choix par ligne (`A. …`, `B. …`). Par défaut, les bonnes réponses sont écrites en vert `#008000`; si le fichier utilise une autre couleur, passez `--correct-color '#RRGGBB'`. Le vert ne doit pas servir à un autre usage dans les choix. Le JSON de démonstration montre les champs `id`, `stem` et `options` (chaque option porte un booléen `correct`).

Cette version ne prend pas en charge les PDF scannés, le surlignage, les colonnes multiples, les choix sur plusieurs lignes, les images ou les QROC. Elle refuse notamment un quiz sans choix correct détecté et ne produit pas de résultat partiel sur une erreur. Relisez le JSON si vous l’utilisez pour une évaluation. N’utilisez que des documents et des contenus que vous avez le droit de traiter et, le cas échéant, de redistribuer.

## Licence

[MIT](LICENSE) pour le code et les exemples fictifs de ce dépôt. Elle ne s’étend pas aux PDF que vous importez.

## Contribuer

Un exemple fictif qui reproduit un problème vaut mieux qu’un document réel. Ne joignez ni sujet d’examen non redistribuable, ni donnée sensible.
