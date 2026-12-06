# CLAT – Czech Language Annotation Tool

**Version 2.0.0-beta.2** · Online: https://porizkap.github.io/clat/

CLAT is a single-file web application for lemmatization, morphological tagging and dependency parsing of Czech texts. The analysis is done by [UDPipe 2](https://lindat.mff.cuni.cz/services/udpipe/) and [MorphoDiTa](https://lindat.mff.cuni.cz/services/morphodita/) through the REST APIs of the LINDAT/CLARIAH-CZ infrastructure (ÚFAL, Faculty of Mathematics and Physics, Charles University). The tool is developed for teaching at Palacký University Olomouc. The user interface is available in Czech and English.

## Features

- UDPipe 2: CoNLL-U output (selectable columns including HEAD and DEPREL), plain text, vertical; raw lemma for models that return PDT-style lemmas
- MorphoDiTa: vertical, horizontal, tabular, XML, XML-vertical (configurable element and attribute names, optional escaping); raw lemmas, POS only, guesser, all possible analyses
- Czech models only, loaded from the service
- import of .txt files or a whole folder (UTF-8, Windows-1250 as fallback)
- export to TXT, CSV, XLSX, XML
- built-in user manual and citation in the About dialog

## Usage

Use the online version at **https://porizkap.github.io/clat/**, or download `index.html` (or `CLAT_v<version>.html` from [Releases](https://github.com/porizkap/clat/releases)) and open it in a web browser. Nothing needs to be installed; an internet connection is required. Deployment details are in [docs/deployment.md](docs/deployment.md).

## Repository structure

| Path | Contents |
| --- | --- |
| `index.html` | the application (HTML, CSS and JavaScript in one file) |
| `CHANGELOG.md` | version history |
| `CITATION.cff` | citation metadata (GitHub shows a “Cite this repository” button) |
| `LICENSE` | MIT License |
| `docs/versioning.md` | versioning rules and release procedure |
| `docs/deployment.md` | deployment on GitHub Pages (and optionally in an LMS such as Moodle), known limitations |
| `legacy/python-1.0/` | archived desktop version 1.0 (Python, PyQt5) |

## Privacy and limitations

Text is sent for processing to the LINDAT/CLARIAH-CZ server. Do not submit confidential or personal data. The ÚFAL models are licensed under CC BY-NC-SA (non-commercial use only). Further limitations are listed in [docs/deployment.md](docs/deployment.md#known-limitations).

## Citation

POŘÍZKA, Petr. *Czech Language Annotation Tool (CLAT): a web tool for morphological and syntactic annotation of Czech texts* [software]. Version 2.0.0-beta.2. Olomouc: Palacký University Olomouc, 2026.

Please also cite the tool and model you used:

- STRAKA, Milan. UDPipe 2.0 Prototype at CoNLL 2018 UD Shared Task. In: *Proceedings of the CoNLL 2018 Shared Task: Multilingual Parsing from Raw Text to Universal Dependencies*. Brussels: ACL, 2018, pp. 197–207.
- STRAKOVÁ, Jana, Milan STRAKA and Jan HAJIČ. Open-Source Tools for Morphology, Lemmatization, POS Tagging and Named Entity Recognition. In: *Proceedings of the 52nd Annual Meeting of the ACL: System Demonstrations*. Baltimore: ACL, 2014, pp. 13–18.

## License

[MIT](LICENSE) © 2025–2026 Petr Pořízka, Palacký University Olomouc.
