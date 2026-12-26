FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/text-to-speech
RUN chmod 755 /usr/local/bin/text-to-speech

USER user
WORKDIR /work
ENTRYPOINT ["text-to-speech"]
CMD ["--help"]
