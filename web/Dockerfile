# Imagem de desenvolvimento (docker compose); a produção do frontend roda na
# Vercel. Base fixada por versão e digest, atualizada pelo Dependabot.
FROM node:24.23.0-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "-H", "0.0.0.0"]
