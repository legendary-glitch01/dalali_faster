# Dalali Faster

The digital dalali for Tanzania and East Africa. Plots, stays and cars at the price people can afford, from dalalis, hotels and sellers they can trust.

## Run it locally

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo      # adds 14 sample plots, stays and cars (only if there are no listings)
python manage.py runserver
```

Then open `http://127.0.0.1:8000/`.

## Tests

```bash
python manage.py test apps.listings.tests main_app.tests
```

## Design

- Styles: `main_app/static/css/df.css` (colors and fonts are set at the top)
- Logo: `main_app/templates/main_app/partials/gem.html`
- Scripts: `main_app/static/js/df.js`

## Old version

The previous version of the app is kept on the `trash/old-version` branch.
