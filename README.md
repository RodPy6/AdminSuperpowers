# AdminSuperpowers

The admin dashboard of **[nikiforos.vip](https://nikiforos.vip)**. One place to control the whole platform: its look, its landing page, the uptime monitors and the apps users can download.

I could change everything in the code, but that wouldn't let me practise role separation, and it wouldn't be easy to use for non-technical people. Learning to do it in my portfolio project also reduces the work I'll need for a real project and a real customer, for example an e-shop where the admin adds, edits or deletes products.


![Admin dashboard](screenshots/dashboard.png)

## What it controls

| Area | What the admin can do |
|---|---|
| **Themes** | Add, rename, delete and switch the active theme. Every app reads the active theme, so one click restyles the whole platform |
| **Landing page** | Edit or clear the GitHub link, contact email and "about me" text shown on the public landing page |
| **Uptime monitoring** | Start, stop, pause and resume monitoring of any service, on both monitors (remote on Google Cloud, local on the home server) through the [ServerUptimeMonitor](https://github.com/RodPy6/ServerUptimeMonitor) API |
| **Users** | See the number of registered users (from [Auth](https://github.com/RodPy6/Auth)) |
| **Downloadable apps** | Upload apps for [DownloadMyApps](https://github.com/RodPy6/DownloadMyApps), rename them, edit descriptions, set the minimum role allowed to download, activate/deactivate or delete them |

## Access control

Every request, except the health check, goes through the same gate:

1. No session → redirect to login.
2. The app asks Auth **server-to-server** whether this user is an admin, forwarding their cookie.
3. `200` → allowed · `403` → "not authorized" · `404` → the account no longer exists, so the session is cleared.

The check runs on **every** request, so removing someone's admin role takes effect immediately, without waiting for their session to expire.

## App uploads

Apps are uploaded as `.zip` files (a macOS `.app` is a folder, so it has to be zipped anyway).

- **OS detection from the zip's contents**: the archive is opened and its file list scanned, **without extracting anything**, for markers such as `.app/`, `.exe`, `.msi`, `.deb`, `.apk` or `.ipa`. That decides whether the app is listed for macOS, Windows, Linux, Android or iOS.
- **Not extracting is deliberate**: unzipping uploaded archives opens the door to *zip slip* (paths like `../../` inside the archive) and *zip bombs*. Reading the file list only is enough.
- **Safe storage**: the file is saved under its numeric database id, never under the uploaded filename, so no user-supplied name ever reaches the filesystem.
- **Consistency**: if saving the file fails, the database row is removed again; if deleting a file fails, the row is kept so the delete can be retried.
- New apps start as **admin-only** (clearance 3) until the admin opens them up.
- Uploads are capped at **100 MB**, Cloudflare's request limit on the free plan.


## Screenshots

**Themes and landing page editor** (with live preview):

![Themes and landing page](screenshots/themes-landing.png)

**Downloadable apps:**

![Apps panel](screenshots/apps.png)

## Project structure

```
admin_superpowers_flask.py   Routes, admin gate, calls to Auth and the monitors
central_intelligence_db.py   Queries for themes, landing page and downloadable apps
new_app_analyzation.py       OS detection from a zip's file list
set_up.py                    Creates the shared platform tables
config.py                    Settings, allowed OS markers, clearance levels
exceptions.py                Custom exceptions mapped to Flask error handlers
nikiforos_i18n.py            Greek / English translations shared across the platform
```

This app owns the **central database**: the themes, landing page and downloadable apps tables that the other apps only read.

## Running it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

set -a && . ./.env && set +a
python set_up.py
gunicorn -w 2 -b 127.0.0.1:5003 admin_superpowers_flask:app
```

### Environment variables

| Variable | Purpose |
|---|---|
| `CENTRAL_DB_HOST`, `CENTRAL_DB_USER`, `CENTRAL_DB_PASSWORD`, `CENTRAL_DB_NAME` | Central platform database |
| `FLASK_SECRET_KEY`, `SESSION_COOKIE_DOMAIN` | Must match Auth, so the shared session cookie is accepted |
| `AUTH_APP_URL` | Auth service, for the admin check and user count |
| `SERVER_UPTIME_MONITOR_URL`, `LOCAL_UPTIME_MONITOR_URL` | The two monitor APIs |
| `DOWNLOADABLE_APPS_DIRECTORY` | Absolute path where uploaded apps are stored (shared with DownloadMyApps) |
| `NIKIFOROS_EMAIL`, `NIKIFOROS_EMAIL_PASSWORD`, `PERSONAL_EMAIL`, `GITHUB` | Default landing page details |

## Notes

- This is my favourite app 🤷🏻‍♂️
- The frontend templates are generated with AI tools and are not part of this repository.
