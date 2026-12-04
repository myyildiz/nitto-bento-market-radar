NITTO BENTO MARKET RADAR - AI REASONING UPGRADE

1. Keep your current index.html, data.json, scan.py, and Nitto100th.png.
2. Upload analyze.py to repository root.
3. Replace .github/workflows/radar.yml with the new workflow from this ZIP.
   Use GitHub's in-browser file editor for the hidden .github folder.
4. Replace index.html with the updated index.html in this ZIP, preserving the existing logo file.
5. Create an OpenAI API key at https://platform.openai.com/api-keys (separate API billing may apply).
6. GitHub repository Settings > Secrets and variables > Actions > New repository secret:
   Name: OPENAI_API_KEY
   Secret: your API key. NEVER paste it into index.html, chat, or a public repository.
7. Actions > Nitto Bento Market Radar Scan > Run workflow > main > Run workflow.
8. Check the green run and confirm analysis.json exists in the repository.
9. Refresh your public website; the new AI Insights section should appear.

This is OpenAI API reasoning, NOT the Microsoft Copilot Think Deeper feature.
It analyzes public RSS headline metadata, NOT full articles. Results explicitly flag uncertainty.
The API can incur usage charges. A scheduled workflow can run late. The public website
will expose the AI analysis: do not send internal Nitto material to this workflow.
The workflow avoids API charges when no new headlines are found, but an initial run may cost money.
