# Deployment

## GitHub Pages (main deployment)

CLAT is published at **https://porizkap.github.io/clat/** from the `main` branch, folder `/ (root)` (Settings → Pages). On a free GitHub plan, Pages requires a public repository.

Every push to `main` goes live within about a minute. Unfinished work therefore belongs in a separate branch (e.g. `dev`) and is merged into `main` only when a version is released (see [versioning.md](versioning.md)).

## Moodle or another LMS (optional)

Students can simply get the link above. If a copy inside a course is needed:

1. Add a **File** resource and upload `CLAT_v<version>.html` from the GitHub release.
2. Under Appearance, set the display to **Open** or **In pop-up**. When embedded (iframe), the browser may block export downloads.
3. For a new version, replace the file in the **existing** resource so the link stays the same.

## Known limitations

- **CORS not yet verified:** it is not confirmed that the LINDAT service accepts requests from other domains. If it does not, the app reports a “network / CORS” error on start and a small proxy on a university server will be needed.
- **Service dependency:** without internet access or during a LINDAT outage nothing can be processed. A request is aborted after 3 minutes.
- **Privacy:** text is sent to the ÚFAL server at Charles University.
- **Model licence:** CC BY-NC-SA, non-commercial use only.
- **CSV and Excel:** CSV is comma-separated; Excel with a Czech locale expects semicolons and may convert forms such as “1.2.” into dates. Use the XLSX export for Excel.
- **Folder import:** works in Chromium-based browsers and Firefox, not in Safari on iOS.
- **SheetJS 0.18.5** is loaded from the jsDelivr CDN for XLSX export only. Its known vulnerabilities concern reading files; CLAT only writes them.
