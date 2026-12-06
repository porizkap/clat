# Changelog

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows [Semantic Versioning](https://semver.org/) (see [docs/versioning.md](docs/versioning.md)).

## [2.0.0] – 2026-12-06

First stable web version. Changes since 2.0.0-beta.1, based on testing in Moodle (the LINDAT services accept cross-origin requests, so no proxy is needed).

### Added
- The Escape XML option is back (on by default); without escaping the output may not be valid XML.
- XML-vertical: configurable names of the form, lemma and tag elements.
- Horizontal scrolling in the Result field; long lines are no longer wrapped.
- UDPipe: “Raw lemma (no technical suffixes)” for all output formats; some models return PDT lemmas with sense numbers and technical suffixes (e.g. `v-1`, `umění_^(*2t)`).

### Changed
- “Add IDs” now says where IDs are added: “Add IDs (to sentence and token elements)”.
- UDPipe: the FORM column checkbox is labelled TVAR in the Czech interface.
- Czech interface terminology: Tvar (form), Tag, Základní lemma (raw lemma), Atribut lemmatu / tagu.
- GitHub Pages is the main deployment; development happens in the `dev` branch.

## [2.0.0-beta.1] – 2026-12-05

First web version. Pre-release: before 2.0.0 it must be verified that the LINDAT service accepts requests from Moodle (CORS).

### Changed
- Single-file web application instead of the Python/PyQt5 desktop program; analysis runs through the LINDAT/CLARIAH-CZ REST APIs.
- UDPipe plain text: one sentence per line; multiword tokens (e.g. “abychom”) are no longer repeated.
- MorphoDiTa vertical output separates sentences with a blank line.
- Raw lemmas are produced by the service (`convert_tagset=strip_lemma_id`).
- XML and XML-vertical: a single root element for the whole document (on by default); special characters are always escaped.

### Added
- Automatic model list restricted to Czech, with a built-in fallback list.
- HEAD and DEPREL columns; the dependency parser runs only when they are selected.
- About dialog with a user manual, ISO 690 citations and the MIT License; the model used is shown in the footer.
- Czech and English user interface, import of multiple files or a folder, copy button, character and word counter, Ctrl+Enter shortcut.
- Import of Windows-1250 files (automatic when a file is not valid UTF-8).
- 3-minute request timeout with a clear error message.
- CSV with BOM for Excel; XLSX via SheetJS, loaded on first export only.

### Removed
- Local model files, the Add Model and Load Model buttons, `models_config.json`.
- The Escape XML option (escaping is always on) and the separate xml-vertical export (covered by the xml export).
- Percentage “probabilities” of analyses. They were computed from rank only (1/(j+1)); MorphoDiTa does not order analyses by probability. Replaced by a list of all possible analyses.

### Fixed
- `format_morphodita_xml` was defined twice (the second definition applied).
- XML-vertical wrapped every sentence in its own root element (invalid XML).
- `clean_lemma` truncated hyphenated lemmas (“Rakousko-Uhersko”) and turned the punctuation lemma “-” into an empty string.
- Pressing Ctrl+Enter during processing sent the request again.

## [1.0] – 2025-02-17

- Desktop application in Python and PyQt5 with local UDPipe and MorphoDiTa models (`ufal.udpipe`, `ufal.morphodita`). Archived in [legacy/python-1.0](legacy/python-1.0/).
