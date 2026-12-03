---
name: seo-metadata
description: Use when adding page metadata, titles, Open Graph tags, robots or sitemap settings to the AI ACTION Next.js app. Only the public landing page is indexable; every authenticated route is noindex and no student data ever appears in metadata.
---

# SEO and metadata

This is a private support platform. **Search visibility is a non-goal** except for the public landing page. (The vendor `nextjs-seo-metadata` skill was deliberately not installed: it would flag our noindex policy as a defect. See `docs/tooling.md`.)

## Rules

1. **Landing page only** (`app/(public)/page.tsx`): `generateMetadata` (or static `metadata`) with title, description, `metadataBase`, and a generic OG image (logo + tagline). It contains no screenshots of real-looking student data.
2. **Root layout default is noindex:**
   ```ts
   export const metadata: Metadata = {
     title: { default: "SMART Wellbeing & Belonging", template: "%s · SMART Wellbeing" },
     robots: { index: false, follow: false },
   };
   ```
   The landing page overrides with `robots: { index: true, follow: true }`. Every route under `(student)`, `(staff)`, `(pat)`, `(exec)`, `(admin)` and `/login` inherits **noindex**.
3. **No student or case data in metadata**: no names, case IDs, department of a case, mood or summary text in `<title>`, OG/Twitter tags, or `generateMetadata` output. Titles are generic ("Case", "Your hub", "Chat").
4. `robots.ts`: allow `/`, disallow `/student`, `/staff`, `/exec`, `/admin`, `/api`. Add `X-Robots-Tag: noindex` on `/api/*` responses from the proxy.
5. No `sitemap.ts` beyond the landing page. Don't add analytics/tracking scripts to authenticated routes.
6. Use the fictional institution name on screen ([D-12](../../../../docs/decisions.md#d-12)), with no real university branding in OG images.

## Checklist

- [ ] Root layout `robots: { index: false }`; only the landing page overrides
- [ ] No dynamic metadata reads student or case data
- [ ] `robots.ts` disallows all portal paths and `/api`
- [ ] OG image is generic and synthetic
