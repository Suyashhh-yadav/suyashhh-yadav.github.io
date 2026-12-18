GA4 PORTFOLIO TRACKING SETUP

Measurement ID: G-MKCDEQNK1G

WHAT THIS INSTALLS
- One shared Google Analytics 4 script across homepage + four case-study pages.
- Optional analytics consent notice (Accept / Reject).
- A Privacy & Analytics page.
- Custom events: resume_click, github_click, case_study_click, case_study_view,
  contact_click, contact_form_submit, dashboard_preview_click.
- Uses GA4 default page_view. GA4 Enhanced Measurement can also record file_download,
  outbound clicks and scrolls when enabled in the GA property.
- Analytics JS is not loaded until the visitor opts in. No fingerprinting or PII is sent to GA4.

INSTALL
1. Extract the ZIP into your portfolio repository root (the folder containing index.html).
2. Run: python apply_ga4_tracking.py
3. Verify: git diff --check && git status --short
4. Open index.html and each of the four case-study pages.
5. Confirm the consent notice appears. Choose Reject; navigate pages and confirm the choice persists.
   Then use Privacy & Analytics > Change analytics choice and Accept.
6. Deploy the update to GitHub Pages.
7. In Google Analytics, open Reports > Realtime. After accepting analytics on the live website,
   look for the visit. Google notes collection may take up to 30 minutes to begin.

GOOGLE ANALYTICS SETTING
In Admin > Data streams > your Web stream, confirm Enhanced Measurement is enabled.
For this portfolio, Page views, Scrolls, Outbound clicks and File downloads are useful.
The custom events listed above are sent separately by this script.

IMPORTANT
- Tracking starts only after the visitor accepts analytics.
- If someone rejects, no Google Analytics tag is loaded for that browser.
- GA4 does not reveal the visitor's name or LinkedIn profile.
- Do not add names, emails, LinkedIn URLs, contact-form contents, or other direct identifiers
  to GA4 event parameters or UTM query strings.
- Use anonymous UTM labels for outreach links, e.g.
  ?utm_source=linkedin&utm_medium=outreach&utm_campaign=portfolio
- Local testing before deployment will not create useful public data. Verify after publishing
  on your GitHub Pages domain.
