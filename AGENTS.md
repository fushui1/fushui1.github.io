# GitHub Pages origin

The sole public origin is `https://fushui1.github.io`. The root page provides ownership verification and links to Browser Tools Studio. Its product site remains at `/extension-studio/`.

GitHub manages DNS and TLS. The owner's November 30 approval of the GitHub-managed hostname exempts the unmanaged `www.fushui1.github.io` alias from the normalization requirement. Record the observed alias outcome. Enable GitHub Pages HTTPS enforcement and verify the first 301 and Location on the apex HTTP entry, then HTTPS responses for normal and unknown paths. Include an encoded query with `%2B` and `%20`.

## Unified catalog · 2026-12-17

Read README.md before publishing. This root now owns the indexable Fushui directory, search, Apple pages, robots and combined sitemap. Keep the Waffo host verification and direct Browser Tools Studio links. The separate extension-studio project owns its entire existing prefix. Never copy it into this tree.

All existing routes, case, slashes, assets and language orders are permanent. A display name change alone does not authorize a path change. Keep old paths even after a product rename. No destructive clean of the generated folders. Run tools/check.py against the sibling project and extend tools/urls.lock after validation. Never shrink the baseline to make a check pass. Preserve email, multilingual support, privacy and review access. Do not publish review identities, private records, credentials or app source.

Before and after deploy run tools/origin.py. Require one exact HTTP 301 preserving paths and encoded queries to the official HTTPS origin, HTTPS 200 and genuine unknown-path 404. Report the two www observations separately under the recorded GitHub-managed exception. Verify both Pages build commits and use tools/live.py for content checks.
