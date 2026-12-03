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

EXPOSE 3000

CMD ["npx", "next", "start", "-H", "0.0.0.0", "-p", "3000"]
