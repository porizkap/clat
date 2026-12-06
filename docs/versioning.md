# Versioning

CLAT uses semantic versioning, MAJOR.MINOR.PATCH ([Semantic Versioning 2.0.0](https://semver.org/)). Which number goes up depends on the impact on students: do they have to change how they work with the tool, or what they get from it?

| Part | When to increase it | Example |
| --- | --- | --- |
| MAJOR (2.0.0 → 3.0.0) | Output for the same settings looks different, a feature is removed, or the platform or deployment changes. Existing instructions and assignments stop being valid. | move from Python to the web; different default CoNLL-U columns |
| MINOR (2.0.0 → 2.1.0) | Something new is added and everything existing works as before. | new output format, NameTag, another interface language |
| PATCH (2.0.0 → 2.0.1) | Fixes of bugs, texts, the manual or the layout without changing features. | XML escaping fix, typo in the manual |

## Rules

1. Increasing MAJOR resets MINOR and PATCH; increasing MINOR resets PATCH.
2. Pre-releases carry a `-beta.N` suffix (`2.1.0-beta.1`, `2.1.0-beta.2`). Only versions without a suffix are meant for students.
3. The version number lives in one place in the code: the `VERSION` constant at the top of the script in `index.html`. The footer, the About dialog, the citation and the page title read it from there.
4. In the repository the application is always `index.html`. The GitHub release asset is named `CLAT_v<version>.html`.
5. Development happens in a separate branch (e.g. `dev`); `main` is what GitHub Pages serves, so it receives only released versions.
6. Version 1.x is the archived Python desktop application and is no longer developed.

## Release procedure

1. Decide from the table whether the change is MAJOR, MINOR or PATCH.
2. Update `VERSION` in `index.html`, the version in `CITATION.cff` (`version`, `date-released`) and in `README.md`.
3. Add an entry to `CHANGELOG.md` (Added / Changed / Removed / Fixed).
4. Test UDPipe and MorphoDiTa on a short text and one export of each format (open `index.html` locally from the `dev` branch).
5. Merge `dev` into `main` and push. GitHub Pages publishes the new version within about a minute.
6. Create a GitHub Release with a new tag `v<version>` (e.g. `v2.0.0-beta.2`) on `main` and attach `index.html` renamed to `CLAT_v<version>.html`. Mark pre-releases as such.
7. If a copy is used in Moodle, replace the file there (see [deployment.md](deployment.md)).
