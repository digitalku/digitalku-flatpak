# Where this stands

Last worked on 2026-12-31. Read this, then README.md. A release follows
RELEASING.md.

## Done

- Publishing: `init.sh`, `publish.sh`, `refs.sh`, with `remote.conf` and
  `apps/com.digitalku.roost.conf`.
- Uploading and pulling: `upload.sh` (ordered, nothing deleted, guarded
  against a test tree) and `pull.sh`.
- The whole cycle, tried locally against moto standing in for R2 (README §5):
  publish, upload, install from the bucket, pull into an empty copy, publish
  again, update.
- `site/`: the landing page and the icons, checked in a browser at desktop
  and phone width, light and dark, and served from the emulated bucket with
  the right content types (README §6).
- The real signing key, made 2026-11-05: `61A0073CA3B4489283A0748371819AAD7FCB1E2F`
  (`keys/README.md`). It signed a test repository from `~/.gnupg`, holding the
  subkey alone, and Flatpak installed Roost from it after verifying against
  `keys/digitalku.asc`, with nothing else trusted.
- Cloudflare, done by the owner on 2026-11-05: the bucket `digitalku-flatpak`
  on `flatpak.digitalku.com`, the `digitalku-r2` profile (renamed
  `digitalku-flatpak-r2` on 2026-11-07), `site/` uploaded,
  the Cache Rule *Flatpak respect origin* (a second `GET` is a `HIT`, the
  site carries `max-age=300`) and the URL Rewrite *flatpak index*
  (`/` answers 200).

- **The first real publish**, 2026-11-05: Roost 0.2.0 (`v0.2.0` in the Roost
  repository) on `app/com.digitalku.roost/x86_64/stable`, 2,948 objects and
  163 MB in the bucket, matching the local tree. An empty installation
  installed it from `https://flatpak.digitalku.com/com.digitalku.roost.flatpakref`
  in 15 s, with `gpg-verify` and `gpg-verify-summary` on. The objects carry
  `immutable` for a year and a second `GET` is a `HIT`; the summary and refs
  are `no-cache`.

- **The second release**, 2026-11-06: Roost 0.2.1 (`v0.2.1`, pushed), a fix
  for thumbnails after an import, built by `build-release.sh` and published
  as stable `ab913f0673c5c036cc7ed904c7b220c6fd1d1a833a8b3d7069f878757b109494`
  (app commit `cec372fe…`) with 93 files uploaded. `remote-info` against the
  live remote says 0.2.1. **The first delta for a real code change is 68,245
  bytes** (`deltas/3f/…-q5/…`, 0.2.0 to 0.2.1) against a 149.9 MB full
  download: the change was a few compiled files and eleven version numbers.
  What Discover shows for it is still to be noted.

- **The third release**, 2026-11-07: Roost 0.2.2 (`v0.2.2`, pushed), a fix
  for the grid's scroll after a preview, published as stable
  `c7b8799b92f35a97ad74e2eac1ef807f138dc0ac515be298aefdcb05baf42f57` (app
  commit `c98380af…`) with 87 files uploaded. A fresh installation reads 0.2.2
  from the live remote once its appstream is fetched; this machine's system
  `remote-info` said 0.2.1 beside the new commit until then, which is the
  appstream cache and not the remote. The delta from 0.2.1 is **155,445
  bytes** (`deltas/q5/…-x7/…`): the renderer bundle and eleven version numbers.

- **The fourth release**, 2026-11-08: Roost 0.2.3 (`v0.2.3`, pushed), which
  gives the sandbox `--socket=pulseaudio`: every earlier release played video
  without sound, its audio service crashing in `libpulse` by way of ALSA.
  Published as stable
  `f262ee200ea69fb5df57acc80943f1fd98a2597ff8b85469a08740333b9b8cf3` (app
  commit `1605d3dc…`). A fresh installation reads 0.2.3 from the live remote,
  with `pulseaudio` in its sockets. The delta from 0.2.2 is **14,313 bytes**
  (`deltas/x7/…-8m/…`): the metadata and eleven version numbers.

- **The fifth release**, 2026-11-17: Roost 0.2.4 (`v0.2.4`, pushed): a view
  for each kind of place, and a dark title bar (`GTK_THEME=Adwaita:dark` in
  the launcher, because the sandbox lacks the desktop's theme). The first
  release from Ubuntu 26.04: `org.flatpak.Builder`, the 26.08 SDK, its node22
  extension and the Electron BaseApp were installed again, the signing subkey
  imported from `~/Documents/Keys/digitalku-gnupg.tar`, and `awscli` from
  apt. Published as stable
  `2af2678af9be16a858cce350b64b74670171c66ebcbbe4845f3586d39c26fd7d` (app
  commit `68b49311…`), 150 files uploaded. A fresh installation reads 0.2.4
  from the live remote once its appstream is fetched. The delta from 0.2.3 is
  **231,509 bytes** (`deltas/8m/…-Kv/…`), larger than the last because
  libvips was built anew rather than taken from the state cache.

- **The sixth release**, 2026-11-22: Roost 0.2.5 (`v0.2.5`, pushed):
  `Delete` inside a folder keeps a file that is in another folder too, a
  folder's delete spares such files, and a *No folder* place. Built with the
  state cache, tried in an isolated installation (0.2.5, no network, the CLI
  inside the sandbox imported and drew three PNGs), and published as stable
  `90f10f52b61c78048b5376c60f0a1c6d0d743e2d66091e69d245eb1efc6060ff` (app
  commit `28961a24…`). A fresh installation installed 0.2.5 from the live
  remote. The delta from 0.2.4 is **262,893 bytes** (`deltas/Kv/…-kP/…`).

- **The seventh release**, 2026-11-23: Roost 0.2.6 (`v0.2.6`, pushed): dragging
  files out works on GNOME (Electron's file-transfer portal switched on), a closed
  Roost no longer leaves its library locked (main waits for the engine, and the
  lock records its process's start time), and only the latest staged copies are
  kept. Tried in an isolated installation (0.2.6, same permissions), published as
  stable `1b1a080f18338b854b6db43c22ee14b6343b9913ef8d8be36bd56bf81f87e013` (app
  commit `81b2c324…`), 109 files in the dry run. A fresh installation installed
  0.2.6 from the live remote. The delta from 0.2.5 is **36,809 bytes**.

- **The eighth release**, 2026-11-23: Roost 0.2.7 (`v0.2.7`, pushed): a lock
  an older build left, holding a pid alone, is taken over when the live process
  behind that pid started after the file was written. 0.2.6 still refused the
  owner's library over such a file. Tried in an isolated installation, published
  as stable `0613603ce99496310b35134d2c3ff1605aa0c9b598300674d67b75d70d1c6c71` (app commit `7b80af9b…`), 88 files in the dry run. A fresh
  installation installed 0.2.7 from the live remote. The delta from 0.2.6 is
  **17,493 bytes**.

- **The ninth release**, 2026-11-23: Roost 0.2.8 (`v0.2.8`, pushed): Markdown
  and plain text shown and edited in the window (CodeMirror 6, saved on leaving),
  a thumbnail of a text file's first lines in a bundled Noto Sans Mono, and Add's
  New file, import and paste landing in the folder on screen. The first release
  with new npm packages since the remote began: 32 entries were added to Roost's
  `generated-sources.json` from its lockfile by hand, `flatpak-node-generator`
  not being installed on Ubuntu, and the offline build took them. Tried in an
  isolated installation (the sandboxed CLI drew a `.md` and a `.txt`), published
  as stable `0c13ad003d64705e6049eeaf1c0788da8276208d361f9f1530aa2af95902ed57`
  (app commit `77b26a43…`), 798 files in the dry run. A fresh installation
  installed 0.2.8 from the live remote. The delta from 0.2.7 is
  **1,201,203 bytes**: the renderer bundle, CodeMirror in it.

- **The tenth release**, 2026-11-25: Roost 0.2.9 (`v0.2.9`, pushed): a file
  saved by another application shows its new contents in the preview and the
  inspector without a restart, its `roost://file/` address now carrying the
  content hash. No new packages. Tried in an isolated installation (0.2.9, the
  new address in the renderer bundle), published as stable
  `a9016bee938201aeb4666df495a29172599345c00c1654e7b4e5d4c1530e1276`
  (app commit `d85b9b6e…`), 101 files in the dry run, nothing deleted. A fresh
  installation reads 0.2.9 from the live remote. The delta from 0.2.8 is
  **24,991 bytes**.

- **The eleventh release**, 2026-11-25: Roost 0.2.10 (`v0.2.10`, pushed): *Copy
  this frame* in the menu over a video open in the preview, the frame drawn from
  the `<video>` by the window and put on the clipboard as a PNG. No new packages.
  Tried in an isolated installation (0.2.10, the row in the renderer bundle),
  published as stable
  `978081699c88655b727ee1d16eaabdd03bf76c4cd11aa4ade06cb65c84fa1c79`
  (app commit `c0cd3392…`), 100 files in the dry run, nothing deleted. A fresh
  installation reads 0.2.10 from the live remote. The delta from 0.2.9 is
  **32,715 bytes**.

- **The twelfth release**, 2026-11-27: Roost 0.3.0 (`v0.3.0`, pushed): a
  password on a library, which makes it format version 3 so that 0.2 and older
  refuse it, and *Share on this network…*, which this Flatpak cannot use yet
  (no `--share=network`) and says so. No new npm packages; the new workspace
  package `@roost/server` came across with the tree. Tried in an isolated
  installation (0.3.0, the server's `dist/` present, the window up), published as
  stable `d1fdd1c3f826f841e4e5af515ac667a695a1d18cfa7801f164b551a7a746bc6f`
  (app commit `d80601a3…`), 219 objects in the dry run, nothing deleted. A fresh
  installation reads 0.3.0 from the live remote, signature verified. The delta
  from 0.2.10 is **153,891 bytes**.

- **The thirteenth release**, 2026-11-29: Roost 0.4.0 (`v0.4.0`, pushed to
  `roost-electron` on 2026-12-06, never to the public `roost`): a window
  opens a library another Roost shares on the network (ADR-0074), sharing works from this Flatpak at last (`--share=network`), and
  the Flatpak talks to `org.freedesktop.secrets`, so the key a library on
  another computer gives is sealed by the keyring instead of the password
  being asked at every open. No new npm packages. Tried before publishing with
  **two** Flatpak 0.4.0 windows in an isolated installation, one sharing on
  the LAN and one connecting: pairing, pictures, a tag in the journal, and a
  token sealed `v11` (the keyring) once the desktop was named. Published as
  stable `8c2d1b08a9344ea7bb636dec35e97ea6cf291e46ee6cbb0680c51a7c87ffe0fa`
  (app commit `5afdf580…`), 181 files in the dry run, nothing deleted. A fresh
  installation reads 0.4.0 from the live remote. The delta from 0.3.0 is
  **120,115 bytes**.

  **For the next try of a Flatpak window**: `flatpak run --env=XDG_STATE_HOME=…`
  is ignored, so a test window writes into the owner's own
  `~/.var/app/com.digitalku.roost/.local/state/roost/` (recent list, paired
  devices, `remote-client/`). It did on 2026-11-29 and was cleaned by hand;
  back that directory up and restore it around a test. And a shell without
  `XDG_CURRENT_DESKTOP` makes Chromium choose its plain-text store, so name
  the desktop (`XDG_CURRENT_DESKTOP=GNOME`) before judging the keyring.

The owner's own Roost moved to this remote the same day, in the system
installation.

- **The second application**, 2026-12-03: Shotter 0.1.0 (`v0.1.0` in
  `../shotter`, pushed; it moved there from `../../shotter` the same day), screenshots and screen recordings for
  GNOME, in Rust with GTK 4. Listed with `apps/com.digitalku.shotter.conf`,
  its icons under `site/icons/` and a card in `site/index.html`. Built by
  Shotter's `packaging/flatpak/build-release.sh` on `org.gnome.Platform//51`,
  whose runtime already carries gst-launch, ffmpeg and, through
  `codecs-extra`, x264; only wl-copy is built. The GNOME 51 SDK and
  `rust-stable//26.08` were installed for it. Published as stable
  `17fff6d922124b8c2cd14b90da3f40e707a2b01a35cee9c1a446aee39e7629f2` (app
  commit `03f551af…`), 119 files in the dry run, nothing deleted. A fresh
  installation installed 0.1.0 from the live remote in 3 s (4.1 MB),
  signature verified.

  **When `flatpak run` fails with *Can't find source path
  /run/user/1000/doc/by-app/…***, for every app and from any terminal, the
  documents portal has lost its mount: `xdg-document-portal` still runs, but
  `/run/user/1000/doc` is a plain tmpfs directory (`stat -f -c %T` says
  `tmpfs`, not `fuseblk`). `systemctl --user restart
  xdg-document-portal.service` mounts it again. The cause, found the same
  day: a private D-Bus session (`dbus-run-session`) that starts the portals
  while `XDG_RUNTIME_DIR` is still the desktop's. Its own documents portal
  takes over `/run/user/1000/doc` and unmounts it on leaving. Shotter's
  `scripts/headless.sh` did that until its commit `90dc88f`. The Shotter 0.1.0
  release went out around it with `--no-documents-portal` and a wrapper named
  `ostree` first in `PATH` running `flatpak run --no-documents-portal
  --command=ostree org.flatpak.Builder`, which is no longer needed.

- **Shotter 0.2.0**, 2026-12-03 (`v0.2.0`, pushed): History, a week
  of screenshots whose annotations stay editable; the editor saves on
  closing; Copy in the trimmer. Published as stable
  `06440a9417ca36a8e302df027e4b492412c8c8a67396640c24330aa7551e80b0` (app
  commit `d3551d75…`), with a static delta from 0.1.0; 62 files in the dry
  run, nothing deleted. A fresh installation installed 0.2.0 from the live
  remote in 3 s, signature verified. `flatpak remote-info` still said
  `Version: 0.1.0` until `flatpak update --appstream digitalku` fetched the
  new appstream; `remote-ls --updates` then offered 0.2.0.

- **Remotter 0.1.0**, 2026-12-03, the remote's third application
  (`../remotter`, tag `v0.1.0`, pushed with branch `main`): Digitalku's fork of
  Remmina 1.4.41 for customer service, RDP/VNC/SSH, TLS security level 0 by
  default for Windows 7, full connection error reports, History and a
  per-protocol default user. Listed with `apps/com.digitalku.remotter.conf`,
  `site/icons/com.digitalku.remotter.{svg,png}` and a card on the landing
  page. Its manifest (`packaging/flatpak/com.digitalku.remotter.yml`) builds
  FreeRDP 3.34.1, LibVNCServer, libssh, VTE for GTK 3 and the tray indicator
  on the GNOME 51 runtime. Published as stable
  `6fd80c2e375988e07902c8c4a0771a7d3ac45d162c967ce68e4a11a29d47ea67` (app
  commit `1a081766…`); 679 files in the dry run, nothing deleted; 4.5 MB to
  download, 11.1 MB installed. A fresh installation installed 0.1.0 from the
  live remote in 3 s, signature verified.

  Found while testing it in the sandbox, worth knowing for any GTK 3 app:
  the desktop's Yaru-dark theme is missing there and GTK 3 then falls back to
  light Adwaita, dropping the dark variant (Remotter names Adwaita itself and
  reads the colour scheme from the settings portal); and Ubuntu's
  AppIndicator extension searches only the `IconThemePath` an item sends, so
  a sandbox path there gives a "⋯" placeholder.

- **Remotter 0.2.0**, 2026-12-03 (`v0.2.0`, pushed with branch `main`): Quick Connect's Auto protocol (RDP or VNC, found by probing), SSH
  removed entirely (no libssh, no VTE in the manifest any more), a Login tab
  in Preferences, a connection window that grows to the remote screen, and
  error reports that say how far a connection got. Published as stable
  `94d4a14727b561bc0e8012864c559f8a92931125ac7e3e36b36f8332fe54d6cf` (app
  commit `ca1ba267…`), with a static delta from 0.1.0; 84 files in the dry
  run, nothing deleted; 3.8 MB to download, 9.5 MB installed. A fresh
  installation installed 0.2.0 from the live remote in 2 s, signature
  verified. `apps/com.digitalku.remotter.conf` and the landing page card
  say RDP and VNC now.

  Its metainfo is the first here with screenshots on this remote:
  `site/screenshots/com.digitalku.remotter/0.2.0/{main,login,saved}.png`,
  served as `https://flatpak.digitalku.com/screenshots/…`. **Upload them
  before building**: `appstreamcli compose` (inside flatpak-builder)
  downloads every screenshot and silently drops the ones it cannot fetch
  (the hint is `screenshot-download-error`), so a build made before the
  upload ships none. They went up alone first, with `lib.sh`'s `s3 cp`;
  the full `upload.sh` afterwards also sent `site/screenshots/shotter/`,
  which another session had added for Shotter.

- **Shotter 0.3.0**, 2026-12-03 (`v0.3.0`, pushed with branch `main`): several monitors
  (Quick Area on every monitor, Full Screen of the monitor under the
  pointer, a ScreenCast restore token per monitor) and global shortcuts
  through the GlobalShortcuts portal, off until turned on. Published as
  stable `44fe3b23dc870176806d6c8b8af13b5728426386cd2e231e9a4498752ca47152`
  (app commit `8e999bda…`), 65 files in the dry run, nothing deleted; 4.3 MB
  to download. The delta from 0.2.0 is **840,153 bytes**
  (`deltas/Bk/…-RP/…`). A fresh installation installed 0.3.0 from the live
  remote, and its appstream lists the five screenshots in
  `site/screenshots/shotter/`, which had gone up with Remotter 0.2.0's
  upload before this build, so compose kept them.

  Worth knowing for any app here: GNOME 50's GlobalShortcuts portal is
  version 1 (no ConfigureShortcuts; GNOME Settings, under Apps, rebinds
  the keys), and a screenshot without a dialog from an app that is not in
  front fails until the user has allowed it ("Only the focused app is
  allowed to show a system access dialog"). A host build has to register
  its app ID with the portals (`org.freedesktop.host.portal.Registry`) for
  either to be kept under its own name.

- **MonitorDDC 1.6.0**, 2026-12-03, the remote's fourth application
  (`../monitorddc`, commit `8bf3144`, tag `v1.6.0`, pushed with branch
  `main`): Digitalku's fork of Luminance 1.5.1, brightness and
  contrast of external monitors over DDC/CI, built-in display control
  removed. App id `com.digitalku.monitorddc` (lower case like the others,
  chosen by the owner). Listed with `apps/com.digitalku.monitorddc.conf`,
  `site/icons/com.digitalku.monitorddc.{svg,png}` (a full-bleed icon, so no
  `grid-icon` class) and a card on the landing page. Its manifest
  (`packaging/flatpak/com.digitalku.monitorddc.yml`) builds jansson 2.14
  and ddcutil 2.2.5 on the GNOME 51 runtime. Published as stable
  `77f66f4b4197e854a0c9b91c5bf51ffec3bb612377b2f17203a25e9ce89ce6d5` (app
  commit `51f6ada0…`); 162 lines in the dry run, nothing deleted; 1.6 MB
  installed. A fresh installation installed 1.6.0 from the live remote in
  3 s, signature verified, and `-l` listed the owner's monitor from inside
  the sandbox. No screenshots yet: the metainfo dropped Luminance's.

  Worth knowing for this app: the sandbox reaches the monitors through
  `--device=all`, but only once the **host** has the `ddcutil` package (its
  udev rule tags `/dev/i2c-*` for the logged-in user, and it loads
  `i2c-dev`). MonitorDDC checks for an `/dev/i2c-*` it can open and, if
  there is none, shows the install command for the host's distribution,
  read from `/run/host/os-release`. ddcutil 2.2.x does not build with
  `--disable-udev`, and 2.2.7 does not build with `--disable-x11`.

- **Remotter 0.2.1**, 2026-12-04 (`v0.2.1`, pushed with branch `main`): the close
  confirmation has a "Don't ask again" box, and Preferences → General →
  "Ask before closing a connection" turns it back on. Published as stable
  `359e71442a4824fd692f9094433209d92481486b7d31d1f0b0cbd0a4ff3611a0` (app
  commit `43c45036…`), nothing deleted; 3.8 MB to download, 9.5 MB
  installed. The delta from 0.2.0 is **22,541 bytes** (`deltas/lN/…-Q8…`).
  A fresh installation installed 0.2.1 from the live remote, and
  `flatpak remote-info` said 0.2.1 after `flatpak update --appstream
  digitalku`.

- **Remotter 0.2.2**, 2026-12-04 (`v0.2.2`, pushed with branch `main`): History shows
  every entry as soon as a Quick Connect starts (the address field, which
  also filters History, is emptied). Published as stable
  `ccc7d4b1dea430f244c5aea8726a7d14f4cb1a805567bc01909e3897ec280e96` (app
  commit `9d176b5a…`), nothing deleted; 3.8 MB to download, 9.5 MB
  installed. The delta from 0.2.1 is **23,793 bytes** (`deltas/Q8/…-nR…`).

  Signing: GNOME's passphrase prompt covers the screen and is cancelled
  when another window takes the focus, which looks like `Operation
  cancelled`. Copy the passphrase from the password manager first, then
  run the priming line and paste it.

- **Remotter 0.2.3**, 2026-12-04 (`v0.2.3`, pushed with branch `main`): files copy and
  paste over RDP, both ways, and Preferences → General → "Hide the main
  window while connected" (off by default). Published as stable
  `42c04b7f0279e2f38b7c0d14a260888aa5de990d28061477f484e5159337fb60` (app
  commit `35a7a242…`), nothing deleted; 3.9 MB to download, 9.5 MB
  installed. The delta from 0.2.2 is **61,689 bytes** (`deltas/nR/…-Na…`).

- **Termul 0.1.0**, 2026-12-05, the remote's fifth application
  (`../termul`, commit `c67f411`, tag `v0.1.0`, pushed with branch `main`
  to `github.com/digitalku/termul`, the homepage it names). A native SSH client for GNOME in Rust with GTK 4,
  libadwaita and VTE, running OpenSSH's own `ssh` in each tab. Listed with
  `apps/com.digitalku.termul.conf`, `site/icons/com.digitalku.termul.{svg,png}`
  (a full-bleed icon, so no `grid-icon` class) and a card on the landing
  page. Its manifest builds VTE 0.84.3 from the release tarball, which
  bundles fast_float, fmt and simdutf, so the build stays offline; the GNOME
  51 runtime already has OpenSSH 10.6, `ssh-sk-helper` and libfido2.
  Published as stable
  `3619cce6452231a728998ce059b6650241a9dcbf0f798791e0aea5919e148ba9` (app
  commit `1d25f6b4…`); 148 lines in the dry run, nothing deleted. A fresh
  installation installed 0.1.0 from the live remote in 3 s (1.2 MB to
  download, 2.5 MB installed), signature verified.

  Worth knowing for this app: YubiKey FIDO2 keys need `--device=all`
  (`/dev/hidraw*`), and `~/.ssh` is mounted read-only; Termul keeps its own
  known_hosts and keys under `~/.var/app/com.digitalku.termul`. PIV would
  need a PKCS#11 module added to the manifest.

- **Termul 0.2.0**, 2026-12-05 (`../termul`, commit `b761b28`, tag
  `v0.2.0`, pushed with branch `main`): with no default key, connecting asks whether
  to sign in with a password or a key and remembers the answer; terminal
  color schemes with a preview; an optional select to copy and right-click
  to paste (off by default). Published as stable
  `3aa4dc7d405748d0c7d551ed0232ed6c587f45706f6835134a79014e7247809f` (app
  commit `a8ca20fc…`), nothing deleted; 1.2 MB to download, 2.6 MB
  installed. The delta from 0.1.0 is **113,761 bytes** (`deltas/Nh/…-Oq…`).
  `flatpak remote-info` said 0.2.0 after `flatpak update --appstream
  digitalku`.

- **Termul 0.2.1**, 2026-12-06 (`../termul`, commit `1c55b22`, tag
  `v0.2.1`, pushed with branch `main`): when the server refuses the key and asks for a
  password, the banner offers another key at once (ssh stopped with Ctrl+C,
  then reconnected); "connection refused", no answer and unknown names get
  a banner that says so. Published as stable
  `f884a4a1893e9204cc064633b57721fef1c10b910f873bba4e2fcb61e6ace495` (app
  commit `3b3e4a31…`), nothing deleted from the bucket; 1.2 MB to download,
  2.6 MB installed. The delta from 0.2.0 is **90,997 bytes**
  (`deltas/Oq/…-+I…`). `flatpak remote-info` said 0.2.1 after `flatpak
  update --appstream digitalku`.

- **Remotter 0.2.4**, 2026-12-09 (`v0.2.4`, commit `d3737da`, pushed with
  branch `main`): Windows 7 / Server 2008 R2 without the TLS 1.2 update can
  connect. FreeRDP 3.34 (in this Flatpak since 0.1.0) requires TLS 1.2 by
  default; at TLS security level 0 Remotter now lowers the minimum to
  TLS 1.0, and the error report shows the allowed TLS versions. Published as
  stable `eaf3e56a7a178ed3da8648ae2652d5ccc91fb0e31c5f8b66eab56e6a92030497`
  (app commit `a02579ec…`), nothing deleted from the bucket; 3.9 MB to
  download, 9.5 MB installed. The delta from 0.2.3 is **20,653 bytes**
  (`deltas/Na/…-6v…`). `flatpak remote-info` said 0.2.4 after `flatpak
  update --appstream digitalku`.

- **Remotter 0.2.5**, 2026-12-20 (`v0.2.5`, commit `5f7cd86`, pushed with
  branch `main`): the login form of a Quick Connect has "Save to Saved
  connections" (it was a "Save password" switch that could not be turned
  on); once the login succeeds the connection is saved with its user name
  and password. Published as stable
  `5fd16cced7f2b9591b6bf28c531c27b61b21798abe6933723ba1c9ddf23d73bf`
  (app commit `ef220430…`), nothing deleted from the bucket; 3.9 MB to
  download, 9.5 MB installed. The delta from 0.2.4 is **38,357 bytes**
  (`deltas/6v/…-X9…`). `flatpak remote-info` said 0.2.5.

- **The site as Linux apps from Digitalku**, 2026-12-12: a page for each
  application at `/apps/<slug>/` beside the front page, all written by
  `scripts/site.py` from the published AppStream, commit sizes and metadata,
  with `site-src/<app-id>.toml` for the rest (README §6). Search engines get
  titles, descriptions, canonical addresses, Open Graph cards, schema.org
  JSON-LD, `sitemap.xml` and `robots.txt`. `upload.sh` refuses a site older
  than the last publish. A shared link shows the application's first
  screenshot, or `og-default.png` (1200×630, drawn by `site.py`). The
  remote's homepage is `https://www.digitalku.com` now (`remote.conf`,
  `.flatpakrepo` written again). Roost's screenshots are copied into
  `site/screenshots/com.digitalku.roost/`. Checked locally at desktop and
  phone width, light and dark; `upload.sh --dry-run` lists only the new site
  files. Live since 2026-12-12: the URL Rewrite Rule *digitalku flatpak app
  pages* (third, after *digitalku repo index*) serves `/apps/<slug>/`, and
  every page, `sitemap.xml`, `robots.txt` and `og-default.png` answered 200
  with the right type after the upload. `/apps/roost` without the slash is
  a 404, as README §6 says.

- **Catalogger 0.1.0**, 2026-12-12, the remote's sixth application
  (`../../catalogger`, commit `f1a545d`, tag `v0.1.0`). A disk catalog and
  file explorer for GNOME in Rust with GTK 4 and libadwaita; SQLite is
  compiled in, and the GNOME 51 runtime's ffmpeg makes the video
  thumbnails. Listed with `apps/com.digitalku.catalogger.conf`,
  `site/icons/com.digitalku.catalogger.{svg,png}` and
  `site-src/com.digitalku.catalogger.toml` (slug `catalogger`, order 60).
  Published as stable
  `7a53a657d816e2cf9d4d3196895dd0c9bd44413164349444115aedf8404bf82f` (app
  commit `52096ad7…`); 139 files in the dry run, nothing deleted. 3.4 MB to
  download, 7.3 MB installed. `flatpak remote-info digitalku
  com.digitalku.catalogger` read it from the live remote, and its `.flatpakref`
  and `/apps/catalogger/` answered 200.

  Worth knowing for this app: it asks for `--filesystem=host` (a file
  explorer for every disk, and SQLite needs its `-wal`/`-shm` beside the
  catalog), UDisks2 on the system bus for disk UUIDs, and
  `org.freedesktop.Flatpak` with `host-os:ro`/`host-etc:ro` for Open With.
  The GPG priming line ran with `!` in the Claude app's message box this
  time and printed OK, and `publish.sh` signed after it.

- **Catalogger 0.1.1**, 2026-12-12 (`v0.1.1`, commit `fc40e6a`, pushed): a
  fix for a crash in the details pane, and four screenshots
  (`site/screenshots/com.digitalku.catalogger/`, copies of the repository's
  `docs/screenshots`). Published as stable
  `aa1ba51117233f2f5be11eb5433cb0e595e55ced2562157b1daa9d36c739cb72` (app
  commit `45f235d8…`); 112 files uploaded, nothing deleted. The new deltas
  are 64 KB and 4 KB. `remote-info` against the live remote says 0.1.1, and
  the page and its screenshots answer 200.

  **The screenshots must be online before the build.** The metainfo points
  at `raw.githubusercontent.com/…/v0.1.1/…`, and `appstreamcli compose`
  quietly drops every screenshot whose URL fails. The first 0.1.1 build ran
  before the tag was pushed, so its AppStream had none; it was published
  here (never uploaded), then the tag was pushed, the build run again and
  published on top. Push the release tag before `build-release.sh`.

- **Catalogger 0.2.0**, 2026-12-13 (`v0.2.0`, commit `eb01a73`, pushed
  before the build): star ratings, custom thumbnails, folder covers, several
  windows, Clean Up Catalog. Published as stable
  `653d5725e354805a6e75cd9bec18d3c4039352f3b6768eae3e60734026f165f3` (app
  commit `d323520d…`), nothing deleted. 3.8 MB to download, 8.3 MB
  installed; the delta from 0.1.1 is 1.1 MB. A fresh installation's
  `remote-info` reads the new commit from the live remote, and
  `/apps/catalogger/` says 0.2.0. The screenshots are unchanged.

- **Catalogger 0.3.0**, 2026-12-14 (`v0.3.0`, commit `e230756`, pushed
  before the build): Source, merging folders, New File, copy and paste with
  other apps, Import File Properties from Roost. Published as stable
  `de0f008eb90e982cdd7f556c82ce2dc79210535e142a6848ec8e8680d76134e9` (app
  commit `c58b70d9…`), nothing deleted. 3.9 MB to download, 8.6 MB
  installed; the delta from 0.2.0 is 840 KB. A fresh installation's
  `remote-info` reads the new commit from the live remote, and
  `/apps/catalogger/` says 0.3.0. The screenshots are unchanged.

- **TuxPlayer 0.1.0**, 2026-12-14, the remote's seventh application
  (`../tuxplayer`, commit `91a2b43`, tag `v0.1.0`, pushed with branch
  `main` to `github.com/digitalku/tuxplayer`, which its page links as Source
  code). Before that first push its history was rewritten to drop two
  `Co-Authored-By` lines; the tree is unchanged, so the published build
  (subject `v0.1.0`, built from `934b652`) holds the same files.
  A video and music player for GNOME in Rust with GTK 4, libadwaita and
  GStreamer; the GNOME 51 runtime carries playbin and gtk4paintablesink, and
  codecs-extra the H.264 and other codecs, so nothing else is built. The
  interface is in Indonesian, which its metainfo says. Listed with
  `apps/com.digitalku.tuxplayer.conf`, whose homepage is its own page here
  (`/apps/tuxplayer/`) rather than GitHub, as the owner wants for the other
  applications later; `site/icons/com.digitalku.tuxplayer.{svg,png}` and
  `site-src/com.digitalku.tuxplayer.toml` (slug `tuxplayer`, order 70).
  Published as stable
  `6cce28eb3d843874b1b428f5e5be9d9a28cfcf0f59bdb9e4eb8c6eaf62d23fda` (app
  commit `afa8f630…`), nothing deleted. 596.5 kB to download, 1.0 MB
  installed. A fresh installation installed it from the live remote in 1.4 s,
  and its `.flatpakref`, page and icon answered 200. No screenshots yet.

  Worth knowing for this app: it asks for `--filesystem=host:ro` so that the
  subtitles beside a video opened through the portal still load by
  themselves, and owns `org.mpris.MediaPlayer2.tuxplayer` for GNOME's media
  controls. To try a build under Broadway, its socket has to be passed in:
  `--filesystem=xdg-run/broadway6.socket` for display `:5`.

- **Roost 0.5.0**, 2026-12-14 (`../../roost-electron`, tag `v0.5.0`,
  commit `247d2da`): Export folder…, Export file properties… for
  Catalogger, Show them after an import finds duplicates, and a very large
  library opening faster. Published as stable
  `3aa5f210d097fcb65d97760e41aa2d4a2321679628875a226d8171af55c7aad9` at
  10:09 the same day, but neither uploaded nor written down here; it was
  found waiting in `public/` while TuxPlayer 0.1.1 was published, and went
  out with it on the owner's word. 152.3 MB to download, 398.1 MB
  installed; the delta from 0.4.0 is 300 KB. A fresh installation's
  appstream says 0.5.0. The screenshots are unchanged.

  Because the summary covers every application, one upload sends whatever
  is in `public/`. Run the dry-run and look at the refs and deltas it
  lists before saying what an upload will publish.

- **TuxPlayer 0.1.1**, 2026-12-14 (`v0.1.1`, commit `927521d`, pushed
  before the build): an artist name with an ampersand now shows, and the
  first screenshots. Published as stable
  `d4127e2abbf798553ae77d9a174c4e5ca2cc628e31f7c78afd06b4c704474dd1` (app
  commit `4d56a8e0…`), nothing deleted. 622 kB to download, 1.1 MB
  installed; the delta from 0.1.0 is 84 KB. A fresh installation installed
  0.1.1 from the live remote in 1.8 s, and `/apps/tuxplayer/` shows the
  four screenshots.

  The screenshots are served from this site, not from GitHub:
  `site/screenshots/com.digitalku.tuxplayer/0.1.1/`, which the metainfo
  points at. They were sent to the bucket alone, with `aws s3 cp` through
  `scripts/lib.sh`, before `build-release.sh`, so `appstreamcli compose`
  could fetch them; its composed AppStream held all four. They are taken
  headless by `scripts/screenshots.sh` in TuxPlayer's repository, which
  runs a GNOME Shell with a virtual monitor and drives the app through its
  `TUXPLAYER_TEST` hook, as Catalogger does. libadwaita's own strings in
  the shortcuts dialog are in English because `language-pack-gnome-id` is
  not installed on this computer.

- **TuxPlayer 0.2.0**, 2026-12-14 (`v0.2.0`, commit `20f1b23`, pushed
  before the build): the interface is now in English, at the owner's
  request, with no translations; the `.desktop` file lost its `[id]` lines
  and the metainfo its note that the interface is in Indonesian. The demo
  media and the screenshots were made again in English, and sent to
  `site/screenshots/com.digitalku.tuxplayer/0.2.0/` before the build, as
  for 0.1.1. Published as stable
  `88f4b59de97d9421d0eb15912859a5549d07b5ce563033f8bcbd3fc1b1f00b44` (app
  commit `0d448485…`), nothing deleted. 622 kB to download, 1.1 MB
  installed; the delta from 0.1.1 is 32 KB. The dry-run listed TuxPlayer
  and the appstream only. A fresh installation installed 0.2.0 from the
  live remote in 1.8 s, and `/apps/tuxplayer/` shows the 0.2.0
  screenshots.

- **Catalogger 1.0.0**, 2026-12-16 (`v1.0.0`, commit `91ecd24`, pushed
  before the build): search by relevance, per-catalog settings, the
  Identical Files page, bigger grid sizes and a compact list, Open Catalog
  in a new window, items gone kept until Clean Up, and Open With listing
  Flatpak apps (the manifest adds `/var/lib/flatpak:ro` and
  `xdg-data/flatpak:ro`). Published as stable
  `78b28c7d934419a59ea6c25fd6ab75f136f206d114296665cb1e179027a4cc74` (app
  commit `95ceb3bb…`), nothing deleted. 4.0 MB to download, 8.8 MB
  installed. `remote-info --log` reads the new commit from the live
  remote, and `/apps/catalogger/` says 1.0.0; this machine's system
  appstream still said 0.3.0 until it refreshes. The screenshots are
  unchanged.

- **Catalogger 1.1.0**, 2026-12-16 (`v1.1.0`, commit `613c6a1`, pushed
  before the build): locations instead of disks, each with the icon of what
  it is; the search bar's Tags menu following This Location / This Folder;
  Identical Files' Attached Locations Only; identical copies before tags in
  the inspector. Published as stable
  `c118aec40d67a2534bcbbf4c4fd4e98358755f7850f0858ac671b1a7b44e015e`, nothing
  deleted. 4.1 MB to download, 9.1 MB installed. `remote-info --log` reads
  the new commit from the live remote, and `/apps/catalogger/` says 1.1.0.
  The screenshots are unchanged (they still say "disk" where the app now
  says location).

- **Catalogger 1.2.0**, 2026-12-16 (`v1.2.0`, commit `f83104e`, pushed
  before the build): Undo/Redo of file operations (Ctrl+Z, five steps),
  locations in any order by dragging them in the sidebar, and quick drags
  from grid and list items. Published as stable
  `3c9c1faa963e0976c7678cf511f3b1c6eb8a4b2e5ab55e917a640a4aa5d71b3d` (app
  commit `7086b30c…`), nothing deleted from the bucket. 4.2 MB to download,
  9.2 MB installed. `remote-info --log` reads the new commit from the live
  remote, and `/apps/catalogger/` says 1.2.0; this machine's appstream
  still said 1.1.0 until it refreshes. The screenshots are unchanged.

- **Catalogger 1.2.1**, 2026-12-16 (`v1.2.1`, commit `55c05f4`, pushed
  before the build): files open the first time from the Flatpak (a D-Bus
  activatable app such as Loupe that was not running got its Open call
  lost through `gio launch`; now `gdbus call`, waited for, with an
  activation token). Published as stable
  `8f78f2a4448107b7741d5c9700a959bc04a7d77f33d2642b0aa3aac0651143d0` (app
  commit `45a932c9…`), nothing deleted from the bucket. Delta from 1.2.0
  612 KB. `remote-info --log` reads the new commit from the live remote,
  and `/apps/catalogger/` says 1.2.1. The screenshots are unchanged.
- **Catalogger 1.3.0**, 2026-12-17 (`v1.3.0`, commit `a3119a0`, pushed
  before the build): the inspector's tag field lists recent and matching
  tags, a tag chip's name searches its tag, and Import File Properties
  imports the files it finds instead of stopping. Published as stable
  `2dfbd8dfd3c73333cdc6240578b05c291aa2cd2a2c4db4b08f208b4f9d986570` (app
  commit `0190757b…`), nothing deleted from the bucket; delta from 1.2.1 not
  measured. A fresh installation reads Version 1.3.0 from the live remote
  (a system installation shows the old version until its appstream is
  refreshed), and `/apps/catalogger/` says 1.3.0. The screenshots are
  unchanged.
- **Catalogger 1.3.1**, 2026-12-17 (`v1.3.1`, commit `443af12`, pushed
  before the build): the window no longer sticks after a note or source on
  several selected items (the save redrew a row the focus was moving into;
  GTK looped on criticals). Published as stable
  `dd12ddfe97ad9c3af47aebb456baaad6a7f52a9b9168e3e530b938895123db09` (app
  commit `c0c08c87…`), nothing deleted from the bucket; delta from 1.3.0 not
  measured. A fresh installation reads Version 1.3.1 from the live remote,
  and `/apps/catalogger/` says 1.3.1. The screenshots are unchanged.
- **Catalogger 1.3.2**, 2026-12-17 (`v1.3.2`, commit `eef5246`, pushed
  before the build): Identical Files' smallest file checked is set in KB
  (default 1024 = 1 MB), so limits under 1 MB work. Published as stable
  `912a2a1c9bfdf5301474c01167f96a35139a8c34004ca43562987439006f37ae` (app
  commit `055c9a3b…`), nothing deleted from the bucket; delta from 1.3.1 not
  measured. A fresh installation reads Version 1.3.2 from the live remote
  (after `update --appstream`), and `/apps/catalogger/` says 1.3.2. The
  screenshots are unchanged.
- **Catalogger 1.3.3**, 2026-12-17 (`v1.3.3`, commit `91a6237`, pushed
  before the build): Identical Files remembers the copy chosen in each set
  while the window is open (Show in Folder then Back lost it). Published as
  stable `8981010a1cf8ab272594e5de77ab01b4315dcf00819c1591ed47405ddb984c0c`
  (app commit `10be91c4…`), nothing deleted from the bucket; delta from
  1.3.2 not measured. A fresh installation reads Version 1.3.3 from the live
  remote (after `update --appstream`), and `/apps/catalogger/` says 1.3.3.
  The screenshots are unchanged.
- **Termul 0.3.0**, 2026-12-17 (`../termul`, commit `4c39b8d`, tag
  `v0.3.0`, pushed with branch `main` before the build): a key's passphrase
  can be remembered in the keyring (the Secret portal, no new permission)
  and is handed to `ssh-add` through askpass, so connecting asks nothing;
  a changed host key is replaced only after a question showing its
  fingerprint (the Preferences switch is gone); "Remove as Default" in the
  Keychain. Published as stable
  `f97682272dafde98b229a2fb8566ad2cd2a5de116896ebad1f5090c646a8fe5a` (app
  commit `9dd2a558…`), nothing deleted from the bucket; 1.3 MB to download,
  2.8 MB installed. The delta from 0.2.1 is **225,713 bytes**
  (`deltas/+I/…-+X…`), larger than before for the libsecret bindings.
  `flatpak remote-info` said 0.3.0 after `flatpak update --appstream
  digitalku`, and `/apps/termul/` says 0.3.0 with a note on the keyring.
  Published while another session published Catalogger 1.3.3 from this
  repository; the live summary holds both.

- **TuxPlayer 1.0.0**, 2026-12-17 (`v1.0.0`, commit `bd9eba7`, pushed
  before the build): a preview of the moment under the pointer on the
  position bar, a slim YouTube-style control bar that lies over the video
  in full screen, on-screen feedback for keys (`+15 s`, `55 %`), the volume
  remembered, a clearer subtitle typeface, and a fuller right-click menu
  (Save Screenshot As…, Playback Speed, Loop, Show in Files, Properties).
  Published as stable
  `4fcfef9256aa1e8849d1f744d74608fc3d8209969edba7493957da7dc236d6e8` (app
  commit `8e85d38b…`), nothing deleted from the bucket. 681 kB to
  download, 1.2 MB installed; the delta from 0.2.0 is **137,789 bytes**
  (`deltas/DU/…-T8…`). Five new screenshots (player, preview, menu, audio,
  shortcuts) in `site/screenshots/com.digitalku.tuxplayer/1.0.0/`, sent
  to the bucket alone with `lib.sh`'s `s3 cp` before `build-release.sh`;
  the composed AppStream holds all five. TuxPlayer's `snap` test step now
  draws the visible popover over the window, so the preview and the menu
  show in them. `flatpak remote-info` said 1.0.0 after `flatpak update
  --appstream digitalku`, and `/apps/tuxplayer/` says 1.0.0. The build was
  installed into a throwaway installation first; its window was not opened
  from the Flatpak.
- **Catalogger 1.4.0**, 2026-12-20 (`v1.4.0`, commit `d35bf08`, pushed
  before the build): Hide Code Files in search (source code, build output
  and folders such as `node_modules` left out; `is:code` finds them), and
  its notifications withdrawn once seen, so the dock badge goes. Published
  as stable `f530a760c07c25ffe1a491fa6ce2b86c82bd3923d48ac6587eb0034e17b205ca`
  (build `f26f2734…`), nothing deleted from the bucket; 4.2 MB to download,
  9.3 MB installed; delta from 1.3.3 not measured. `flatpak remote-info`
  said 1.4.0 after `flatpak update --appstream digitalku`, and
  `/apps/catalogger/` says 1.4.0. The screenshots are unchanged. The
  Flatpak build was not installed or opened.
- **Catalogger 1.5.0**, 2026-12-20 (`v1.5.0`, commit `8307886`, pushed
  before the build; the tag was first at `3d35c9f`, built but never
  published, then moved when the owner added more to 1.5.0): Exclude Code
  Files from Index replaces Hide Code Files (code files left out of the
  catalog; on 1.88 million entries the database went from 596 to 320 MB
  after Clean Up), and the search gains This Folder, Including Not Indexed
  and the location's name in its scope menu. Published as stable
  `5ab7b1c9e2753c927e46e3a70fbf9f875762a722df96c4fe9b98b749cdea89ad`
  (build `0fd2ab05…`), nothing deleted from the bucket; 4.3 MB to
  download, 9.5 MB installed; delta from 1.4.0 not measured.
  `flatpak remote-info` said 1.5.0 after `flatpak update --appstream
  digitalku`, and `/apps/catalogger/` says 1.5.0. The screenshots are
  unchanged. The Flatpak build was not installed or opened.

- **FocusFlow 0.1.0**, 2026-12-20, the remote's eighth application
  (`../../FocusFlow`, commit `1e2f77b`, tag `v0.1.0`, pushed with branch
  `main` to `github.com/digitalku/focusflow`, public, which its page links
  as Source code). After the first push its history was rewritten to drop
  six `Co-Authored-By` lines and force-pushed; the tree is unchanged, so the
  published build (built from `bce395b`) holds the same files.
  A task manager in Rust with GTK 4 and libadwaita, local first, with sync
  through Dropbox (OAuth PKCE, redirect `http://localhost:53682/dropbox`,
  Dropbox app `DigitalkuFocusFlow` still in Development status, so only the
  owner's account can sign in) or a folder. The app id was
  `id.digitalku.FocusFlow` until this release and is now
  `com.digitalku.focusflow`. Licence `LicenseRef-proprietary`, as its
  `Cargo.toml` says `UNLICENSED`. Listed with
  `apps/com.digitalku.focusflow.conf`,
  `site/icons/com.digitalku.focusflow.{svg,png}` (the PNG rendered with
  the GNOME SDK's `rsvg-convert`) and `site-src/com.digitalku.focusflow.toml`
  (slug `focusflow`, order 80). Published as stable
  `3896da272acb9bb44be933903cefdf5107a7ce67afeef2af30c24d48a187647d`
  (build `a0ba0041…`), nothing deleted. 5.8 MB to download, 14.0 MB
  installed. `remote-info` against the live remote reads the commit, and
  its `.flatpakref` and `/apps/focusflow/` answer 200. The build started
  under `flatpak-builder --run` with a scratch data folder; it was not
  installed from the remote. No screenshots yet.
- **FocusFlow 0.2.0**, 2026-12-21 (`v0.2.0`, commit `ad37c94`, pushed with
  `main` to `github.com/digitalku/focusflow` before the build): Quick Entry
  (Ctrl+N) adds a task to the Inbox or a picked project; a new action next
  to a selected task takes its project and dates; sync runs a minute after
  a change and every five minutes instead of three seconds and every
  minute, and the sync button opens the sync settings with where and when
  it last synced; notes save after a minute or on leaving them; the
  Dropbox token saved under `id.digitalku.FocusFlow` moves to the new app
  id, and Sign In Again renews a refused sign-in. Published as stable
  `ea651a0829bab3aaecfdc65b2218506cbea5230dcf3e7328004e871f2ed99e3c`
  (build `1ff67964…`), nothing deleted from the bucket; 5.8 MB to
  download, 14.1 MB installed, 0.67 MB delta from 0.1.0.
  `flatpak remote-info` said 0.2.0 after `flatpak update --appstream
  digitalku`, and `/apps/focusflow/` says 0.2.0. The Flatpak build was not
  installed or opened; the same commit was tried with `cargo run`.
- **FocusFlow 0.2.1**, 2026-12-21 (`v0.2.1`, commit `fed51fa`, pushed with
  `main` to `github.com/digitalku/focusflow` before the build): an action
  checked off stays in the list, checked, until another view is picked,
  instead of vanishing at once when completed actions are hidden.
  Published as stable
  `142db64284f78f88e820f7a344521f433ac12f40562ff7885c0c83aff66aaec5`
  (build `82e899d9…`), nothing deleted from the bucket; 5.8 MB to
  download, 14.1 MB installed, 0.40 MB delta from 0.2.0.
  `flatpak remote-info` said 0.2.1 after `flatpak update --appstream
  digitalku`, and `/apps/focusflow/` says 0.2.1. The Flatpak build was not
  installed or opened; the change was tried with `cargo run`.
- **FocusFlow 0.2.2** was tagged (`v0.2.2`, commit `f692841`) and pushed,
  but never built or published: its change ships in 0.2.3.
- **FocusFlow 0.2.3**, 2026-12-22 (`v0.2.3`, commit `edc8823`, pushed with
  `main` to `github.com/digitalku/focusflow` before the build): fixes a
  freeze when leaving a note in the inspector (0.2.1 hung there once, with
  a flood of `gtk_widget_get_parent` assertions); dates typed in words;
  Delete Now in Recently Deleted purges on every device; actions moved,
  redated, flagged or tagged stay in the list, faded, until another view
  is picked. Published as stable
  `d181da5234a9e34a9fc93d14cc31f3eae8bb9c1c61a9f3407c01daeefc1218b7`
  (build `79cf4266…`), nothing deleted from the bucket; 5.8 MB to
  download, 14.2 MB installed, 0.82 MB delta from 0.2.1.
  `flatpak remote-info` said 0.2.3 after `flatpak update --appstream
  digitalku`, and `/apps/focusflow/` says 0.2.3. The Flatpak build was not
  installed or opened; the freeze was not reproduced, and the changes were
  tried with `cargo run`.
- **Catalogger 1.6.0**, 2026-12-24 (`v1.6.0`, commit `116e409`, pushed
  with `main` before the build): a new folder or file is selected and
  scrolled to; typing opens a small field that finds among the items on
  screen, and the big search opens only from Ctrl+F or its button; setting
  a thumbnail, tag or rating no longer jumps to the top. Published as
  stable `f7c347fb5f71d51f7db1f1991337aa90ce20489f7a3218e302510feb147b7301`
  (build `b8c61f7d…`), nothing deleted from the bucket; 4.3 MB to
  download, 9.5 MB installed, 0.67 MB delta from 1.5.0.
  `flatpak remote-info` said 1.6.0 after `flatpak update --appstream
  digitalku`, and `/apps/catalogger/` says 1.6.0. The screenshots are
  unchanged. The Flatpak build was not installed or opened.
- **FocusFlow 0.2.4**, 2026-12-24 (`v0.2.4`, commit `1d18cf5`, pushed with
  `main` to `github.com/digitalku/focusflow` before publishing): the list
  no longer jumps to the top when an action is checked off; undo and redo;
  a Focus button; right click beside Projects to focus or delete, with a
  question before deleting a project and no deleting a folder that has
  projects in it; Search is Ctrl+F; the Review perspective is gone.
  Published as stable
  `1d093a1d0a7cebc1d132cb8a08e19e5d4e298a351d29390f9e423825c91a305e`
  (build `675320dc…`), nothing deleted from the bucket; 6.1 MB to
  download, 16.9 MB installed, 1.10 MB delta from 0.2.3.
  `flatpak remote-info` said 0.2.4 after `flatpak update --appstream
  digitalku`, and `/apps/focusflow/` says 0.2.4. The Flatpak build was
  opened from a throwaway installation in a headless session before it was
  published: adding a task and undoing it worked.
- **SubberConverter 0.1.0**, 2026-12-25, the remote's ninth application
  (`../../subberconverter`, commit `fc27fd0`, tag `v0.1.0`, pushed with
  branch `main` to `github.com/digitalku/subberconverter`, public, which its
  page links as Source code). The companion of Subber
  (`github.com/digitalku/subber`, not on this remote): it extracts the audio
  of videos into the `.subber.flac` files Subber takes. Python with GTK 4 and
  libadwaita; Python, PyGObject and ffmpeg all come from the GNOME runtime,
  so the build compiles and bundles nothing. Licence GPL-3.0-or-later.
  Listed with `apps/com.digitalku.subberconverter.conf`,
  `site/icons/com.digitalku.subberconverter.{svg,png}` and
  `site-src/com.digitalku.subberconverter.toml` (slug `subberconverter`,
  order 90). Four screenshots (files, done, converting, welcome) in
  `site/screenshots/com.digitalku.subberconverter/0.1.0/`, sent to the
  bucket alone before the build; its composed AppStream holds all four. They
  are taken headless by `packaging/screenshots.py` in its repository.
  Published as stable
  `45ba963468d319758d39aaf90598370159137e47ba2fa84af2713d79c57b7674`
  (build `fdeeda34…`), nothing deleted; 186 kB to download, 316 kB
  installed. Its acceptance tests passed inside the Flatpak before it was
  published. A throwaway installation installed it from the live
  `.flatpakref` in 2.5 s, converted a file and opened its window, and
  `/apps/subberconverter/` answers 200.

- **Termul 0.4.0**, 2026-12-26 (`../termul`, commit `24d8691`, tag
  `v0.4.0`, pushed with branch `main`): keys sealed in the TPM (`name.tpm` in `~/.ssh`) are used through
  ssh-tpm-agent, with a new permission for its socket
  (`xdg-run/ssh-tpm-agent.sock`); keys stored in Termul can be edited, and
  those without a public half are listed, so they can be deleted. Published
  as stable
  `c6c408bf45e5948f5361eabe79a46d7a3269a3269479d7c44fe4d5ff395d168d` (app
  commit `f6c0d1dd…`), nothing deleted from the bucket; 1.3 MB to download,
  2.8 MB installed. The delta from 0.3.0 is **166,645 bytes**
  (`deltas/+X/…-xs…`). `flatpak remote-info` said 0.4.0 after `flatpak
  update --appstream digitalku`, and `/apps/termul/` says 0.4.0. Not tried
  in an isolated installation, and a login with a real TPM key from
  Termul's window was not tried before publishing.
- **Catalogger 1.7.0**, 2026-12-31 (`v1.7.0`, commit `1172ab8`, pushed
  with `main` before the build): a folder's items sorted by name, date
  modified, size or type, from Sort By in the menus or by clicking the
  list's headers. Published as stable
  `3a9978bd0b42a2b453f913e49a24300088c3d62790b06baa443be407d401b75d`
  (build `b5e7c6a1…`), nothing deleted from the bucket; 4.3 MB to download,
  9.5 MB installed, 0.84 MB delta from 1.6.0. `flatpak remote-info` said
  1.7.0 after `flatpak update --appstream digitalku`, and
  `/apps/catalogger/` says 1.7.0. The screenshots are unchanged. The build
  was tried headless from a throwaway installation before publishing
  (sorting works on GNOME 51's GTK); the update of an installed copy was not
  tried.
- **FocusFlow 0.2.5**, 2027-01-01 (`v0.2.5`, commit `d52f390`, pushed
  with `main` to `github.com/digitalku/focusflow` before publishing):
  subtasks can have their own start and due dates; Go to Task in Project in
  the right-click menu, or `g`; a task added next to a subtask is a subtask
  too, in every view. Published as stable
  `1d7f21eca5f4e7a845a2748e13272821c8aacef76e29f402e12e98906688006a`
  (build `bef575e3…`), nothing deleted from the bucket; 6.1 MB to
  download, 16.9 MB installed, 0.96 MB delta from 0.2.4.
  `flatpak remote-info` said 0.2.5 after `flatpak update --appstream
  digitalku`, and `/apps/focusflow/` says 0.2.5. The Flatpak build was
  only opened, from a throwaway installation on a headless display; the
  features were tried in the development build. The update of an installed
  copy was not tried.

**Signing.** The pinentry window a background process opens can time out
unseen. Before `init.sh` or `publish.sh`, prime the agent from your own
terminal, which keeps the passphrase for ten minutes:

```sh
echo test | gpg --local-user 61A0073CA3B4489283A0748371819AAD7FCB1E2F --clearsign > /dev/null && echo OK
```

If that fails at once with `Operation cancelled` and no passphrase prompt,
the agent (started by systemd) has no display to show pinentry on. From
the same terminal, `export GPG_TTY=$(tty); gpg-connect-agent
updatestartuptty /bye`, then the line above again. Run in the Claude
app's message box with `!`, it never works: there is no terminal there.

## Next, in order

The remote's name, address and branch are confirmed, and there is no
collection id (README §2).

1. **The per-application pages.**
   - The owner adds `flatpak.digitalku.com` to Google Search Console (and Bing
     Webmaster Tools) and submits `https://flatpak.digitalku.com/sitemap.xml`.
2. **Roost's side.**
   - Amend ADR-0063 §10, which still says a bundle on GitHub Releases.
   - Decide whether Roost's release build passes `--default-branch=stable`, or
     keeps building `master` and lets `publish.sh` rename it as it does now.
   - Replace the install instructions on roost.digitalku.com and in Roost's
     README.
3. **Note what Discover downloads** for the owner's update from 0.2.0 to
   0.2.1, beside the 68 KB the delta weighs in the repository.

## Leftovers safe to delete

`scratch/` (test keys, the moto venv, the isolated `FLATPAK_USER_DIR`s, a
pulled copy, upload logs). Not in git.

**`public/` is now the real repository.** It is not in git either, and it is
never rebuilt: lose it and `scripts/pull.sh` brings it back from the bucket.

The repository is at git@github.com:digitalku/digitalku-flatpak.git. Commit messages carry no AI co-author or attribution line.
