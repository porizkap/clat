# Deployment

## Moodle

1. In the course, add a **File** resource and upload `CLAT_v<version>.html` (a copy of `index.html`).
2. Under Appearance, set the display to **Open** or **In pop-up**. When embedded (iframe), the browser may block export downloads.
3. For a new version, replace the file in the **existing** resource so the students' link stays the same.
4. For a MAJOR version, inform students and check assignments and instructions that refer to the old output.

## GitHub Pages

In the repository, open Settings → Pages and select the `main` branch and the `/ (root)` folder. The app then runs at `https://<user>.github.io/<repository>/`, which also works as a public link outside Moodle. On a free GitHub plan, Pages requires a public repository.

## Known limitations

- **CORS not yet verified:** it is not confirmed that the LINDAT service accepts requests from other domains. If it does not, the app reports a “network / CORS” error on start and a small proxy on a university server will be needed.
- **Service dependency:** without internet access or during a LINDAT outage nothing can be processed. A request is aborted after 3 minutes.
- **Privacy:** text is sent to the ÚFAL server at Charles University.
- **Model licence:** CC BY-NC-SA, non-commercial use only.
- **CSV and Excel:** CSV is comma-separated; Excel with a Czech locale expects semicolons and may convert forms such as “1.2.” into dates. Use the XLSX export for Excel.
- **Folder import:** works in Chromium-based browsers and Firefox, not in Safari on iOS.
- **SheetJS 0.18.5** is loaded from the jsDelivr CDN for XLSX export only. Its known vulnerabilities concern reading files; CLAT only writes them.
