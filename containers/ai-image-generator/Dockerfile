FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/ai-image-generator
RUN chmod 755 /usr/local/bin/ai-image-generator

USER user
WORKDIR /work
ENTRYPOINT ["ai-image-generator"]
CMD ["--help"]
