# Development

The plugin is everything in `plugin/`, and directories read only that folder. The rest of the repository builds and tests it.

- Edit shared skill files in `shared/`, and the README and license at the root. Then copy them into `plugin/`.
- Edit each `SKILL.md`, the scripts, and the icon directly in `plugin/`.

```sh
python3 tools/sync_shared.py
python3 -m unittest discover -s tests
claude plugin validate plugin
python3 tools/build_zip.py
```

See [the submission checklist](submission.md) before a release.
