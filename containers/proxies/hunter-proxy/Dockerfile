FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/hunter-proxy
RUN chmod 755 /usr/local/bin/hunter-proxy

USER user
WORKDIR /work
ENTRYPOINT ["hunter-proxy"]
CMD ["--help"]
