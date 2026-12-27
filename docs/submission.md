# Submission checklist

## Before either directory

- [ ] The default branch holds the release, and its checks pass.
- [ ] `version` in `.claude-plugin/plugin.json` is new.
- [x] `assets/icon.png` is a square PNG between 512 and 2048 px, under 2 MB.
- [ ] `python3 tools/build_zip.py` finishes without errors or warnings.
- [ ] Trigger and behavior tests pass in both apps.
- [ ] The KML files import into Google My Maps, and the pins land in the right places on a phone.
- [ ] The privacy answers match "What it does with your data" in the README.

## Claude

- [ ] The repository is public.
- [ ] Submit it at https://claude.ai/directory/manage.
- [ ] For later releases, raise `version` and push to the tracked branch.

## ChatGPT

- [ ] The publisher's identity is verified, and the account can manage apps.
- [ ] Upload the zip from `dist/` at https://platform.openai.com/plugins.
- [ ] Publish it after review. Every later version needs a new upload.

| Field | Text |
| --- | --- |
| Display name | Whereabouts: Travel Guide |
| Short description | Know a place, then travel it |
| Category | Travel |
| Website | https://happyplace.co |
| Prompt 1 | Use Whereabouts to help me get to know Oaxaca before my trip in March. |
| Prompt 2 | Use Whereabouts to plan a week in Bali. |
| Prompt 3 | Use Whereabouts for ideas today. We're in Ubud, tired, and it's raining. |
