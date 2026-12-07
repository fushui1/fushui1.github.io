# GitHub Pages origin

The sole public origin is `https://fushui1.github.io`. The root page provides ownership verification and links to Browser Tools Studio. Its product site remains at `/extension-studio/`.

GitHub manages DNS and TLS. The owner's November 30 approval of the GitHub-managed hostname exempts the unmanaged `www.fushui1.github.io` alias from the normalization requirement. Record the observed alias outcome. Enable GitHub Pages HTTPS enforcement and verify the first 301 and Location on the apex HTTP entry, then HTTPS responses for normal and unknown paths. Include an encoded query with `%2B` and `%20`.
