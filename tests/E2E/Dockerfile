FROM python:3.12-bookworm@sha256:d1f53c761efb83cc3c238a8ee02e85384c7482f2b282fcbc817e5a38e3d55cd7
ARG SOURCE_REVISION
LABEL org.opencontainers.image.source="https://github.com/odoo/odoo" \
      org.opencontainers.image.revision="${SOURCE_REVISION}"
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    libldap2-dev libsasl2-dev libpq-dev libxml2-dev libxslt1-dev \
    libjpeg62-turbo-dev zlib1g-dev libffi-dev libssl-dev libmagic1 \
    liblcms2-dev libopenjp2-7-dev fonts-dejavu-core postgresql-client \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /opt/odoo
COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
COPY . /opt/odoo
RUN useradd --uid 1000 --create-home odoo \
    && mkdir -p /var/lib/odoo && chown odoo:odoo /var/lib/odoo
USER odoo
EXPOSE 8069
CMD ["python", "odoo-bin", "-c", "/run/odoo/odoo.conf"]
