# A Python with tkinter, no packages, and a virtual screen. check_apps.py builds and runs it.
FROM python:3.14-slim-trixie@sha256:6d1ef73b35eb9aa9e2e268517bc82e2e8ec7a74dbac397b46c70b020331084d0
RUN apt-get update \
    && apt-get install -y --no-install-recommends fonts-dejavu-core fonts-noto-cjk fonts-noto-core git imagemagick libtk8.6 openbox xauth xvfb \
    && rm -rf /var/lib/apt/lists/* \
    && pip uninstall -y pip
ENV HOME=/work/home PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1
COPY drive.py open_app.sh /
USER 1000:1000
ENTRYPOINT ["sh", "/open_app.sh"]
