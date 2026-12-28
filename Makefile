UV ?= uv
PYTHON_VERSION ?= 3.14
PYTHON = $(UV) run --no-project --python $(PYTHON_VERSION) python
PORT ?= 8000
APPS ?=
IN ?=
AGAIN ?=
EVERYTHING ?=

.PHONY: help check-apps check-apps-here find-apps readme gha-lock gha-check install assets html publish check serve test clean

help:
	@echo 'Apps'
	@echo '  make check-apps                  open every app in apps.toml, in Docker'
	@echo '  make check-apps APPS="pip_ui"    check only these apps'
	@echo '  make check-apps-here APPS="x"   open a trusted app on this computer instead'
	@echo '  make find-apps                   look for other apps on GitHub and elsewhere, for review'
	@echo 'Site'
	@echo '  make readme                      write README.md from content/apps'
	@echo '  make install                     install the site tools'
	@echo '  make html                        build the site into output/'
	@echo '  make publish                     build it with the public address'
	@echo '  make check                       run the tests, build, and check the pages'
	@echo '  make serve PORT=8000             build and preview at http://127.0.0.1:8000'
	@echo '  make clean                       remove built files'
	@echo 'GitHub Actions'
	@echo '  make gha-lock                    record the commit of every action in actions.lock'
	@echo '  make gha-check                   check the lock and audit the workflows'

check-apps:
	$(PYTHON) tools/check_apps.py $(APPS)

check-apps-here:
	$(PYTHON) tools/check_apps.py --local $(APPS)

find-apps:
	$(PYTHON) tools/find_candidates.py $(if $(IN),--in $(IN)) $(if $(AGAIN),--again) $(if $(EVERYTHING),--everything)

test:
	$(PYTHON) -m unittest discover -s tests

install:
	$(UV) sync --locked
	npm ci

assets:
	$(PYTHON) scripts/copy_assets.py
	$(PYTHON) scripts/write_pages.py
	npm run --silent css

html: assets
	$(UV) run pelican content -s pelicanconf.py

publish: assets
	$(UV) run pelican content -s publishconf.py

readme:
	$(PYTHON) scripts/write_pages.py
	$(PYTHON) scripts/write_readme.py

check: test html
	$(PYTHON) scripts/write_readme.py --check
	$(PYTHON) scripts/check_site.py

serve: html
	$(UV) run python -m http.server $(PORT) --bind 127.0.0.1 --directory output

clean:
	rm -rf output theme/static/css theme/static/uswds theme/static/screenshots content/community

gha-lock:
	gh actions-lock --no-interactive

gha-check:
	gh actions-lock --verify
	uvx zizmor==1.33.1 --offline --min-confidence medium .github/workflows
