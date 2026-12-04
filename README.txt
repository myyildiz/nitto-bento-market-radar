PUBLIC-SAFE MARKET RADAR EXTENSION

This is an add-on, not a complete site replacement. It adds sector-wide public monitoring for Raw Materials Trend and Application Follow-up, without exposing the Nitto Bento customer list.

1. Upload public_market_topics.json and market_topics_scan.py to your repository root.
2. In the existing .github/workflows/radar.yml, add the following step after the existing RSS and official press scan steps, before git add/commit:
   - name: Monitor raw materials and application sectors
     run: python market_topics_scan.py
3. Keep data.json in the existing commit step. Commit and manually run Actions.
4. In index.html, update the navigation labels and category routing to use Raw Materials Trend and Application Follow-up. This package does not overwrite your existing site, since that risks losing existing UI improvements.

SECURITY: Your supplied Industrial and Hygiene customer names are potentially confidential customer-list information. DO NOT put them in the public GitHub repository, Pages site, public JSON, browser JavaScript, GitHub logs, or a public ZIP. Nitto's internal policies require appropriate classification and authorization before disclosure. For company-specific monitoring, use a private, IT-approved backend with encrypted configuration and access-controlled results. The public dashboard should show only public-source sector developments, with no labels implying a company is your customer.

No paid AI. Headlines are discovery leads, not verified summaries. Dates come from source RSS when available; N/A otherwise. Historical coverage is not guaranteed.
