"""Photo backgrounds: which Tanzania photos each page shows, and their credits.

The photos are freely licensed from Wikimedia Commons. Their credits live in
scene_photos.json and are listed on the /credits/ page, as the licences require.
Each photo is served from static/img/scenes/<slug>-1920.webp and -960.webp.
"""
import json
from functools import lru_cache
from pathlib import Path

# Page scene name -> photos shown in turn. Names not listed here fall back to
# the drawn SVG scenes in templates/main_app/scenes/.
PHOTO_SETS = {
    'home': ['kilimanjaro-snow', 'lion-king-serengeti', 'elephant-herd', 'dhow-zanzibar', 'acacia-sunrise-serengeti', 'kilimanjaro-plains', 'balloon-serengeti'],
    'kilimanjaro': ['kilimanjaro-plains', 'kilimanjaro-snow', 'kilimanjaro-shira'],
    'land': ['acacia-serengeti', 'lion-serengeti', 'sunset-serengeti', 'elephant-herd', 'kopje-serengeti'],
    'stay': ['changuu-island', 'stone-town', 'dhow-zanzibar', 'changuu-shore'],
    'car': ['baobab-tarangire-2', 'bodaboda-bagamoyo', 'baobab-tarangire', 'bodaboda-drivers'],
    'coast': ['fumba-boats', 'stone-town', 'seaweed-jambiani'],
    'culture': ['seaweed-jambiani', 'stone-town', 'dhow-zanzibar'],
    'parks': ['lion-king-serengeti', 'eland-ngorongoro', 'elephant-palms', 'sunset-serengeti', 'balloon-serengeti'],
}

# Older scene names used in templates, mapped to a photo set.
ALIASES = {
    'serengeti': 'land', 'zanzibar': 'stay', 'baobab': 'car',
    'beadwork': 'culture', 'crater': 'parks',
}


@lru_cache
def credits():
    data = json.loads((Path(__file__).parent / 'scene_photos.json').read_text())
    return {p['slug']: p for p in data}


def photo_set(name):
    """The photos for a scene name, or None when that scene stays a drawing."""
    slugs = PHOTO_SETS.get(ALIASES.get(name, name))
    if not slugs:
        return None
    info = credits()
    return [info[s] for s in slugs if s in info]
