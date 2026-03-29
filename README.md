# Export transcript YouTube (avec timecode)

Petit script Python qui :
- demande un **ID de vidéo YouTube** ;
- récupère le transcript ;
- ajoute un **timecode** à chaque ligne ;
- enregistre le résultat dans un fichier `.txt`.

Le fichier est nommé par défaut `<video_id>.txt`, avec la possibilité d'ajouter un suffixe personnalisé (`<video_id>_<suffixe>.txt`).

## Gestion des langues

Le script tente d'abord ces langues : `fr`, `fr-FR`, `en`, `en-US`.
Si aucune n'est disponible, il prend automatiquement **la première piste de transcript disponible**.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

```bash
python youtube_transcript_exporter.py
```

Puis renseignez :
1. l'ID de la vidéo YouTube ;
2. un suffixe optionnel pour compléter le nom du fichier.

## Exemple de sortie

```txt
Transcript de la vidéo: dQw4w9WgXcQ

[00:00:00.000] Never gonna give you up
[00:00:03.500] Never gonna let you down
```
