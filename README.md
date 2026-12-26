# Fushui public product directory

[Home](https://fushui1.github.io/) · [Chrome & Edge](https://fushui1.github.io/extension-studio/) · [iOS](https://fushui1.github.io/ios/) · [Mac](https://fushui1.github.io/mac/) · [Combined sitemap](https://fushui1.github.io/sitemap.xml)

## Ownership and stable links

This repository publishes the root of main with .nojekyll. The sibling extension-studio repository publishes main /docs into /extension-studio/. Keep these two checkouts next to each other. The generator reads only public catalog files and the generated extension sitemap. The website works without scripts. Search runs locally and sends no queries to a server.

| Area | Product overview | Support & privacy |
| --- | --- | --- |
| Browser | /extension-studio/{slug}/ | /extension-studio/support/#{slug} and /extension-studio/{slug}/privacy/ |
| iPhone | /ios/{slug}/ in English and /ios/{slug}/{lang}/ otherwise | /ios/{slug}/{lang}/{support or privacy}/ including en |
| Mac | /mac/{slug}/ in English and /mac/{slug}/{locale}/ otherwise | /mac/{slug}/{support or privacy}/ in English, append {locale}/ otherwise |

The iOS keys are en, de, es, pt-br, ja, fr and it. The non-English Mac keys are de-DE, ja, fr-FR, es-ES, pt-BR, zh-Hant and ko. Preserve case, order and all previous addresses. The new overview is suitable for marketing. Never replace a store support or privacy URL with the overview. A renamed product retains its paths by default. If a migration is separately requested, inventory store, binary and payment links and preserve service at all prior paths.

## Add an app

1. Create one public JSON file under content/ios or content/mac. Use a unique, stable lowercase slug as its filename. Follow batchpetal.json or commaloom.json for field names. Set name, then supply every locale in tools/build.py. Keep localized title, subtitle, description, example and both help documents. Use a separate paragraph for the real free limit and Pro behavior. The optional top-level store field accepts a verified, live apps.apple.com product URL. Omit it until public.
2. Edit support and privacy as trusted, reviewed public HTML fragments. Include actual steps, a reproducible sample, recovery instructions, contact, data handling, permissions, cloud, deletion and export limits as applicable. Check email subjects and policy dates. Use five task captions for iOS. Add localized Mac troubleshooting to content/mac-help.tsv or directly to each support body. Keep localized headings and the real support address. Never copy internal review packets into the public tree.
3. Supply the actual app icon as /{platform}/assets/{slug}.png and sample-only screenshots as {slug}-{locale}.webp. Use en-US as the required fallback, with the actual screenshot language shown. Prefer native localized phone and desktop views. Strip metadata and check for private content. Keep the entire product readable on mobile with scripts off.
4. Add one row in content/examples.tsv with slug, an English question, a worked example, a way to check the result and a screenshot description. Add a genuine connection to RELATIONS in tools/build.py. Review the examples and links in each language. Never invent availability, reviews, prices or claims.
5. For extensions, follow the sibling README. Its build emits docs/catalog.json. Copy that file to content/extensions.json when the extension catalog changes. The host links to product and guide paths. Check both trees before publishing either one.

## Build and release

Use Python 3.10+ with lxml for validation. The browser check uses Playwright and Chromium. Run from this repository. If changing the extension catalog, run the sibling Node build first with its source checkouts available.

```sh
(cd ../extension-studio && node build.mjs)
cp ../extension-studio/docs/catalog.json content/extensions.json
python3 tools/build.py
python3 tools/check.py
evidence=$(mktemp -d)
node tools/layout.cjs "$evidence"
python3 tools/origin.py > "$evidence/origin-before.tsv"
python3 tools/check.py --lock
git diff --check
git status --short
```

For Apple-only updates, start at tools/build.py with the deployed extension checkout. Review both diffs, including any regenerated extension fixtures. A changed homepage design can refresh assets/catalog.png with node tools/social.cjs. Inspect the result. Do not commit evidence or local paths. The lock covers public pages, verification files, archives, sitemaps and artwork. The checker rejects removals before adding new paths. Keep old /ios/assets/site.css for older clients.

The root, platform directories, product pages, support pages and existing iOS policies use self-canonicals. Mac policy pages keep their previous noindex directive. Browser demo and review routes and error pages are excluded from sitemaps. The combined sitemap lists only eligible pages. Every locale group needs reciprocal alternates and an English x-default. Test the keyboard, language switch, search reset, contact and store links manually. A successful build alone does not establish search inclusion.

After an authorized push to each changed main, verify Pages built the expected SHAs with HTTPS enforced. Repeat both checks below and inspect any failure. tools/live.py records both the canonical path and the actual request URL if a cache retry was necessary. Recheck bare paths after cache expiration. Keep a copy of results outside both public trees.

```sh
python3 tools/origin.py > "$evidence/origin-after.tsv"
python3 tools/live.py "$evidence/live.tsv"
```

Follow AGENTS.md for the sole approved origin and GitHub-managed www exception. The matrix covers first hops, encoded queries, working pages and genuine 404s. Never bypass certificate validation. Restore by reverting the faulty change and rebuilding, while retaining any newly issued URLs.

## Search Console

Use the HTTPS URL-prefix property for the entire host, https://fushui1.github.io/. Submit https://fushui1.github.io/sitemap.xml there. The combined sitemap includes the Browser Tools Studio paths. Keep the project sitemap available for existing references. No separate project property is required.

Preserve googlea03c27d9bdf05ed5.html at the host root and under /extension-studio/. The root file maintains ownership. The project file preserves an existing public URL. Check both files and the robots.txt sitemap declaration on every build. Keep reports and account data out of both Pages repositories.

## Support and privacy before a product launch

For an iOS app with no marketing page, use content/ios-help/{slug}.json and ios/assets/{slug}.png. Follow chordharbor.json. Supply the seven iOS locales and Simplified Chinese (zh-Hans at zh-hans). Both documents need a title, body and contact section in each language. Include sample tasks, recovery, subscription terms and app-specific privacy details. Keep email support and website hosting separate from in-app data practices.

Only the support and privacy routes exist for these entries. The iOS directory links to both and each document switches among all eight languages. Leave store and overview URLs empty until available. When adding an overview, retain all sixteen URLs, their language switch and their lock entries. The normal overview generator alone covers only seven languages.
