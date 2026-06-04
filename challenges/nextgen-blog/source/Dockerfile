FROM oven/bun:alpine AS base

FROM base AS deps
WORKDIR /app

COPY src/package.json ./
COPY src/bun.lock ./
RUN bun install

FROM base AS builder
WORKDIR /app

COPY --from=deps /app/node_modules ./node_modules
COPY src/ ./

RUN bun run build

FROM base AS runner
WORKDIR /app

ENV NEXT_TELEMETRY_DISABLED=1

COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

ARG ATTACKR_FLAG
RUN echo $ATTACKR_FLAG > /flag

EXPOSE 3000

ENTRYPOINT [ "bun", "server.js" ]
