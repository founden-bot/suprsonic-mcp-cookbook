FROM python:3.12-slim

ARG MCP_URL=https://suprsonic.ai/v1/mcp
ARG MCP_SLUG=mcp
ENV SUPRSONIC_MCP_URL=${MCP_URL}
ENV SUPRSONIC_MCP_SLUG=${MCP_SLUG}
ENV PYTHONUNBUFFERED=1

RUN useradd --create-home --uid 1000 user
COPY bridge.py /usr/local/bin/suprsonic-mcp-bridge
RUN chmod 755 /usr/local/bin/suprsonic-mcp-bridge

USER user
WORKDIR /home/user
EXPOSE 3100
ENTRYPOINT ["suprsonic-mcp-bridge"]
