# site-src

What `scripts/site.py` needs to write the site that the published repository
cannot tell it. One file per application, `<app-id>.toml`, next to its
`apps/<app-id>.conf`.

Everything else on an application's page comes from the repository in
`public/`: name, summary, description, screenshots, categories, licence and
release notes from the AppStream data its metainfo was composed into; version
and sizes from the commit; permissions from its `metadata`. Change those in the
application's own metainfo and they follow at its next release.

```toml
order = 10            # place on the front page, lowest first
slug = "roost"        # the page is /apps/<slug>/; never change it once published
card = "..."          # the sentence on the front page's card; default: the summary
grid_icon = true      # the icon is drawn on GNOME's 128px grid (README §6)
schema_category = "UtilitiesApplication"   # schema.org applicationCategory
links = ["homepage", "vcs-browser", "bugtracker"]   # which URLs to show, in order

# Paragraphs shown under "Before you install".
notes = ["..."]

# Why the application asks for a permission, keyed as the page lists it:
# shared:network, sockets:pulseaudio, devices:all, filesystems:home,
# bus:org.freedesktop.secrets, ...
[why]
"shared:network" = "..."
```

A screenshot the metainfo names on another host is shown from
`site/screenshots/<app-id>/<file name>` when that file exists, so the page
makes no request to anyone else.
