FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/google-maps-scraper
RUN chmod 755 /usr/local/bin/google-maps-scraper

USER user
WORKDIR /work
ENTRYPOINT ["google-maps-scraper"]
CMD ["--help"]
