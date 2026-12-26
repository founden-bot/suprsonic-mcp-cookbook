FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/pdl-proxy
RUN chmod 755 /usr/local/bin/pdl-proxy

USER user
WORKDIR /work
ENTRYPOINT ["pdl-proxy"]
CMD ["--help"]
