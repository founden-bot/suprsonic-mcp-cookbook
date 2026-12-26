FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/sound-effects-generator
RUN chmod 755 /usr/local/bin/sound-effects-generator

USER user
WORKDIR /work
ENTRYPOINT ["sound-effects-generator"]
CMD ["--help"]
