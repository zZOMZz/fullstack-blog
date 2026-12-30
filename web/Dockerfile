FROM node:26-slim AS builder

WORKDIR /app

RUN npm install -g --allow-scripts=pnpm pnpm@12.31.0

COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./

RUN pnpm install --frozen-lockfile

COPY . .

RUN pnpm build

FROM node:26-slim AS runtime

WORKDIR /app

COPY --from=builder --chown=node:node /app/.next/standalone ./
COPY --from=builder --chown=node:node /app/.next/static  ./.next/static
COPY --from=builder --chown=node:node /app/public ./public

ENV NODE_ENV=production
ENV HOSTNAME=0.0.0.0
ENV PORT=3000

EXPOSE 3000

USER node

CMD ["node", "server.js"]