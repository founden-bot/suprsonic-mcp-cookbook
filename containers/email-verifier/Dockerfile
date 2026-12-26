FROM python:3.12-slim

RUN useradd --create-home --uid 1000 user \
    && mkdir -p /work && chown user:user /work
COPY cli.py /usr/local/bin/email-verifier
RUN chmod 755 /usr/local/bin/email-verifier

USER user
WORKDIR /work
ENTRYPOINT ["email-verifier"]
CMD ["--help"]
