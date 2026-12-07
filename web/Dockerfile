# Imagem de desenvolvimento (docker compose); a produção do frontend roda na
# Vercel. Base fixada por versão e digest, atualizada pelo Dependabot.

# Estágio 1: instala as dependências. É o único lugar onde o npm é usado.
FROM node:24.23.0-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54 AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# Estágio 2: o que roda. Sem npm, npx e corepack: o `next dev` não precisa
# deles, e o npm embutido na imagem oficial traz um `tar` com CVEs HIGH cuja
# correção só existe numa major que o npm ainda não adotou (ADR 0012).
# Dependência nova = rebuild: `docker compose up -d --build web`.
FROM node:24.23.0-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54
RUN rm -rf /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/corepack \
    /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack

WORKDIR /app

# Roda como o usuário `node` (uid 1000) que a imagem oficial já traz. O
# `next dev` escreve em .next, que no compose é um volume anônimo: ele herda o
# dono do diretório da imagem, por isso o .next é criado aqui já com esse dono.
RUN chown node:node /app
USER node

COPY --chown=node:node --from=deps /app/node_modules ./node_modules
COPY --chown=node:node . .
RUN mkdir -p .next

EXPOSE 3000

CMD ["node_modules/.bin/next", "dev", "-H", "0.0.0.0"]
