#!/usr/bin/env python3
"""Writes the site at https://flatpak.digitalku.com from what is published.

    scripts/site.py           write site/index.html, site/apps/<slug>/index.html,
                              site/sitemap.xml and site/robots.txt
    scripts/site.py --check   write nothing; fail if any of them is out of date

An application gets a page once it is in the repository in public/: its name,
summary, description, screenshots, categories, licence and release notes come
from the AppStream data its metainfo was composed into, its version and sizes
from the commit, its permissions from its metadata. site-src/<app-id>.toml adds
what the repository cannot say (site-src/README.md). Nothing here signs or
uploads anything; upload.sh sends site/ as it is.
"""

import argparse
import base64
import datetime
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tomllib
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
SRC = ROOT / "site-src"
APPS = ROOT / "apps"
REPO = ROOT / "public" / "repo"

GENERATED = ("<!-- Written by scripts/site.py from site-src/ and the published "
             "repository. Edit those, not this file. -->")


def die(msg):
    print(f"site.py: {msg}", file=sys.stderr)
    sys.exit(1)


def read_conf(path):
    """KEY=value lines of a shell file, quotes and trailing comments removed."""
    out = {}
    for line in path.read_text().splitlines():
        m = re.match(r'^([A-Z_]+)=("([^"]*)"|(\S*))', line)
        if m:
            out[m.group(1)] = m.group(3) if m.group(3) is not None else m.group(4)
    return out


CONF = read_conf(ROOT / "remote.conf")
# The real address, never DKF_BASE_URL: these pages are for search engines.
BASE = CONF["BASE_URL"].rstrip("/")
REMOTE = CONF["REMOTE_NAME"]


# --- The repository --------------------------------------------------------

def ostree(*args):
    if shutil.which("ostree"):
        cmd = ["ostree"]
    else:
        cmd = ["flatpak", "run", "--command=ostree", "org.flatpak.Builder"]
    try:
        return subprocess.run(cmd + [f"--repo={REPO}", *args], check=True,
                              capture_output=True, text=True).stdout
    except FileNotFoundError:
        die("neither ostree nor flatpak is installed")
    except subprocess.CalledProcessError as e:
        die(f"ostree {' '.join(args)} failed: {e.stderr.strip()}")


def commit_size(ref, key):
    out = ostree("show", f"--print-metadata-key={key}", ref).strip()
    m = re.match(r"(?:uint64 )?(\d+)", out)
    return int(m.group(1)) if m else None


def parse_metadata(text):
    """The keyfile Flatpak writes as an application's metadata."""
    sections, cur = {}, None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            cur = sections.setdefault(line[1:-1], {})
        elif cur is not None and "=" in line:
            k, v = line.split("=", 1)
            cur[k] = v
    return sections


# --- Text ------------------------------------------------------------------

def esc(s):
    return html.escape(s or "", quote=True)


def squash(s):
    return re.sub(r"\s+", " ", s or "")


def plain(el):
    return squash("".join(el.itertext())).strip()


def inline(el):
    """An AppStream <p> or <li>: text, with <em> and <code> kept."""
    out = [esc(squash(el.text))]
    for child in el:
        tag = child.tag if child.tag in ("em", "code") else None
        inner = inline(child)
        out.append(f"<{tag}>{inner}</{tag}>" if tag else inner)
        out.append(esc(squash(child.tail)))
    return "".join(out).strip()


def blocks(desc):
    """An AppStream <description> as HTML."""
    out = []
    if desc is None:
        return ""
    for child in desc:
        if child.tag == "p":
            out.append(f"<p>{inline(child)}</p>")
        elif child.tag in ("ul", "ol"):
            items = "".join(f"<li>{inline(li)}</li>" for li in child if li.tag == "li")
            out.append(f"<{child.tag}>{items}</{child.tag}>")
    return "\n".join(out)


def ticks(s):
    """Plain text from site-src, with `this` set as code."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(s))


def clip(s, n=158):
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def size(n):
    if n is None:
        return None
    for unit, div in (("GB", 1e9), ("MB", 1e6), ("kB", 1e3)):
        if n >= div:
            return f"{n / div:.1f} {unit}"
    return f"{n} bytes"


def day(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.UTC).date()


def long_date(d):
    return f"{d.day} {d:%B %Y}"


def jsonld(obj):
    text = json.dumps(obj, ensure_ascii=False, indent=1)
    return ('<script type="application/ld+json">\n'
            + text.replace("</", "<\\/") + "\n</script>")


# --- Applications ----------------------------------------------------------

CATEGORY_NAMES = {
    "AudioVideo": "Audio & video", "Development": "Development",
    "Education": "Education", "Game": "Games", "Graphics": "Graphics",
    "Network": "Network", "Office": "Office", "Science": "Science",
    "Settings": "Settings", "System": "System", "Utility": "Utilities",
}
SCHEMA_CATEGORIES = {
    "AudioVideo": "MultimediaApplication", "Development": "DeveloperApplication",
    "Education": "EducationalApplication", "Game": "GameApplication",
    "Graphics": "DesignApplication", "Office": "BusinessApplication",
}

# How a permission reads on the page. None: not listed, because every
# windowed application has it (it stays in the list as Flatpak gives it).
PERMISSIONS = {
    "shared": {"network": "Network", "ipc": None},
    "sockets": {
        "wayland": None, "x11": None, "fallback-x11": None,
        "pulseaudio": "Sound", "ssh-auth": "Your SSH agent",
        "gpg-agent": "Your GPG agent", "pcsc": "Smart cards",
        "cups": "Printing", "session-bus": "The whole session bus",
        "system-bus": "The whole system bus",
    },
    "devices": {
        "dri": None, "shm": None, "all": "All devices", "kvm": "Virtualisation",
        "input": "Input devices", "usb": "USB devices",
    },
    "bus": {
        "org.freedesktop.secrets": "Your keyring",
        "org.freedesktop.FileManager1": "Your file manager",
        "org.kde.StatusNotifierWatcher": "An icon in the top bar",
        "org.freedesktop.Notifications": "Notifications",
    },
}
FOLDERS = {
    "host": "All your files", "host-os": "The system's files",
    "host-etc": "The system's configuration", "home": "Your home folder",
    "xdg-desktop": "Your Desktop folder", "xdg-documents": "Your Documents folder",
    "xdg-download": "Your Downloads folder", "xdg-music": "Your Music folder",
    "xdg-pictures": "Your Pictures folder", "xdg-videos": "Your Videos folder",
    "/run/media": "Removable drives",
}


def permissions(meta, why):
    """[(label, detail-html, why)] for the page, and the raw Context."""
    ctx = meta.get("Context", {})
    items = []
    for section in ("shared", "sockets", "devices"):
        for tok in filter(None, ctx.get(section, "").split(";")):
            label = PERMISSIONS[section].get(tok, f"<code>{esc(tok)}</code>")
            if label is not None:
                items.append((label, why.get(f"{section}:{tok}")))
    for tok in filter(None, ctx.get("filesystems", "").split(";")):
        path, _, mode = tok.partition(":")
        if path.startswith("!"):
            continue
        label = esc(FOLDERS[path]) if path in FOLDERS else f"<code>{esc(path)}</code>"
        if mode == "ro":
            label += ", read only"
        items.append((label, why.get(f"filesystems:{tok}")))
    for name, policy in meta.get("Session Bus Policy", {}).items():
        if policy in ("talk", "own"):
            label = PERMISSIONS["bus"].get(name, f"<code>{esc(name)}</code>")
            items.append((label, why.get(f"bus:{name}")))
    raw = []
    for section in ("Context", "Session Bus Policy", "System Bus Policy"):
        if meta.get(section):
            raw.append(f"[{section}]")
            raw += [f"{k}={v}" for k, v in meta[section].items()]
    return items, "\n".join(raw)


class App:
    pass


def load_apps():
    if not (REPO / "config").is_file():
        die(f"{REPO} is not a repository; run scripts/pull.sh")
    tree = ET.fromstring(ostree("cat", f"appstream2/x86_64", "/appstream.xml"))
    components = {c.findtext("id"): c for c in tree.iter("component")}

    apps = []
    for conf_path in sorted(APPS.glob("*.conf")):
        app_id = conf_path.stem
        comp = components.get(app_id)
        if comp is None:
            print(f"site.py: {app_id} is not published yet; it gets no page",
                  file=sys.stderr)
            continue
        extra_path = SRC / f"{app_id}.toml"
        extra = tomllib.loads(extra_path.read_text()) if extra_path.exists() else {}
        conf = read_conf(conf_path)

        a = App()
        a.id = app_id
        a.slug = extra.get("slug", app_id.rsplit(".", 1)[-1])
        a.order = extra.get("order", 1000)
        a.name = comp.findtext("name")
        a.summary = squash(comp.findtext("summary")).strip()
        a.card = extra.get("card", a.summary)
        a.grid_icon = extra.get("grid_icon", False)
        a.license = comp.findtext("project_license")
        a.description = blocks(comp.find("description"))
        first_p = comp.find("description/p")
        a.first_paragraph = plain(first_p) if first_p is not None else a.summary
        a.notes = extra.get("notes", [])
        a.keywords = [plain(k) for k in comp.iter("keyword")]

        cats = [c.text for c in comp.iter("category")]
        main_cat = next((c for c in cats if c in CATEGORY_NAMES), None)
        a.category = CATEGORY_NAMES.get(main_cat)
        a.schema_category = extra.get("schema_category",
                                      SCHEMA_CATEGORIES.get(main_cat, "UtilitiesApplication"))

        urls = {u.get("type"): u.text for u in comp.iter("url")}
        urls["homepage"] = conf.get("APP_HOMEPAGE") or urls.get("homepage")
        a.links = [(kind, urls[kind]) for kind in
                   extra.get("links", ["homepage", "vcs-browser", "bugtracker"])
                   if urls.get(kind)]
        a.homepage = urls["homepage"]

        a.brand = {c.get("scheme_preference", "light"): c.text
                   for c in comp.iter("color") if c.get("type") == "primary"}

        a.screenshots = []
        for shot in comp.iter("screenshot"):
            img = shot.find("image[@type='source']")
            if img is None:
                continue
            url = img.text.strip()
            local = SITE / "screenshots" / app_id / url.rsplit("/", 1)[-1]
            if url.startswith(BASE + "/"):
                src = url[len(BASE):]
            elif local.exists():
                src = "/" + local.relative_to(SITE).as_posix()
            else:
                src = url
            a.screenshots.append({
                "src": src, "abs": BASE + src if src.startswith("/") else src,
                "width": img.get("width"), "height": img.get("height"),
                "caption": plain(shot.find("caption")) if shot.find("caption") is not None else "",
            })

        a.releases = []
        for rel in comp.iter("release"):
            ts = rel.get("timestamp")
            d = (day(int(ts)) if ts else
                 datetime.date.fromisoformat(rel.get("date")[:10]) if rel.get("date") else None)
            a.releases.append({"version": rel.get("version"), "date": d,
                               "notes": blocks(rel.find("description"))})
        a.version = a.releases[0]["version"] if a.releases else None
        a.updated = a.releases[0]["date"] if a.releases else None

        bundle = comp.findtext("bundle") or f"app/{app_id}/x86_64/stable"
        a.ref = bundle.strip()
        a.runtime = (comp.find("bundle").get("runtime") or "").replace("/x86_64/", " ")
        a.download = commit_size(a.ref, "xa.download-size")
        a.installed = commit_size(a.ref, "xa.installed-size")
        meta = parse_metadata(ostree("cat", a.ref, "/metadata"))
        a.permissions, a.raw_permissions = permissions(meta, extra.get("why", {}))

        a.path = f"/apps/{a.slug}/"
        a.url = BASE + a.path
        a.ref_file = f"/{app_id}.flatpakref"
        a.install = f"flatpak install {BASE}{a.ref_file}"
        apps.append(a)

    apps.sort(key=lambda a: (a.order, a.name.lower()))
    if not apps:
        die("no application in apps/ is published")
    slugs = [a.slug for a in apps]
    if len(set(slugs)) != len(slugs):
        die(f"two applications share a slug: {slugs}")
    return apps


# --- Pages -----------------------------------------------------------------

CSS = """
  :root {
    --navy: #05396b; --teal: #379583;
    --bg: #f6f8fa; --surface: #ffffff; --border: #dde3ea;
    --text: #0f1d2b; --muted: #556372;
    --accent: var(--navy); --accent-text: #ffffff;
    --code-bg: #eef2f6; --link: #0b5a9e;
    --font-ui: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", sans-serif;
    --font-mono: ui-monospace, "JetBrains Mono", "SF Mono", Menlo, Consolas, monospace;
    color-scheme: light dark;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --bg: #0c141d; --surface: #121d29; --border: #22303f;
      --text: #e6edf5; --muted: #9aa8b7;
      --accent: #379583; --accent-text: #ffffff;
      --code-bg: #0a1018; --link: #6cc5bc;
    }
  }
  * { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body { margin: 0; background: var(--bg); color: var(--text); font: 16px/1.6 var(--font-ui); }
  a { color: var(--link); }
  .wrap { max-width: 920px; margin: 0 auto; padding: 0 16px; }

  .top { display: flex; align-items: center; justify-content: space-between; gap: 16px;
         padding-top: 28px; padding-bottom: 8px; }
  .top nav { font-size: 15px; }
  .top nav a { color: var(--muted); text-decoration: none; margin-left: 18px; }
  .top nav a:hover { color: var(--text); }
  @media (max-width: 560px) {
    .top { flex-wrap: wrap; padding-top: 20px; }
    .top nav a { margin: 0 16px 0 0; }
  }
  .logo { display: block; height: 40px; width: auto; }
  .logo-dark { display: none; }
  @media (prefers-color-scheme: dark) {
    .logo-light { display: none; }
    .logo-dark { display: block; }
  }

  h1 { margin: 0 0 8px; font-size: clamp(30px, 5vw, 42px); line-height: 1.15; letter-spacing: -0.01em; }
  h2 { font-size: 21px; margin: 0 0 12px; line-height: 1.3; }
  h3 { font-size: 17px; margin: 0; }
  p { margin: 0 0 12px; }
  ul, ol { margin: 0 0 12px; padding-left: 22px; }
  li { margin-bottom: 6px; }
  code { font: 0.9em var(--font-mono); background: var(--code-bg); padding: 1px 5px; border-radius: 4px; }
  section { margin-top: 48px; }
  .lede { margin: 0; color: var(--muted); font-size: 19px; max-width: 36em; }
  .note { color: var(--muted); font-size: 15px; }
  .intro { padding: 36px 0 8px; }

  .card { background: var(--surface); border: 1px solid var(--border); border-radius: 14px; padding: 20px; }

  .grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); }
  .tile { display: flex; flex-direction: column; gap: 12px; }
  .tile header { display: flex; gap: 14px; align-items: center; }
  .tile header img { width: 56px; height: 56px; flex: none; }
  .tile h3 { font-size: 19px; }
  .tile h3 a { color: inherit; text-decoration: none; }
  .tile h3 a::after { content: ""; position: absolute; inset: 0; }
  .tile { position: relative; }
  .tile .meta { color: var(--muted); font-size: 14px; }
  .tile p { margin: 0; color: var(--muted); flex: 1; }
  .tile .actions { position: relative; z-index: 1; }
  .tile:hover { border-color: var(--teal); }

  img.grid-icon { transform: scale(1.185); }

  .actions { display: flex; flex-wrap: wrap; gap: 10px 16px; align-items: center; }
  .button { display: inline-block; padding: 9px 18px; border-radius: 8px; background: var(--accent);
            color: var(--accent-text); font-weight: 600; text-decoration: none; }
  .button:hover { filter: brightness(1.12); }
  .button:focus-visible, .copy:focus-visible, a:focus-visible { outline: 2px solid var(--teal); outline-offset: 2px; }

  .command { display: flex; align-items: stretch; margin: 14px 0 0; border: 1px solid var(--border);
             border-radius: 8px; background: var(--code-bg); overflow: hidden; }
  .command code { flex: 1; min-width: 0; padding: 10px 12px; background: none; border-radius: 0;
                  font: 13.5px/1.5 var(--font-mono); white-space: pre-wrap; overflow-wrap: anywhere; }
  .copy { flex: none; border: 0; border-left: 1px solid var(--border); background: transparent;
          color: var(--muted); font: 600 13px var(--font-ui); padding: 0 14px; cursor: pointer; }
  .copy:hover { color: var(--text); }

  .steps li { margin-bottom: 8px; }

  .crumbs { font-size: 14px; color: var(--muted); margin: 24px 0 0; }
  .crumbs a { color: var(--muted); }
  .hero { margin-top: 12px; padding: 28px; border-radius: 18px; border: 1px solid var(--border);
          background: var(--brand-light, var(--surface));
          display: grid; grid-template-columns: 104px 1fr; gap: 8px 24px; align-items: center; }
  @media (prefers-color-scheme: dark) { .hero { background: var(--brand-dark, var(--surface)); } }
  .hero > img { width: 104px; height: 104px; }
  .hero h1 { margin: 0 0 4px; }
  .hero .lede { color: var(--text); opacity: 0.82; margin-bottom: 16px; }
  .hero .wide { grid-column: 1 / -1; }
  .hero .command { background: var(--surface); }
  @media (max-width: 560px) {
    .hero { grid-template-columns: 1fr; padding: 22px; }
    .hero > img { width: 80px; height: 80px; }
  }

  .shots { display: flex; gap: 14px; overflow-x: auto; scroll-snap-type: x mandatory;
           padding-bottom: 10px; margin: 0; }
  .shots figure { margin: 0; flex: none; scroll-snap-align: start; max-width: 88%; }
  .shots img { display: block; height: 340px; width: auto; max-width: 100%; object-fit: contain;
               border-radius: 10px; border: 1px solid var(--border); background: var(--surface); }
  .shots figcaption { font-size: 14px; color: var(--muted); margin-top: 6px; max-width: 46em; }
  @media (max-width: 560px) { .shots img { height: 220px; } }

  .cols { display: grid; grid-template-columns: 1fr 260px; gap: 40px; align-items: start; margin-top: 48px; }
  .cols > div > section:first-child { margin-top: 0; }
  @media (max-width: 760px) { .cols { grid-template-columns: 1fr; } }
  aside { margin-top: 0; }
  aside .card { padding: 18px; }
  dl.facts { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 6px 14px; font-size: 15px; }
  dl.facts dt { color: var(--muted); }
  dl.facts dd { margin: 0; overflow-wrap: anywhere; }
  aside ul { list-style: none; padding: 0; margin: 14px 0 0; font-size: 15px; }

  .perms { list-style: none; padding: 0; }
  .perms li { padding: 10px 0; border-top: 1px solid var(--border); margin: 0; }
  .perms li:first-child { border-top: 0; padding-top: 0; }
  .perms span { display: block; color: var(--muted); font-size: 15px; }
  details summary { cursor: pointer; color: var(--link); }
  pre { background: var(--code-bg); border-radius: 8px; padding: 12px; overflow-x: auto;
        font: 13px/1.5 var(--font-mono); }

  .release h3 { font-size: 16px; }
  .release h3 time { color: var(--muted); font-weight: 400; margin-left: 6px; }
  .release + .release { margin-top: 18px; }
  .older { margin-top: 18px; }
  .older > summary { margin-bottom: 14px; }

  footer { margin-top: 72px; padding-top: 20px; padding-bottom: 40px; border-top: 1px solid var(--border);
           color: var(--muted); font-size: 14px; }
  footer p { margin: 0 0 6px; }
"""

SCRIPT = """<script>
  for (const button of document.querySelectorAll(".copy")) {
    button.addEventListener("click", async () => {
      const text = button.previousElementSibling.textContent;
      try {
        await navigator.clipboard.writeText(text);
        button.textContent = "Copied";
      } catch {
        button.textContent = "Select it";
      }
      setTimeout(() => { button.textContent = "Copy"; }, 1600);
    });
  }
</script>"""

# Links that leave the site open in a new tab.
OUT = 'target="_blank" rel="noopener"'
DIGITALKU = "https://www.digitalku.com"

ORG = {"@type": "Organization", "@id": DIGITALKU + "/#organization",
       "name": "Digitalku", "url": DIGITALKU,
       "logo": f"{BASE}/digitalku.png"}


def head(*, title, description, path, image, extra=""):
    """image: {"url", "width", "height", "alt"}, a screenshot or the default."""
    url = BASE + path
    return f"""<!doctype html>
<html lang="en">
{GENERATED}
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(url)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#05396b" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0c141d" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Digitalku Linux apps">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(url)}">
<meta property="og:image" content="{esc(image["url"])}">
<meta property="og:image:width" content="{esc(image["width"])}">
<meta property="og:image:height" content="{esc(image["height"])}">
<meta property="og:image:alt" content="{esc(image["alt"])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(image["url"])}">
<meta name="twitter:image:alt" content="{esc(image["alt"])}">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/digitalku.png" type="image/png">
<link rel="apple-touch-icon" href="/digitalku.png">
{extra}
<style>{CSS}</style>
</head>
<body>
<header class="wrap top">
  <a href="/" aria-label="Linux apps from Digitalku, home">
    <img class="logo logo-light" src="/digitalku-logo.svg" alt="Digitalku" width="178" height="40">
    <img class="logo logo-dark" src="/digitalku-logo-dark.svg" alt="" width="178" height="40">
  </a>
  <nav aria-label="Site">
    <a href="/#apps">Apps</a>
    <a href="/#how">How it works</a>
    <a href="{DIGITALKU}" {OUT}>digitalku.com</a>
  </nav>
</header>
"""


def foot():
    return f"""
<footer class="wrap">
  <p>Linux apps from Digitalku, published as a signed Flatpak repository named
    <code>{esc(REMOTE)}</code> at {esc(BASE.split('//', 1)[1])}.</p>
  <p>© Digitalku · <a href="{DIGITALKU}" {OUT}>digitalku.com</a> ·
    <a href="https://flatpak.org/setup/" {OUT}>Setting up Flatpak</a></p>
</footer>

{SCRIPT}
</body>
</html>
"""


def icon(a, size_px, cls=""):
    classes = " ".join(filter(None, [cls, "grid-icon" if a.grid_icon else ""]))
    attr = f' class="{classes}"' if classes else ""
    return (f'<img{attr} src="/icons/{esc(a.id)}.svg" alt="" '
            f'width="{size_px}" height="{size_px}">')


def command(text):
    return (f'<div class="command"><code>{esc(text)}</code>'
            f'<button class="copy" type="button">Copy</button></div>')


def tile(a, heading="h3"):
    meta = " · ".join(filter(None, [a.category, f"version {a.version}" if a.version else None]))
    return f"""<article class="card tile">
      <header>
        {icon(a, 56)}
        <div>
          <{heading}><a href="{a.path}">{esc(a.name)}</a></{heading}>
          <div class="meta">{esc(meta)}</div>
        </div>
      </header>
      <p>{esc(a.card)}</p>
      <div class="actions">
        <a class="button" href="{a.ref_file}">Install</a>
        <a href="{a.path}" aria-label="More about {esc(a.name)}">Details</a>
      </div>
    </article>"""


def software_ld(a):
    obj = {
        "@type": "SoftwareApplication",
        "@id": a.url + "#app",
        "name": a.name,
        "description": a.first_paragraph,
        "url": a.url,
        "applicationCategory": a.schema_category,
        "operatingSystem": "Linux",
        "image": f"{BASE}/icons/{a.id}.png",
        "downloadUrl": BASE + a.ref_file,
        "installUrl": BASE + a.ref_file,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "publisher": {"@id": ORG["@id"]},
        "author": {"@id": ORG["@id"]},
    }
    if a.version:
        obj["softwareVersion"] = a.version
    if a.updated:
        obj["dateModified"] = a.updated.isoformat()
    if a.releases and a.releases[-1]["date"]:
        obj["datePublished"] = a.releases[-1]["date"].isoformat()
    if a.installed:
        obj["fileSize"] = size(a.installed)
    if a.license:
        obj["license"] = "https://spdx.org/licenses/" + a.license.replace("+", "-or-later") + ".html"
    if a.screenshots:
        obj["screenshot"] = [s["abs"] for s in a.screenshots]
    if a.keywords:
        obj["keywords"] = ", ".join(a.keywords)
    if a.homepage and not a.homepage.startswith(BASE):
        obj["sameAs"] = a.homepage
    return obj


def home_page(apps):
    names = [a.name for a in apps]
    listed = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    title = "Linux apps from Digitalku · Flatpak"
    description = clip(f"Linux apps from Digitalku: {listed}. Install them with Flatpak "
                       "on Ubuntu, Fedora, Debian and other distributions.")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/",
         "name": "Linux apps from Digitalku", "publisher": {"@id": ORG["@id"]},
         "inLanguage": "en"},
        ORG,
        {"@type": "ItemList", "name": "Linux apps from Digitalku",
         "itemListElement": [{"@type": "ListItem", "position": i + 1,
                              "url": a.url, "name": a.name}
                             for i, a in enumerate(apps)]},
    ]}
    tiles = "\n    ".join(tile(a, "h3") for a in apps)
    return head(title=title, description=description, path="/",
                image=DEFAULT_IMAGE, extra=jsonld(ld)) + f"""
<main class="wrap">
  <div class="intro">
    <h1>Linux apps from Digitalku</h1>
    <p class="lede">Desktop applications made by Digitalku for Linux. Install them
      with Flatpak on Ubuntu, Fedora, Debian, Linux Mint and most other
      distributions, and they update with the rest of your software.</p>
  </div>

  <section aria-labelledby="apps">
    <h2 id="apps">Apps</h2>
    <div class="grid">
    {tiles}
    </div>
  </section>

  <section aria-labelledby="how">
    <h2 id="how">How it works</h2>
    <ol class="steps">
      <li><strong>Install</strong> opens the app in GNOME Software, KDE Discover or
        another software centre. Each app's page has the same as a command for a
        terminal.</li>
      <li>The first install also adds this repository, named
        <code>{esc(REMOTE)}</code>, and Flathub, where the runtimes come from, if it
        is not there already.</li>
      <li>Updates then arrive with your other updates, or through
        <code>flatpak update</code>.</li>
    </ol>
    <p class="note">Everything here is signed. The key comes with the repository
      file, so Flatpak refuses anything it did not sign. The apps themselves never
      contact this server: Flatpak checks for updates, not the app. No Flatpak yet?
      <a href="https://flatpak.org/setup/" {OUT}>Set it up for your distribution</a> first.</p>
  </section>

  <section aria-labelledby="add">
    <h2 id="add">Adding the repository alone</h2>
    <p>To browse these apps in your software centre before installing one, add the
      repository by itself:</p>
    <div class="actions"><a class="button" href="/{esc(REMOTE)}.flatpakrepo">Add the repository</a></div>
    {command(f"flatpak remote-add --if-not-exists {REMOTE} {BASE}/{REMOTE}.flatpakrepo")}
  </section>
</main>
""" + foot()


LINK_LABELS = {"homepage": "Homepage", "vcs-browser": "Source code",
               "bugtracker": "Report a problem", "help": "Help"}


def app_page(a, apps):
    # Search engines show about 60 characters of a title and 160 of a
    # description: the longest that fits, and Linux in both.
    title = next(t for t in (f"{a.name} for Linux · {a.summary} | Digitalku",
                             f"{a.name} for Linux · {a.summary}",
                             f"{a.name} for Linux | Digitalku") if len(t) <= 70)
    description = a.first_paragraph
    if not description.endswith((".", "!", "?")):
        description += "."
    if a.name not in description:
        description = f"{a.name} for Linux: {description}"
    if len(description) + 34 <= 160:
        description += " Install it on Linux with Flatpak."
    description = clip(description)
    shot = a.screenshots[0] if a.screenshots else None
    # The first screenshot, when it has one and its size is known.
    if shot and shot["width"] and shot["height"]:
        image = {"url": shot["abs"], "width": shot["width"], "height": shot["height"],
                 "alt": shot["caption"] or a.name}
    else:
        image = DEFAULT_IMAGE
    extra = []
    ld = {"@context": "https://schema.org", "@graph": [
        software_ld(a), ORG,
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Linux apps", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": a.name, "item": a.url}]},
    ]}
    extra.append(jsonld(ld))

    style = ""
    if a.brand:
        parts = []
        if a.brand.get("light"):
            parts.append(f"--brand-light: {a.brand['light']}")
        if a.brand.get("dark"):
            parts.append(f"--brand-dark: {a.brand['dark']}")
        style = f' style="{esc("; ".join(parts))}"'

    homepage = ""
    if a.homepage:
        shown = re.sub(r"^https?://(www\.)?", "", a.homepage).rstrip("/")
        homepage = f'<a href="{esc(a.homepage)}">{esc(shown)}</a>'

    out = [head(title=title, description=description, path=a.path, image=image,
                extra="\n".join(extra))]
    out.append(f"""
<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Linux apps</a> / {esc(a.name)}</nav>

  <div class="hero"{style}>
    {icon(a, 104)}
    <div>
      <h1>{esc(a.name)}</h1>
      <p class="lede">{esc(a.summary)}</p>
      <div class="actions">
        <a class="button" href="{a.ref_file}">Install</a>
        {homepage}
      </div>
    </div>
    <div class="wide">
      {command(a.install)}
    </div>
  </div>
""")

    if a.screenshots:
        figs = []
        for i, s in enumerate(a.screenshots):
            lazy = "" if i == 0 else ' loading="lazy"'
            dims = (f' width="{esc(s["width"])}" height="{esc(s["height"])}"'
                    if s["width"] and s["height"] else "")
            figs.append(f"""<figure>
      <a href="{esc(s["src"])}"><img src="{esc(s["src"])}" alt="{esc(s["caption"] or a.name)}"{dims}{lazy}></a>
      <figcaption>{esc(s["caption"])}</figcaption>
    </figure>""")
        out.append(f"""
  <section aria-labelledby="screenshots">
    <h2 id="screenshots">Screenshots</h2>
    <div class="shots">
    {chr(10).join("    " + f for f in figs).strip()}
    </div>
  </section>
""")

    body = [f"""<section aria-labelledby="about">
      <h2 id="about">About {esc(a.name)}</h2>
      {a.description}
    </section>"""]

    if a.notes:
        paras = "\n      ".join(f"<p>{ticks(n)}</p>" for n in a.notes)
        body.append(f"""<section aria-labelledby="before">
      <h2 id="before">Before you install</h2>
      {paras}
    </section>""")

    if a.permissions:
        items = "\n        ".join(
            f"<li><strong>{label}</strong>" + (f"<span>{esc(why)}</span>" if why else "") + "</li>"
            for label, why in a.permissions)
        perms = f'<ul class="perms">\n        {items}\n      </ul>'
    else:
        perms = "<p>Nothing beyond drawing its own window.</p>"
    body.append(f"""<section aria-labelledby="permissions">
      <h2 id="permissions">What it can reach</h2>
      <p class="note">{esc(a.name)} runs in Flatpak's sandbox and sees only what it is
        given here.</p>
      {perms}
      <details>
        <summary>As Flatpak lists them</summary>
        <pre>{esc(a.raw_permissions)}</pre>
      </details>
    </section>""")

    if a.releases:
        def rel(r):
            when = (f' <time datetime="{r["date"].isoformat()}">{esc(long_date(r["date"]))}</time>'
                    if r["date"] else "")
            return f"""<div class="release">
        <h3>{esc(a.name)} {esc(r["version"])}{when}</h3>
        {r["notes"]}
      </div>"""
        latest, older = a.releases[0], a.releases[1:]
        older_html = ""
        if older:
            older_html = f"""
      <details class="older">
        <summary>Earlier releases</summary>
        {"".join(rel(r) for r in older)}
      </details>"""
        body.append(f"""<section aria-labelledby="new">
      <h2 id="new">What's new</h2>
      {rel(latest)}{older_html}
    </section>""")

    facts = [("Version", a.version),
             ("Updated", long_date(a.updated) if a.updated else None),
             ("Download", size(a.download)),
             ("Installed", size(a.installed)),
             ("Category", a.category),
             ("Licence", a.license),
             ("Runtime", a.runtime),
             ("App ID", a.id)]
    dl = "\n        ".join(f"<dt>{k}</dt><dd>{esc(v)}</dd>" for k, v in facts if v)
    links = "\n        ".join(f'<li><a href="{esc(u)}">{LINK_LABELS.get(k, k)}</a></li>'
                              for k, u in a.links)

    out.append(f"""
  <div class="cols">
    <div>
    {chr(10).join("    " + b for b in body).strip()}
    </div>
    <aside class="card" aria-label="Details">
      <dl class="facts">
        {dl}
      </dl>
      <ul>
        {links}
      </ul>
    </aside>
  </div>
""")

    others = [o for o in apps if o is not a]
    if others:
        tiles = "\n    ".join(tile(o, "h3") for o in others)
        out.append(f"""
  <section aria-labelledby="more">
    <h2 id="more">More Linux apps from Digitalku</h2>
    <div class="grid">
    {tiles}
    </div>
  </section>
""")
    out.append("</main>\n")
    out.append(foot())
    return "".join(out)


def sitemap(apps):
    dates = [a.updated for a in apps if a.updated]
    rows = [(BASE + "/", max(dates) if dates else None)]
    rows += [(a.url, a.updated) for a in apps]
    body = "".join(
        f"  <url>\n    <loc>{esc(u)}</loc>\n" +
        (f"    <lastmod>{d.isoformat()}</lastmod>\n" if d else "") + "  </url>\n"
        for u, d in rows)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + body + "</urlset>\n")


def robots():
    return ("# Written by scripts/site.py.\n"
            "User-agent: *\n"
            "Disallow: /repo/\n"
            "\n"
            f"Sitemap: {BASE}/sitemap.xml\n")


# --- The default picture for sharing ---------------------------------------

DEFAULT_PNG = "og-default.png"
DEFAULT_IMAGE = {"url": f"{BASE}/{DEFAULT_PNG}", "width": "1200", "height": "630",
                 "alt": "Linux apps from Digitalku"}


def data_uri(path):
    return "data:image/svg+xml;base64," + base64.b64encode(path.read_bytes()).decode()


def default_svg():
    """1200x630, the size Open Graph and X show in full. The site's name and
    nothing that changes with the applications, so it stays right for any
    page that has no screenshot of its own."""
    host = BASE.split("//", 1)[1]
    font = "Noto Sans, Cantarell, sans-serif"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#05396b"/>
      <stop offset="1" stop-color="#0c141d"/>
    </linearGradient>
    <radialGradient id="glow" cx="1050" cy="90" r="520" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#379583" stop-opacity="0.45"/>
      <stop offset="1" stop-color="#379583" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect width="1200" height="630" fill="url(#bg)"/>
  <rect width="1200" height="630" fill="url(#glow)"/>
  <image x="80" y="96" width="267" height="60" href="{data_uri(SITE / "digitalku-logo-dark.svg")}"/>
  <text x="80" y="330" font-family="{font}" font-size="76" font-weight="700" fill="#ffffff">Linux apps from Digitalku</text>
  <text x="80" y="402" font-family="{font}" font-size="34" fill="#c9d6e3">Install with Flatpak on Ubuntu, Fedora, Debian and more</text>
  <text x="80" y="548" font-family="{font}" font-size="30" font-weight="600" fill="#6cc5bc">{esc(host)}</text>
</svg>
"""


def png_text(path, key):
    """A tEXt value of a PNG, read without any image library."""
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return None
    pos = 8
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos:pos + 4], "big")
        kind = data[pos + 4:pos + 8]
        if kind == b"tEXt":
            k, _, v = data[pos + 8:pos + 8 + length].partition(b"\0")
            if k.decode("latin-1") == key:
                return v.decode("latin-1")
        if kind == b"IEND":
            break
        pos += 12 + length
    return None


def render_png(svg, path, digest):
    """The SVG drawn by librsvg, through GdkPixbuf, with the digest of the SVG
    kept in the PNG: --check compares that, not pixels, which depend on fonts."""
    try:
        import gi
        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import GdkPixbuf
    except (ImportError, ValueError):
        die("drawing the default picture needs python3-gi and gir1.2-gdkpixbuf-2.0")
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.write(svg.encode())
    loader.close()
    loader.get_pixbuf().savev(str(path), "png", ["tEXt::svg-sha256"], [digest])


def build():
    apps = load_apps()
    files = {"index.html": home_page(apps), "sitemap.xml": sitemap(apps),
             "robots.txt": robots()}
    for a in apps:
        files[f"apps/{a.slug}/index.html"] = app_page(a, apps)
    return files, default_svg()


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--check", action="store_true",
                   help="write nothing; fail if site/ is not what would be written")
    args = p.parse_args()

    files, svg = build()
    stale = [path for path, text in files.items()
             if not (SITE / path).exists() or (SITE / path).read_text() != text]
    digest = hashlib.sha256(svg.encode()).hexdigest()
    if png_text(SITE / DEFAULT_PNG, "svg-sha256") != digest:
        stale.append(DEFAULT_PNG)
    if args.check:
        if stale:
            die("site/ is out of date (" + ", ".join(stale) + "); run scripts/site.py")
        print("site/ is up to date")
        return
    for path in stale:
        (SITE / path).parent.mkdir(parents=True, exist_ok=True)
        if path == DEFAULT_PNG:
            render_png(svg, SITE / path, digest)
        else:
            (SITE / path).write_text(files[path])
        print(f"wrote site/{path}")
    if not stale:
        print("site/ is up to date")


if __name__ == "__main__":
    main()
