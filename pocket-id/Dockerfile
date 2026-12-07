# ==============================================================================
# Multi-Architecture Alpine Dockerfile für Home Assistant App: Pocket ID (v3/next)
# Unterstützt: amd64, aarch64 sowie Legacy-Architekturen (armv7, armhf, i386)
# ==============================================================================
ARG BUILD_FROM=ghcr.io/seb5594/home-assistant-base:3.25-2026.11.1
ARG UPSTREAM_IMAGE=ghcr.io/pocket-id/pocket-id:v3
ARG UPSTREAM_REPO=https://github.com/pocket-id/pocket-id.git
ARG UPSTREAM_REF=main
ARG GO_VERSION=1.27.3
ARG NODE_VERSION=22.14.0
ARG PNPM_VERSION=10.6.5

# ------------------------------------------------------------------------------
# Stage 1: Offizielles :next Image (für schnelle x86_64/arm64 Binary-Extraktion)
# ------------------------------------------------------------------------------
FROM --platform=$TARGETPLATFORM ${UPSTREAM_IMAGE} AS upstream-next

# ------------------------------------------------------------------------------
# Stage 2: Hipster Multi-Arch Builder auf Alpine (kompiliert für ALLE 5 Archs!)
# Aktualisiert Go & Node/pnpm auf die neuesten Versionen und kompiliert
# Frontend (SvelteKit) + Backend (Go CGO-free SQLite) sauber für $TARGETARCH.
# ------------------------------------------------------------------------------
FROM --platform=$BUILDPLATFORM alpine:3.25 AS source-builder

ARG UPSTREAM_REPO
ARG UPSTREAM_REF
ARG GO_VERSION
ARG NODE_VERSION
ARG PNPM_VERSION
ARG TARGETOS=linux
ARG TARGETARCH
ARG TARGETVARIANT

WORKDIR /src

# Neueste Build-Werkzeuge & Node/Go Toolchains installieren
RUN apk add --no-cache \
    bash \
    ca-certificates \
    curl \
    git \
    nodejs \
    npm \
    tar \
    xz \
    && npm install -g "pnpm@${PNPM_VERSION}" \
    && BUILD_GO_ARCH="$(uname -m)" \
    && case "${BUILD_GO_ARCH}" in \
         x86_64)  BUILD_GO_ARCH="amd64" ;; \
         aarch64) BUILD_GO_ARCH="arm64" ;; \
       esac \
    && curl -fsSL "https://go.dev/dl/go${GO_VERSION}.linux-${BUILD_GO_ARCH}.tar.gz" -o /tmp/go.tar.gz \
    && tar -C /usr/local -xzf /tmp/go.tar.gz \
    && rm -f /tmp/go.tar.gz

ENV PATH="/usr/local/go/bin:${PATH}"
ENV CGO_ENABLED=0

# Upstream Pocket ID Repository (next / main) klonen & Version auslesen
RUN git clone --depth 1 --branch "${UPSTREAM_REF}" "${UPSTREAM_REPO}" /src/pocket-id

# 1. Frontend (Svelte / TypeScript) bauen
WORKDIR /src/pocket-id
RUN pnpm install --frozen-lockfile || pnpm install --no-frozen-lockfile \
    && pnpm --filter @pocket-id/frontend build || pnpm run build

# 2. Backend (Go Binary inkl. eingebettetem Frontend) für Zielarchitektur bauen
WORKDIR /src/pocket-id/backend
RUN case "${TARGETARCH}" in \
      amd64)  export GOOS=linux GOARCH=amd64 GOAMD64=v1 ;; \
      arm64)  export GOOS=linux GOARCH=arm64 ;; \
      arm)    export GOOS=linux GOARCH=arm GOARM="${TARGETVARIANT#v}" ; [ -z "$GOARM" ] && export GOARM=7 ;; \
      386)    export GOOS=linux GOARCH=386 GO386=sse2 ;; \
      *)      export GOOS=linux GOARCH="${TARGETARCH}" ;; \
    esac \
    && VERSION_STR="$(cat /src/pocket-id/.version 2>/dev/null || echo '3.0.0-next')" \
    && go build -trimpath \
       -ldflags="-s -w -X github.com/pocket-id/pocket-id/backend/internal/common.Version=${VERSION_STR}" \
       -o /out/pocket-id ./cmd/main.go \
    && chmod 0755 /out/pocket-id

# ------------------------------------------------------------------------------
# Stage 3: Finales Home Assistant App Image auf Basis von seb5594 Alpine Base
# ------------------------------------------------------------------------------
FROM ${BUILD_FROM}

ARG BUILD_ARCH
ARG BUILD_DATE
ARG BUILD_DESCRIPTION
ARG BUILD_NAME
ARG BUILD_REF
ARG BUILD_REPOSITORY
ARG BUILD_VERSION

# Runtime-Abhängigkeiten für Rootless (su-exec, shadow), SQLite Fail-Safe Backup,
# Reverse-Proxy Footer-Injection (caddy / python3) und Healthchecks installieren
RUN apk add --no-cache \
    bash \
    ca-certificates \
    caddy \
    curl \
    jq \
    openssl \
    python3 \
    shadow \
    sqlite \
    su-exec \
    tzdata

# Verzeichnisse vorbereiten
RUN mkdir -p /app /app/data /opt/pocket-id /var/log/pocket-id

# Kompiliertes Multi-Arch Binary aus dem Alpine-Builder übernehmen
COPY --from=source-builder /out/pocket-id /app/pocket-id

# Optional: Falls im upstream-next Image zusätzliche Assets vorhanden sind, sichern
COPY --from=upstream-next /app /opt/pocket-id/upstream-ref/

RUN chmod 0755 /app/pocket-id \
    && /app/pocket-id --version || true

# S6-Overlay Services, Skripte und Reverse-Proxy Footer-Injector kopieren
COPY rootfs /

# Ausführungsrechte für alle Skripte sicherstellen
RUN chmod +x /usr/local/bin/*.sh /usr/local/bin/*.py \
    && find /etc/s6-overlay -type f \( -name "run" -o -name "up" -o -name "finish" \) -exec chmod +x {} +

WORKDIR /app

HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
    CMD curl -fsS "http://127.0.0.1:${PORT:-1411}/healthz" || exit 1

LABEL \
    io.hass.name="${BUILD_NAME}" \
    io.hass.description="${BUILD_DESCRIPTION}" \
    io.hass.arch="${BUILD_ARCH}" \
    io.hass.type="addon" \
    io.hass.version="${BUILD_VERSION}" \
    maintainer="Sebastian Schmidt (seb5594)" \
    org.opencontainers.image.title="${BUILD_NAME}" \
    org.opencontainers.image.description="${BUILD_DESCRIPTION}" \
    org.opencontainers.image.vendor="seb5594" \
    org.opencontainers.image.authors="Sebastian Schmidt (seb5594)" \
    org.opencontainers.image.licenses="Apache-2.0" \
    org.opencontainers.image.url="https://github.com/seb5594/Home-Assistant-Pocket-ID-Addon" \
    org.opencontainers.image.source="https://github.com/${BUILD_REPOSITORY}" \
    org.opencontainers.image.created="${BUILD_DATE}" \
    org.opencontainers.image.revision="${BUILD_REF}" \
    org.opencontainers.image.version="${BUILD_VERSION}"
