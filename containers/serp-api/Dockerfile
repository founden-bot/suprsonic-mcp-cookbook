FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/serp-api
RUN chmod 755 /usr/local/bin/serp-api

USER user
WORKDIR /work
ENTRYPOINT ["serp-api"]
CMD ["--help"]
