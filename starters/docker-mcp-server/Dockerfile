FROM node:20-slim

WORKDIR /app
RUN npm install -g suprsonic-mcp && npm cache clean --force

ENV NODE_ENV=production
EXPOSE 3100

ENTRYPOINT ["suprsonic-mcp"]
