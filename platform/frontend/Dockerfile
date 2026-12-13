FROM node:22-alpine

WORKDIR /app

ARG API_ORIGIN=http://backend:8000
ENV API_ORIGIN=${API_ORIGIN} \
    NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1

COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

RUN chown -R node:node /app

EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:3000/ || exit 1

USER node

CMD ["npx", "next", "start", "-H", "0.0.0.0", "-p", "3000"]
