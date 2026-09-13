# Frontend Prototype Smoke Test

## Links to test
- `pages/index.html`
- `pages/services.html`
- `pages/projects.html`
- `pages/project_detail.html?id=project_01`
- `pages/journal.html`
- `pages/article.html?id=article_01`
- `pages/contact.html`
- `pages/thank_you.html`

## Functional checks
1. Header/footer injection
   - Expected: Header and footer render on every page.
2. Projects filter panel
   - Expected: Filter checkboxes and search update grid; empty state shows when no matches.
3. Project detail modal
   - Expected: Clicking gallery images opens lightbox modal; close button works.
4. Save to inspiration
   - Expected: Clicking save shows confirmation and stores ID in localStorage `saved_projects`.
5. Share link
   - Expected: Clicking share copies URL and logs analytics event.
6. Journal search and topic chips
   - Expected: Search filters articles; topic chips filter by topic.
7. Article TOC highlight
   - Expected: TOC link highlights as you scroll sections.
8. Contact multistep form
   - Expected: Steps advance/back and validate required fields.
9. Thank you redirect
   - Expected: Submit sends to `thank_you.html`.
10. Analytics log
    - Expected: Events are stored in localStorage `analytics_log`.
