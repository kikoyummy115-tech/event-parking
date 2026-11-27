run:
	python run.py





train:
	python -m app.services.ingest knowledge/cambodia.txt




lan-ext:
	pybabel extract -F babel.cfg -o messages.pot .


lan-update:
	pybabel update -i messages.pot -d app/translations

lan-compile:
	pybabel compile -d app/translations