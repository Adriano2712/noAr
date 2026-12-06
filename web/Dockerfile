# Imagem de desenvolvimento (docker compose); a produção do frontend roda na
# Vercel. Base fixada por versão e digest, atualizada pelo Dependabot.
FROM node:24.23.0-alpine@sha256:c20202e30389495313c0525dea9595a486ff2b09dda6bdf40bf95706e2498a54

WORKDIR /app

# Roda como o usuário `node` (uid 1000) que a imagem oficial já traz. O
# `next dev` escreve em .next, que no compose é um volume anônimo: ele herda o
# dono do diretório da imagem, por isso o .next é criado aqui já com esse dono.
RUN chown node:node /app
USER node

COPY --chown=node:node package.json package-lock.json ./
RUN npm ci

COPY --chown=node:node . .
RUN mkdir -p .next

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "-H", "0.0.0.0"]
