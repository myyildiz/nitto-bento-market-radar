# Nitto Bento Market Radar

## Public deployment
1. Create a **public** GitHub repository and upload `index.html`, `data.json`, `scan.py`, and `.github/workflows/radar.yml` retaining the folder structure.
2. Repository Settings > Pages > Build and deployment > Deploy from a branch > `main` / `(root)` > Save.
3. Public site URL will be `https://YOUR-GITHUB-USERNAME.github.io/YOUR-REPOSITORY/` (replace placeholders with real values). This URL does not exist until you publish.
4. Actions tab: enable workflows and run `Market Radar Scan` once with `Run workflow` to check connectivity. Configure repository Actions permissions to allow workflows to write repository contents.
5. GitHub scheduled jobs are best-effort and may be delayed. Workflow uses 03:30 UTC = 06:30 Turkey time, Sun/Mon/Wed/Fri.

## Important limitations
- The automation fetches Google News RSS headlines, NOT full article research and NOT Copilot Think Deeper. No API exists here to schedule Copilot's Think Deeper mode. Automated headlines are labeled as unverified and require review.
- News feed availability, link redirection, and schedule execution depend on third-party services and GitHub Actions.
- `data.json` includes public-only starting examples and monitoring topics. Monitoring topics are NOT claims of new events.
- **Do not publish internal Nitto files, confidential strategic plans, internal pricing, customer data, or private analyses** in a public repository.
- To achieve deep, source-verified automated analysis, add a licensed model API, a backend worker, quality controls, and human review before public publication. Do not mislabel an API model as Copilot Think Deeper.
