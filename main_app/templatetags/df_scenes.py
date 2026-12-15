from django import template
from django.template.loader import render_to_string

from main_app.photos import photo_set

register = template.Library()

CATEGORY_SCENES = {'land': 'land', 'stay': 'stay', 'car': 'car'}


@register.simple_tag
def page_scene(scene='', cat=''):
    """Render the moving background for a page: a photo slideshow, or an SVG drawing."""
    name = CATEGORY_SCENES.get(cat) or scene or 'parks'
    photos = photo_set(name)
    if photos:
        return render_to_string('main_app/partials/scene_photos.html', {'photos': photos})
    return render_to_string('main_app/partials/scene_svg.html', {'tpl': f'main_app/scenes/{name}.html'})
