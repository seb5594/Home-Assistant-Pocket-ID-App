#!/usr/bin/env python3
"""
Leichtgewichtiger Async-Reverse-Proxy mit HTML/JS Footer-Injection für Pocket ID.
Leitet alle Anfragen (inkl. WebAuthn/Passkey APIs, OIDC, Assets) transparent an
Pocket ID (127.0.0.1:1411) weiter und injiziert in HTML-Antworten (Startseite/Login
sowie Admin- & User-Dashboard) zentriert den gewünschten Footer:

  Application developed by seb5594 (Sebastian Schmidt) [Link -> github.com/seb5594]
  [ Support my work ☕🍺 ] -> https://paypal.me/seb5594
  Made with ♥ in Germany 🇩🇪
  Home Assistant App made with ♥ in Germany 🇩🇪 -> https://github.com/seb5594/Home-Assistant-Hub

Funktioniert sowohl bei SSR-HTML als auch bei clientseitigem SvelteKit-Routing
über einen MutationObserver!
"""

import argparse
import gzip
import http.client
import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import quote, urlsplit

INGRESS_BASE_PLACEHOLDER = "/__HA_INGRESS_PATH__"
INGRESS_PREFIX_RE = re.compile(r"^/api/hassio_ingress/[A-Za-z0-9_-]+/?$")
URL_ATTRIBUTE_RE = re.compile(
    r"(?P<attribute>\b(?:href|src|action|formaction|poster|data-src)\s*=\s*)"
    r"(?P<quote>[\"'])(?P<url>/[^\"']*)(?P=quote)",
    re.IGNORECASE,
)
CSS_ROOT_URL_RE = re.compile(r"url\(\s*(?P<quote>[\"']?)(?P<url>/(?!/)[^\"')]+)(?P=quote)\s*\)", re.IGNORECASE)

INGRESS_COMPAT_SCRIPT = r"""(() => {
  const prefix = __PREFIX_JSON__;
  if (!prefix) return;

  function withPrefix(value) {
    if (typeof value !== 'string' || !value.startsWith('/') || value.startsWith('//')) return value;
    if (value === prefix || value.startsWith(prefix + '/')) return value;
    return prefix + value;
  }

  function withPrefixUrl(value) {
    const raw = value instanceof URL ? value.href : value;
    if (typeof raw !== 'string') return value;
    try {
      const url = new URL(raw, window.location.href);
      if (url.origin !== window.location.origin) return value;
      const pathname = withPrefix(url.pathname);
      if (pathname === url.pathname) return value;
      url.pathname = pathname;
      if (value instanceof URL) return url;
      return /^[a-z][a-z0-9+.-]*:/i.test(raw) ? url.href : url.pathname + url.search + url.hash;
    } catch (_) {
      return value;
    }
  }

  const originalFetch = window.fetch.bind(window);
  window.fetch = (input, init) => {
    if (input instanceof Request) {
      return originalFetch(new Request(withPrefixUrl(input.url), input), init);
    }
    return originalFetch(withPrefixUrl(input), init);
  };

  const originalXhrOpen = XMLHttpRequest.prototype.open;
  XMLHttpRequest.prototype.open = function(method, url, ...rest) {
    return originalXhrOpen.call(this, method, withPrefixUrl(url), ...rest);
  };

  for (const method of ['pushState', 'replaceState']) {
    const original = history[method].bind(history);
    history[method] = (state, title, url) => original(state, title, url == null ? url : withPrefixUrl(url));
  }

  const originalWindowOpen = window.open.bind(window);
  window.open = (url, ...rest) => originalWindowOpen(withPrefixUrl(url), ...rest);

  function patchElement(element) {
    if (!(element instanceof Element)) return;
    for (const name of ['href', 'src', 'action', 'formaction', 'poster', 'data-src']) {
      const value = element.getAttribute(name);
      if (value) {
        const next = withPrefix(value);
        if (next !== value) element.setAttribute(name, next);
      }
    }
  }

  function patchTree(node) {
    patchElement(node);
    if (node && node.querySelectorAll) node.querySelectorAll('[href], [src], [action], [formaction], [poster], [data-src]').forEach(patchElement);
  }

  patchTree(document.documentElement);
  new MutationObserver((records) => {
    for (const record of records) {
      if (record.type === 'attributes') patchElement(record.target);
      for (const node of record.addedNodes) patchTree(node);
    }
  }).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ['href', 'src', 'action', 'formaction', 'poster', 'data-src'],
    childList: true,
    subtree: true
  });

  document.addEventListener('click', (event) => {
    const anchor = event.target instanceof Element ? event.target.closest('a[href]') : null;
    if (anchor) patchElement(anchor);
  }, true);
})();
"""

FOOTER_SNIPPET_HTML = """
<!-- seb5594 Pocket ID Home Assistant App Footer Injection -->
<style id="seb5594-ha-footer-style">
  #seb5594-ha-footer {
    width: 100%;
    text-align: center;
    padding: 1.25rem 1rem 1.75rem 1rem;
    margin-top: 2rem;
    font-family: ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 0.85rem;
    line-height: 1.6;
    color: rgba(148, 163, 184, 0.95);
    border-top: 1px solid rgba(148, 163, 184, 0.16);
    position: relative;
    z-index: 40;
  }
  #seb5594-ha-footer a.seb5594-link {
    color: #818cf8;
    text-decoration: none;
    font-weight: 500;
    transition: color 0.15s ease;
  }
  #seb5594-ha-footer a.seb5594-link:hover {
    color: #a5b4fc;
    text-decoration: underline;
  }
  #seb5594-ha-footer .seb5594-support-row {
    margin: 0.65rem 0;
  }
  #seb5594-ha-footer a.seb5594-support-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 0.4rem;
    padding: 0.45rem 1.05rem;
    border-radius: 9999px;
    background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%);
    color: #ffffff !important;
    font-weight: 600;
    font-size: 0.84rem;
    text-decoration: none !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.35);
    transition: transform 0.15s ease, box-shadow 0.15s ease, filter 0.15s ease;
  }
  #seb5594-ha-footer a.seb5594-support-btn:hover {
    transform: translateY(-1px);
    filter: brightness(1.08);
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.48);
  }
  #seb5594-ha-footer .seb5594-meta-line {
    margin-top: 0.2rem;
    font-size: 0.8rem;
    opacity: 0.92;
  }
</style>
<script id="seb5594-ha-footer-script">
(function() {
  const FOOTER_ID = "seb5594-ha-footer";
  const FOOTER_MARKUP = `
    <div id="${FOOTER_ID}" role="contentinfo">
      <div>
        Application developed by
        <a class="seb5594-link" href="https://github.com/seb5594" target="_blank" rel="noopener noreferrer">
          seb5594 (Sebastian Schmidt)
        </a>
      </div>
      <div class="seb5594-support-row">
        <a class="seb5594-support-btn" href="https://paypal.me/seb5594" target="_blank" rel="noopener noreferrer">
          Support my work ☕🍺
        </a>
      </div>
      <div class="seb5594-meta-line">Made with ♥ in Germany 🇩🇪</div>
      <div class="seb5594-meta-line">
        <a class="seb5594-link" href="https://github.com/seb5594/Home-Assistant-Hub" target="_blank" rel="noopener noreferrer">
          Home Assistant App made with ♥ in Germany 🇩🇪
        </a>
      </div>
    </div>
  `;

  function mountFooter() {
    if (!document.body) return;
    if (document.getElementById(FOOTER_ID)) return;

    // Bevorzugt nach <main> oder innerhalb des Haupt-App-Containers einfügen,
    // damit Startseite/Login UND Dashboard den Footer sauber zentriert anzeigen.
    const targetContainer =
      document.querySelector("main") ||
      document.querySelector("#svelte") ||
      document.body;

    const wrapper = document.createElement("div");
    wrapper.innerHTML = FOOTER_MARKUP.trim();
    const footerEl = wrapper.firstElementChild;
    if (footerEl) {
      if (targetContainer === document.querySelector("main") && targetContainer.parentElement) {
        targetContainer.parentElement.appendChild(footerEl);
      } else {
        targetContainer.appendChild(footerEl);
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mountFooter);
  } else {
    mountFooter();
  }

  // SPA / SvelteKit Navigation überwachen
  const observer = new MutationObserver(function() {
    if (!document.getElementById(FOOTER_ID)) {
      mountFooter();
    }
  });
  observer.observe(document.documentElement, { childList: true, subtree: true });
})();
</script>
"""


def inject_footer_into_html(html_bytes: bytes, charset: str = "utf-8") -> bytes:
    """Injiziert das Footer-Snippet direkt vor </body> (oder ans Ende)."""
    try:
        text = html_bytes.decode(charset, errors="replace")
    except LookupError:
        text = html_bytes.decode("utf-8", errors="replace")

    if "seb5594-ha-footer-script" in text:
        return html_bytes

    if "</body>" in text.lower():
        text = re.sub(
            r"</body>",
            lambda _: FOOTER_SNIPPET_HTML + "\n</body>",
            text,
            count=1,
            flags=re.IGNORECASE,
        )
    else:
        text = text + "\n" + FOOTER_SNIPPET_HTML

    return text.encode("utf-8")


def normalize_ingress_prefix(value: str | None, header_name: str = "X-Ingress-Path") -> str:
    """Accept only Supervisor's token-scoped ingress path, without query or fragment."""
    value = (value or "").strip()
    if not value:
        return ""
    if not INGRESS_PREFIX_RE.fullmatch(value):
        raise ValueError(f"Invalid {header_name} header")
    return value.rstrip("/")


def get_ingress_prefix(headers) -> str:
    """Read either Home Assistant prefix header and validate the token-scoped path."""
    prefixes = []
    for header in ("X-Forwarded-Prefix", "X-Ingress-Path"):
        value = headers.get(header)
        if value and value.strip():
            prefixes.append((header, normalize_ingress_prefix(value, header)))

    if not prefixes:
        return ""
    if len({prefix for _, prefix in prefixes}) > 1:
        raise ValueError("Conflicting X-Forwarded-Prefix and X-Ingress-Path headers")
    return prefixes[0][1]


def prefix_root_path(path: str, prefix: str) -> str:
    """Add the ingress mount to same-origin root-relative URLs exactly once."""
    if not prefix or not path.startswith("/") or path.startswith("//"):
        return path
    if path == prefix or path.startswith(prefix + "/"):
        return path
    return prefix + path


def rewrite_location_header(value: str, prefix: str) -> str:
    try:
        parsed = urlsplit(value)
    except ValueError:
        return value
    if parsed.scheme or parsed.netloc:
        return value
    # SvelteKit's server-side `resolve()` embeds the build-time base in the
    # Location header. Unlike HTML/JS bodies, headers do not pass through
    # rewrite_ingress_payload(), so replace it with the active prefix (empty
    # for direct access) before adding any prefix to ordinary root-relative URLs.
    path = parsed.path.replace(INGRESS_BASE_PLACEHOLDER, prefix)
    if INGRESS_BASE_PLACEHOLDER not in parsed.path:
        path = prefix_root_path(path, prefix)

    # The login redirect can also carry a root-relative return path in its
    # query string. Rebase encoded marker occurrences without decoding or
    # re-encoding unrelated query parameters (for example signed state).
    encoded_marker = quote(INGRESS_BASE_PLACEHOLDER, safe="")
    encoded_prefix = quote(prefix, safe="")
    query = re.sub(re.escape(encoded_marker), encoded_prefix, parsed.query, flags=re.IGNORECASE)
    query = query.replace(INGRESS_BASE_PLACEHOLDER, prefix)
    return parsed._replace(path=path, query=query).geturl()


def rewrite_set_cookie(value: str, prefix: str) -> str:
    if not prefix:
        return value
    return re.sub(r"(?i)(;\s*path=)/(?=;|$)", lambda match: match.group(1) + prefix + "/", value)


def rewrite_manifest_json(text: str, prefix: str) -> str:
    if not prefix:
        return text
    try:
        manifest = json.loads(text)
    except json.JSONDecodeError:
        return text

    def visit(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in {"id", "start_url", "scope", "src"} and isinstance(child, str):
                    value[key] = prefix_root_path(child, prefix)
                else:
                    visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)

    visit(manifest)
    return json.dumps(manifest, separators=(",", ":"), ensure_ascii=False)


def rewrite_ingress_payload(payload: bytes, content_type: str, prefix: str) -> tuple[bytes, bool]:
    """Rebase Pocket ID's static client for the per-installation Supervisor ingress path."""
    lowered_type = content_type.lower()
    is_html = "text/html" in lowered_type or "application/xhtml+xml" in lowered_type
    is_css = "text/css" in lowered_type
    is_manifest = "manifest+json" in lowered_type
    is_javascript = "javascript" in lowered_type or "ecmascript" in lowered_type
    is_text = is_html or is_css or is_manifest or is_javascript or lowered_type.startswith("text/")
    if not payload or not is_text:
        return payload, False

    text = payload.decode("utf-8", errors="replace")
    original_text = text
    text = text.replace(INGRESS_BASE_PLACEHOLDER, prefix)

    if is_html and prefix:
        text = URL_ATTRIBUTE_RE.sub(
            lambda match: (
                match.group("attribute")
                + match.group("quote")
                + prefix_root_path(match.group("url"), prefix)
                + match.group("quote")
            ),
            text,
        )
        base_and_compat = (
            f'<base href="{prefix}/">'
            f'<script src="{prefix}/ha-ingress-compat.js"></script>'
        )
        if "ha-ingress-compat.js" not in text:
            if re.search(r"<head(?:\s[^>]*)?>", text, flags=re.IGNORECASE):
                text = re.sub(r"<head(?:\s[^>]*)?>", lambda match: match.group(0) + base_and_compat,
                              text, count=1, flags=re.IGNORECASE)
            else:
                text = base_and_compat + text
    elif is_css and prefix:
        text = CSS_ROOT_URL_RE.sub(
            lambda match: "url(" + match.group("quote")
            + prefix_root_path(match.group("url"), prefix) + match.group("quote") + ")",
            text,
        )
    elif is_manifest:
        text = rewrite_manifest_json(text, prefix)

    return text.encode("utf-8"), text != original_text


def make_ingress_compat_script(prefix: str) -> bytes:
    """Patch root-relative fetches, navigation, and generated links in Pocket ID's SPA."""
    return INGRESS_COMPAT_SCRIPT.replace("__PREFIX_JSON__", json.dumps(prefix)).encode("utf-8")


def allow_ingress_framing(csp: str) -> str:
    """Allow HA's same-origin ingress iframe without broadening other frame origins."""
    rewritten_policies = []
    for policy in csp.split(","):
        directives = policy.split(";")
        found = False
        for index, directive in enumerate(directives):
            parts = directive.split()
            if not parts or parts[0].lower() != "frame-ancestors":
                continue
            sources = [source for source in parts[1:] if source.lower() != "'none'"]
            if not any(source.lower() == "'self'" for source in sources):
                sources.append("'self'")
            leading_space = directive[:len(directive) - len(directive.lstrip())]
            directives[index] = leading_space + " ".join(["frame-ancestors", *sources])
            found = True
        if not found:
            directives.append(" frame-ancestors 'self'")
        rewritten_policies.append(";".join(directives))
    return ",".join(rewritten_policies)


class ProxyHandler(BaseHTTPRequestHandler):
    upstream_host = "127.0.0.1"
    upstream_port = 1411
    inject_footer = True

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        # Nur Fehler loggen, um HA Supervisor Logs sauber zu halten
        return

    def _forward(self) -> None:
        try:
            ingress_prefix = get_ingress_prefix(self.headers)
        except ValueError as exc:
            print(f"[ingress-proxy] Rejected ingress prefix from {self.client_address[0]}: {exc}",
                  file=sys.stderr, flush=True)
            body = b"Home Assistant sent an invalid or conflicting ingress path header."
            self.send_response(400)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
            return

        request_path = urlsplit(self.path).path
        if request_path == "/":
            present_headers = [
                name for name in ("X-Forwarded-Prefix", "X-Ingress-Path")
                if self.headers.get(name)
            ]
            header_summary = ",".join(present_headers) if present_headers else "none"
            mode = "subpath rewriting enabled" if ingress_prefix else "direct-root mode; no prefix received"
            print(f"[ingress-proxy] Root request from {self.client_address[0]}: {mode}; headers={header_summary}.",
                  file=sys.stderr, flush=True)

        if request_path == "/ha-ingress-compat.js" and self.command in {"GET", "HEAD"}:
            body = make_ingress_compat_script(ingress_prefix)
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
            return

        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length) if content_length > 0 else None

        forward_headers = {}
        for k, v in self.headers.items():
            kl = k.lower()
            if kl in (
                "host", "connection", "keep-alive", "transfer-encoding",
                "x-forwarded-prefix", "x-ingress-path",
            ):
                continue
            if kl in ("if-none-match", "if-modified-since", "range"):
                continue
            # The proxy rebases static content per request, so ask the upstream for identity encoding.
            if kl == "accept-encoding":
                forward_headers[k] = "identity"
                continue
            forward_headers[k] = v

        forward_headers["Host"] = self.headers.get("Host", f"{self.upstream_host}:{self.upstream_port}")
        client_ip = self.client_address[0]
        existing_xff = self.headers.get("X-Forwarded-For")
        forward_headers["X-Forwarded-For"] = f"{existing_xff}, {client_ip}" if existing_xff else client_ip
        forward_headers.setdefault("X-Forwarded-Proto", "http")

        conn = http.client.HTTPConnection(self.upstream_host, self.upstream_port, timeout=30)
        try:
            conn.request(self.command, self.path, body=body, headers=forward_headers)
            resp = conn.getresponse()
            resp_body = resp.read()
            resp_headers = resp.getheaders()
        except Exception as exc:
            print(f"[ingress-proxy] Upstream request failed for {self.path}: {exc}", file=sys.stderr, flush=True)
            err_msg = f"Pocket ID Upstream noch nicht bereit: {exc}".encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(err_msg)))
            self.end_headers()
            self.wfile.write(err_msg)
            return
        finally:
            conn.close()

        content_type = ""
        content_encoding = ""
        for hk, hv in resp_headers:
            if hk.lower() == "content-type":
                content_type = hv
            elif hk.lower() == "content-encoding":
                content_encoding = hv.lower()

        is_html = "text/html" in content_type.lower() or "application/xhtml+xml" in content_type.lower()
        was_gzipped = False
        payload_can_be_rewritten = True
        payload_rewritten = False

        if "gzip" in content_encoding:
            try:
                resp_body = gzip.decompress(resp_body)
                was_gzipped = True
            except Exception:
                print(f"[ingress-proxy] Could not decompress upstream response for {self.path}.", file=sys.stderr, flush=True)
                payload_can_be_rewritten = False
        elif content_encoding and any(
            content_type.lower().startswith(kind)
            for kind in ("text/", "application/javascript", "application/manifest+json")
        ):
            print(f"[ingress-proxy] Unsupported upstream encoding {content_encoding!r} for {self.path}.",
                  file=sys.stderr, flush=True)
            err_msg = b"Pocket ID returned an unsupported encoding through Home Assistant Ingress."
            self.send_response(502)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(err_msg)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(err_msg)
            return

        if resp_body and payload_can_be_rewritten:
            resp_body, payload_rewritten = rewrite_ingress_payload(resp_body, content_type, ingress_prefix)
            if self.inject_footer and is_html:
                resp_body = inject_footer_into_html(resp_body)
                payload_rewritten = True

        if was_gzipped and resp_body:
            resp_body = gzip.compress(resp_body)

        self.send_response(resp.status, resp.reason)
        vary_header_sent = False
        for hk, hv in resp_headers:
            kl = hk.lower()
            if kl in ("content-length", "transfer-encoding", "connection"):
                continue
            if payload_rewritten and kl in ("etag", "content-md5", "accept-ranges", "cache-control"):
                continue
            if kl == "content-security-policy":
                if ingress_prefix:
                    hv = allow_ingress_framing(hv)
                if self.inject_footer and is_html:
                    hv = hv.replace("script-src 'self'", "script-src 'self' 'unsafe-inline'")
                self.send_header(hk, hv)
                continue
            if kl in ("location", "content-location"):
                hv = rewrite_location_header(hv, ingress_prefix)
            elif kl == "link" and ingress_prefix:
                hv = re.sub(r"<(/(?!/)[^>]+)>", lambda match: "<" + prefix_root_path(match.group(1), ingress_prefix) + ">", hv)
            elif kl == "set-cookie" and ingress_prefix:
                hv = rewrite_set_cookie(hv, ingress_prefix)
            elif kl == "vary":
                vary_header_sent = True
                if ingress_prefix:
                    vary = {item.strip().lower() for item in hv.split(",")}
                    for header in ("X-Forwarded-Prefix", "X-Ingress-Path"):
                        if header.lower() not in vary:
                            hv += f", {header}"
                            vary.add(header.lower())
            self.send_header(hk, hv)

        if ingress_prefix and not vary_header_sent:
            self.send_header("Vary", "X-Forwarded-Prefix, X-Ingress-Path")
        if payload_rewritten:
            self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(resp_body)))
        self.end_headers()
        if resp_body and self.command != "HEAD":
            self.wfile.write(resp_body)

    do_GET = _forward
    do_POST = _forward
    do_PUT = _forward
    do_PATCH = _forward
    do_DELETE = _forward
    do_OPTIONS = _forward
    do_HEAD = _forward


def main() -> int:
    parser = argparse.ArgumentParser(description="Pocket ID Home Assistant ingress and web proxy")
    parser.add_argument("--listen-host", default="0.0.0.0")
    parser.add_argument("--listen-port", type=int, default=1412)
    parser.add_argument("--upstream-host", default="127.0.0.1")
    parser.add_argument("--upstream-port", type=int, default=1411)
    parser.add_argument("--inject-footer", default="true")
    args = parser.parse_args()

    ProxyHandler.upstream_host = args.upstream_host
    ProxyHandler.upstream_port = args.upstream_port
    ProxyHandler.inject_footer = args.inject_footer.lower() in ("1", "true", "yes", "on")

    server = ThreadingHTTPServer((args.listen_host, args.listen_port), ProxyHandler)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
