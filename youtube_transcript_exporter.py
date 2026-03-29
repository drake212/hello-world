#!/usr/bin/env python3
"""Récupère le transcript d'une vidéo YouTube et l'enregistre dans un fichier texte."""

from __future__ import annotations

import re
from pathlib import Path

from youtube_transcript_api import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    YouTubeTranscriptApi,
)


def format_timestamp(seconds: float) -> str:
    """Convertit des secondes en HH:MM:SS.mmm."""
    millis = int(round(seconds * 1000))
    hours, remainder = divmod(millis, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    secs, ms = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02}.{ms:03}"


def sanitize_fragment(fragment: str) -> str:
    """Nettoie un suffixe pour le rendre compatible avec un nom de fichier."""
    cleaned = re.sub(r"[^\w\- ]+", "", fragment.strip(), flags=re.UNICODE)
    cleaned = re.sub(r"\s+", "_", cleaned)
    return cleaned


def build_filename(video_id: str, suffix: str) -> Path:
    """Construit le nom de fichier final en gardant l'ID comme base par défaut."""
    if not suffix:
        return Path(f"{video_id}.txt")

    safe_suffix = sanitize_fragment(suffix)
    if not safe_suffix:
        return Path(f"{video_id}.txt")

    return Path(f"{video_id}_{safe_suffix}.txt")


def fetch_transcript(video_id: str) -> tuple[list, list[str]]:
    """Récupère un transcript, avec fallback de langues puis premier transcript disponible."""
    transcript_list = YouTubeTranscriptApi().list(video_id)

    available_languages = [transcript.language_code for transcript in transcript_list]

    preferred_languages = ["fr", "fr-FR", "en", "en-US"]

    try:
        transcript = transcript_list.find_transcript(preferred_languages)
    except NoTranscriptFound:
        transcript = next(iter(transcript_list), None)

    if transcript is None:
        raise NoTranscriptFound(video_id, preferred_languages, transcript_list)

    return transcript.fetch(), available_languages


def write_transcript(video_id: str, filename: Path, transcript: list) -> None:
    """Écrit le transcript avec timecode dans un fichier .txt."""
    lines = [f"Transcript de la vidéo: {video_id}", ""]

    for entry in transcript:
        timestamp = format_timestamp(entry.start)
        text = entry.text.replace("\n", " ").strip()
        lines.append(f"[{timestamp}] {text}")

    filename.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    print("=== Export transcript YouTube ===")
    video_id = input("Entrez l'ID de la vidéo YouTube : ").strip()

    if not video_id:
        print("Erreur : l'ID de la vidéo est obligatoire.")
        return

    suffix = input(
        "Ajoutez un suffixe au nom de fichier (optionnel). "
        "Nom par défaut = <ID>.txt : "
    ).strip()

    output_file = build_filename(video_id, suffix)

    try:
        transcript, available_languages = fetch_transcript(video_id)
    except VideoUnavailable:
        print("Erreur : vidéo indisponible.")
        return
    except TranscriptsDisabled:
        print("Erreur : les transcripts sont désactivés pour cette vidéo.")
        return
    except NoTranscriptFound:
        print(
            "Erreur : aucun transcript trouvé pour cette vidéo "
            "(aucune piste de sous-titres accessible)."
        )
        return
    except Exception as error:  # pragma: no cover
        print(f"Erreur inattendue : {error}")
        return

    write_transcript(video_id, output_file, transcript)

    print(f"Transcript enregistré dans : {output_file.resolve()}")
    if available_languages:
        print("Langues détectées : " + ", ".join(available_languages))


if __name__ == "__main__":
    main()
