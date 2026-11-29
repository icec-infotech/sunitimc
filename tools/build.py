#!/usr/bin/env python3
"""Snapshot the public sunitimc.com WordPress page into a self-contained static site.

Usage: python3 tools/build.py [--live]
  --live  build for the real domain (https://sunitimc.com/) and allow search indexing.
          Without it, builds a noindex preview for GitHub Pages.
"""
import hashlib
import html as htmllib
import os
import re
import sys
import urllib.parse
import urllib.request

SOURCE_URL = "https://sunitimc.com/"
LIVE = "--live" in sys.argv
BASE_URL = "https://sunitimc.com/" if LIVE else "https://icec-infotech.github.io/sunitimc/"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET_DIR = os.path.join(ROOT, "assets")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36"

ASSET_HOSTS = {"sunitimc.com", "i0.wp.com", "i1.wp.com", "i2.wp.com", "i3.wp.com", "c0.wp.com", "s0.wp.com", "cdn.jsdelivr.net"}
URL_RE = re.compile(
    r"""(?:https?:)?(?:\\/\\/|//)(?:sunitimc\.com|i[0-3]\.wp\.com|c0\.wp\.com|s0\.wp\.com|cdn\.jsdelivr\.net)(?:\\/|/)[^"'\s<>)]*"""
)
CSS_URL_RE = re.compile(r"""url\(\s*(['"]?)([^'")]+)\1\s*\)""")
CSS_IMPORT_RE = re.compile(r"""@import\s+(['"])([^'"]+)\1""")

downloaded = {}  # absolute url -> local filename


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(), r.headers.get("Content-Type", "")


def normalize(raw):
    url = htmllib.unescape(raw).replace("\\/", "/")
    if url.startswith("//"):
        url = "https:" + url
    return url


def is_asset(url):
    p = urllib.parse.urlsplit(url)
    if p.hostname not in ASSET_HOSTS:
        return False
    if p.hostname == "sunitimc.com":
        return p.path.startswith(("/wp-content/", "/wp-includes/", "/_static/"))
    return True


def local_name(url, ctype):
    p = urllib.parse.urlsplit(url)
    base = os.path.basename(p.path.rstrip("/")) or "file"
    stem, ext = os.path.splitext(base)
    if "??" in url or "/_static/" in p.path or not ext:
        stem = "bundle"
        ext = ".css" if "css" in ctype else ".js" if "javascript" in ctype else ext or ".bin"
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", stem)[:60]
    digest = hashlib.sha1(url.encode()).hexdigest()[:8]
    keep_plain = not p.query and "??" not in url and p.hostname == "sunitimc.com"
    name = f"{stem}{ext}" if keep_plain else f"{stem}-{digest}{ext}"
    if name in downloaded.values() and downloaded.get(url) != name:
        name = f"{stem}-{digest}{ext}"
    return name


def download(url):
    if url in downloaded:
        return downloaded[url]
    data, ctype = fetch(url)
    name = local_name(url, ctype)
    downloaded[url] = name
    if name.endswith(".css"):
        data = rewrite_css(data.decode("utf-8", "replace"), url).encode("utf-8")
    with open(os.path.join(ASSET_DIR, name), "wb") as f:
        f.write(data)
    return name


def rewrite_css(css, css_url):
    def resolve(ref):
        ref = ref.strip()
        if ref.startswith(("data:", "#")):
            return None
        return urllib.parse.urljoin(css_url, ref)

    def sub_url(m):
        target = resolve(m.group(2))
        if not target or not is_asset(target):
            return m.group(0)
        return f"url({m.group(1)}{download(target)}{m.group(1)})"

    def sub_import(m):
        target = resolve(m.group(2))
        if not target or not is_asset(target):
            return m.group(0)
        return f"@import {m.group(1)}{download(target)}{m.group(1)}"

    return CSS_URL_RE.sub(sub_url, CSS_IMPORT_RE.sub(sub_import, css))


def rewrite_urls(text, absolute):
    def sub(m):
        url = normalize(m.group(0))
        if not is_asset(url):
            return m.group(0)
        name = download(url)
        return (BASE_URL + "assets/" + name) if absolute else ("assets/" + name)

    return URL_RE.sub(sub, text)


def strip_wordpress_extras(h):
    drop_link = re.compile(
        r"<link[^>]*rel=['\"](?:alternate|EditURI|https://api\.w\.org/|shortlink|dns-prefetch|preconnect)['\"][^>]*/?>\s*"
    )
    h = drop_link.sub("", h)
    drop_scripts = [
        r"<script[^>]*id=\"jetpack-mu-wpcom-settings-js-before\"[^>]*>.*?</script>\s*",
        r"<script[^>]*type=\"speculationrules\"[^>]*>.*?</script>\s*",
        r"<script[^>]*bilmur\.min\.js[^>]*>\s*</script>\s*",
        r"<script[^>]*id=\"jetpack-stats-js-before\"[^>]*>.*?</script>\s*",
        r"<script[^>]*id=\"jetpack-stats-js\"[^>]*>\s*</script>\s*",
        r"<script[^>]*id=\"wp-emoji-settings\"[^>]*>.*?</script>\s*",
        r"<script type=\"module\">\s*/\*! This file is auto-generated \*/.*?</script>\s*",
    ]
    for pat in drop_scripts:
        h, n = re.subn(pat, "", h, flags=re.S)
        if n != 1:
            raise SystemExit(f"expected exactly one match for {pat!r}, got {n}")
    h = re.sub(r"<meta id=\"bilmur\"[^>]*/?>\s*", "", h)
    return h


def rewrite_internal_links(h):
    h = re.sub(r'href="(?:https://sunitimc\.com)?/(#[^"]+)"', r'href="\1"', h)
    h = re.sub(r'href="(?:https://sunitimc\.com/?|/)"', 'href="./"', h)
    return h


def main():
    os.makedirs(ASSET_DIR, exist_ok=True)
    data, _ = fetch(SOURCE_URL)
    h = data.decode("utf-8")

    h = strip_wordpress_extras(h)

    stock_encoded = urllib.parse.quote("https://sunitimc.com/wp-content/uploads/2026/10/Stock_pricelist.xlsx", safe="")
    if stock_encoded not in h:
        raise SystemExit("Office viewer link to the stock Excel not found")

    h = re.sub(r"<script type=\"application/ld\+json\">.*?</script>", lambda m: rewrite_urls(m.group(0), True), h, flags=re.S)
    h = re.sub(r"<meta[^>]+>", lambda m: rewrite_urls(m.group(0), True), h)
    h = rewrite_urls(h, False)

    stock_local = BASE_URL + "assets/" + downloaded["https://sunitimc.com/wp-content/uploads/2026/10/Stock_pricelist.xlsx"]
    h = h.replace(stock_encoded, urllib.parse.quote(stock_local, safe=""))

    h = re.sub(
        r"<style([^>]*)>(.*?)</style>",
        lambda m: f"<style{m.group(1)}>{rewrite_css(m.group(2), SOURCE_URL)}</style>",
        h,
        flags=re.S,
    )
    h = rewrite_internal_links(h)

    robots = "max-image-preview:large" if LIVE else "noindex, nofollow"
    h, n = re.subn(r"<meta name='robots' content='[^']*' />", f"<meta name='robots' content='{robots}' />", h)
    if n != 1:
        raise SystemExit("robots meta not found")

    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(h)

    leftovers = sorted(set(m.group(0) for m in URL_RE.finditer(h) if is_asset(normalize(m.group(0)))))
    print(f"assets: {len(downloaded)}  base: {BASE_URL}")
    print("leftover asset urls:", leftovers or "none")


if __name__ == "__main__":
    main()
