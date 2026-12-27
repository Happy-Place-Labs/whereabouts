# Submission checklist

## Before either directory

- [ ] The default branch holds the release, and its checks pass.
- [ ] `version` in `plugin/.claude-plugin/plugin.json` is new.
- [x] `plugin/assets/icon.png` is a square PNG between 512 and 2048 px, under 2 MB.
- [ ] `python3 tools/build_zip.py` finishes without errors or warnings.
- [ ] Trigger and behavior tests pass in both apps.
- [ ] The KML files import into Google My Maps, and the pins land in the right places on a phone.
- [ ] The privacy answers match "What it does with your data" in the README.

## Claude

- [x] The repository is public.
- [ ] The organization is Verified, because the plugin includes scripts. Request it at https://claude.ai/directory/manage after proving `happyplace.co`.
- [ ] The submitter has a paid plan (an Owner, on Team or Enterprise), and their connected GitHub account can push to the repository.
- [ ] At https://claude.ai/directory/manage, choose Submit new, then Plugin bundle. Enter `Happy-Place-Labs/whereabouts` with the plugin path `plugin`, and select Validate.
- [ ] Answer the data handling questions from "What it does with your data" in the README.
- [ ] For later releases, raise `version` and push to the tracked branch.

## ChatGPT

- [ ] An individual or business identity is verified in the organization settings at https://platform.openai.com/settings/organization/general. The directory shows the name on that identity.
- [ ] The person uploading owns the organization, or has "Apps Management Write".
- [ ] Upload the zip from `dist/` at https://platform.openai.com/plugins.
- [ ] Publish it after review. Every later version needs a new upload.

The listing text, prompts, and icon are in `LISTING` in `tools/build_zip.py`. The script writes them into the zip as `plugin.json`, so the form fills itself in. Check there that "Travel" is one of the dashboard's categories.
