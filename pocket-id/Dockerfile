# syntax=docker/dockerfile:1
ARG BUILD_FROM=ghcr.io/seb5594/home-assistant-base:3.25
ARG BUILD_VERSION=3.0.0-dev.20261208.3
ARG VITE_PLUS_IMAGE=ghcr.io/voidzero-dev/vite-plus:1.7.0@sha256:dcdbe5282b3c2087fec3f5e38272b8e04939f1ef5c565b8bfec0cbfb66f238ae
ARG UPSTREAM_TAG=next
ARG UPSTREAM_REF=7c74cb2cac335016fbfc7e528bb22f6bccc1ff71
ARG UPSTREAM_VERSION=v2.19.2-next
ARG UPSTREAM_IMAGE_DIGEST=sha256:c28efba07d9ec37b2d4f866519d71fdd4989088ed4243341796090967778d4bf
ARG GO_VERSION=1.27.4
ARG GO_SHA256_AMD64=7226736c2339719cda28fbf3a54d71aa63bcefe376e98cef00034268dab24840
ARG GO_SHA256_ARM64=3392582988a273a87ab5043ee1b2c9c17a2c3c00580bf9326c47a2e0aaaeac92
ARG BUILD_TAGS=

# Pocket ID's own toolchain image is used only for the frontend builder. The shipped app image
# remains based on the user's Alpine Home Assistant base image below.
FROM --platform=$BUILDPLATFORM alpine:3.25 AS upstream-source
ARG UPSTREAM_REF
SHELL ["/bin/ash", "-o", "pipefail", "-c"]
RUN apk add --no-cache ca-certificates git \
    && git init /src \
    && git -C /src remote add origin https://github.com/pocket-id/pocket-id.git \
    && git -C /src fetch --depth 1 origin "${UPSTREAM_REF}" \
    && git -C /src checkout --detach FETCH_HEAD \
    && test "$(git -C /src rev-parse HEAD)" = "${UPSTREAM_REF}" \
    && mkdir -p /src-export \
    && git -C /src archive HEAD | tar -x -C /src-export \
    && if grep -Fq 'func upgradeLegacyDatabase' /src-export/backend/internal/bootstrap/upgrade_tool_bootstrap.go \
       && grep -Fq 'legacyMigrationsTable = "schema_migrations"' /src-export/backend/internal/bootstrap/upgrade_tool_bootstrap.go; then \
         printf '%s\n' true > /upstream-has-v2-upgrader; \
       else \
         printf '%s\n' false > /upstream-has-v2-upgrader; \
       fi

FROM --platform=$BUILDPLATFORM ${VITE_PLUS_IMAGE} AS frontend-builder
ENV CI=true
WORKDIR /app
COPY --from=upstream-source --chown=vp:vp /src-export/ /app/
RUN --mount=type=cache,id=pocket-id-pnpm,target=/home/vp/.local/share/pnpm/store,sharing=locked,uid=1000,gid=1000 \
    vp -C frontend install --frozen-lockfile --prefer-offline

COPY --chown=vp:vp frontend-patches/patch-footer.cjs /tmp/patch-footer.cjs
COPY --chown=vp:vp frontend-patches/patch-ingress-base.cjs /tmp/patch-ingress-base.cjs
COPY --chown=vp:vp frontend-patches/BrandFooter.svelte /tmp/BrandFooter.svelte
RUN node /tmp/patch-footer.cjs \
      /app/frontend/src/routes/+layout.svelte \
      /tmp/BrandFooter.svelte \
      /app/frontend/src/lib/components/BrandFooter.svelte \
    && node /tmp/patch-ingress-base.cjs /app/frontend/vite.config.ts
RUN --mount=type=cache,target=/app/frontend/node_modules/.vite,uid=1000,gid=1000 \
    --mount=type=cache,target=/app/frontend/.svelte-kit,uid=1000,gid=1000 \
    BUILD_OUTPUT_PATH=dist vp -C frontend run build

FROM --platform=$BUILDPLATFORM alpine:3.25 AS backend-builder
ARG GO_VERSION
ARG GO_SHA256_AMD64
ARG GO_SHA256_ARM64
ARG TARGETOS=linux
ARG TARGETARCH
ARG TARGETVARIANT
ARG BUILD_TAGS
WORKDIR /src
SHELL ["/bin/ash", "-o", "pipefail", "-c"]
RUN apk add --no-cache ca-certificates curl tar
RUN set -eux; \
    case "$(uname -m)" in \
      x86_64) go_arch=amd64; go_sha="${GO_SHA256_AMD64}" ;; \
      aarch64) go_arch=arm64; go_sha="${GO_SHA256_ARM64}" ;; \
      *) echo "Unsupported build platform: $(uname -m)" >&2; exit 1 ;; \
    esac; \
    curl -fsSLo /tmp/go.tar.gz "https://go.dev/dl/go${GO_VERSION}.linux-${go_arch}.tar.gz"; \
    echo "${go_sha}  /tmp/go.tar.gz" | sha256sum -c -; \
    tar -C /usr/local -xzf /tmp/go.tar.gz; \
    rm /tmp/go.tar.gz
ENV PATH="/usr/local/go/bin:${PATH}"
ENV CGO_ENABLED=0

COPY --from=upstream-source /src-export/ /src/pocket-id/
WORKDIR /src/pocket-id
WORKDIR /src/pocket-id/backend
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist
RUN go mod download
RUN mkdir -p /out && case "${TARGETARCH}/${TARGETVARIANT}" in \
      amd64/) export GOOS=linux GOARCH=amd64 GOAMD64=v1 ;; \
      arm64/) export GOOS=linux GOARCH=arm64 ;; \
      arm/v6) export GOOS=linux GOARCH=arm GOARM=6 ;; \
      arm/v7) export GOOS=linux GOARCH=arm GOARM=7 ;; \
      386/) export GOOS=linux GOARCH=386 GO386=sse2 ;; \
      *) echo "Unsupported Pocket ID target architecture: ${TARGETARCH}/${TARGETVARIANT}" >&2; exit 1 ;; \
    esac; \
    VERSION="$(cat /src/pocket-id/.version)"; \
    go build -tags "${BUILD_TAGS}" \
      -ldflags="-X github.com/pocket-id/pocket-id/backend/internal/version.Current=${VERSION} -buildid=${VERSION}" \
      -trimpath -o /out/pocket-id ./cmd

ARG BUILD_FROM
FROM ${BUILD_FROM}
ARG BUILD_ARCH
ARG BUILD_DATE
ARG BUILD_DESCRIPTION
ARG BUILD_NAME
ARG BUILD_REF
ARG BUILD_REPOSITORY
ARG BUILD_VERSION
ARG UPSTREAM_TAG
ARG UPSTREAM_REF
ARG UPSTREAM_VERSION
ARG UPSTREAM_IMAGE_DIGEST
ARG GO_VERSION
ARG BUILD_TAGS

COPY requirements.runtime.txt /tmp/runtime-requirements.txt
RUN apk add --no-cache \
      bash \
      ca-certificates \
      curl \
      openssl \
      py3-cryptography \
      py3-pip \
      py3-pynacl \
      python3 \
      libc-utils \
      shadow \
      su-exec \
      tzdata \
    && mkdir -p /app /run/pocket-id /var/log/pocket-id /opt/python \
    && python3 -m pip install --no-cache-dir --no-deps --require-hashes \
         --target=/opt/python -r /tmp/runtime-requirements.txt

ENV PYTHONPATH=/opt/python PYTHONUNBUFFERED=1
COPY --from=backend-builder /out/pocket-id /app/pocket-id
COPY --from=upstream-source /upstream-has-v2-upgrader /app/upstream-has-v2-upgrader
COPY rootfs /
RUN printf '%s\n' "${UPSTREAM_VERSION}" > /app/upstream-version \
    && if { [ "${BUILD_ARCH}" = "amd64" ] || [ "${BUILD_ARCH}" = "aarch64" ]; } \
       && [ "$(cat /app/upstream-has-v2-upgrader)" = "true" ]; then \
         printf '%s\n' true > /app/upstream-v2-upgrade-supported; \
       else \
         printf '%s\n' false > /app/upstream-v2-upgrade-supported; \
       fi \
    && chmod 0755 /app/pocket-id \
    && chmod +x /usr/local/bin/*.sh /usr/local/bin/*.py \
    && find /etc/s6-overlay -type f \( -name run -o -name finish -o -name up \) -exec chmod +x {} \;

WORKDIR /app
EXPOSE 1411 5594 1414/udp
HEALTHCHECK --interval=90s --timeout=5s --start-period=20s --retries=3 CMD ["/usr/local/bin/pocket-id-healthcheck.sh"]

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
    org.opencontainers.image.licenses="MIT" \
    org.opencontainers.image.url="https://github.com/seb5594/Home-Assistant-Pocket-ID-App" \
    org.opencontainers.image.source="https://github.com/${BUILD_REPOSITORY}" \
    org.opencontainers.image.created="${BUILD_DATE}" \
    org.opencontainers.image.revision="${BUILD_REF}" \
    org.opencontainers.image.version="${BUILD_VERSION}" \
    io.pocket-id.upstream.tag="${UPSTREAM_TAG}" \
    io.pocket-id.upstream.version="${UPSTREAM_VERSION}" \
    io.pocket-id.upstream.revision="${UPSTREAM_REF}" \
    io.pocket-id.upstream.image.digest="${UPSTREAM_IMAGE_DIGEST}" \
    io.pocket-id.go.version="${GO_VERSION}"
