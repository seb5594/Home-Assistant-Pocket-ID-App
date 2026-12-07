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
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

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


class ProxyHandler(BaseHTTPRequestHandler):
    upstream_host = "127.0.0.1"
    upstream_port = 1411
    inject_footer = True

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        # Nur Fehler loggen, um HA Supervisor Logs sauber zu halten
        return

    def _forward(self) -> None:
        content_length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(content_length) if content_length > 0 else None

        forward_headers = {}
        for k, v in self.headers.items():
            kl = k.lower()
            if kl in ("host", "connection", "keep-alive", "transfer-encoding"):
                continue
            # Unkomprimierte HTML-Antwort bevorzugen, wenn Footer-Injection aktiv ist
            if kl == "accept-encoding" and self.inject_footer:
                forward_headers[k] = "gzip, identity"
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

        is_html = "text/html" in content_type.lower()
        was_gzipped = False

        if self.inject_footer and is_html and resp_body:
            if "gzip" in content_encoding:
                try:
                    resp_body = gzip.decompress(resp_body)
                    was_gzipped = True
                except Exception:
                    pass
            resp_body = inject_footer_into_html(resp_body)
            if was_gzipped:
                resp_body = gzip.compress(resp_body)

        self.send_response(resp.status, resp.reason)
        for hk, hv in resp_headers:
            kl = hk.lower()
            if kl in ("content-length", "transfer-encoding", "connection", "content-security-policy"):
                # Inline-Footer-Script erlauben, indem restriktive script-src gelockert wird
                if kl == "content-security-policy" and self.inject_footer and is_html:
                    hv = hv.replace("script-src 'self'", "script-src 'self' 'unsafe-inline'")
                    self.send_header(hk, hv)
                continue
            self.send_header(hk, hv)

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
    parser = argparse.ArgumentParser(description="Pocket ID Ingress & Footer Injector Proxy")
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
