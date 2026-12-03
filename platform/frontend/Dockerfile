FROM node:22-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
ENV API_ORIGIN=http://backend:8000
RUN npm run build
CMD ["npm","start"]

