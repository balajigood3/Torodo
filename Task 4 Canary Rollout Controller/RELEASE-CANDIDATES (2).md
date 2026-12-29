# kathavan-api 2.16.0 release candidates (fictional)

Production today runs 2.15.0. It is the baseline in every rollout.

All four candidates contain the 2.16.0 work: Odia and Assamese language packs, new series
cover sizes, and a library update for the JSON encoder. Three of them also carry one
extra change that a team wants to ship in the same release.

| Candidate | Extra change | Owner | Release notes say |
|---|---|---|---|
| 2.16.0-rc1 | none (only the 2.16.0 work) | Lipsa | No change in behaviour expected. The first minute after a start can be slow while caches fill. |
| 2.16.0-rc2 | Search: new ranking query that boosts series in the listener's language | Search team | No change in behaviour expected. |
| 2.16.0-rc3 | Playback: new token check for the Android app's offline downloads | Mobile team | No change in behaviour expected. |
| 2.16.0-rc4 | Catalogue: in-process cache for series pages, to cut database reads | Lipsa | No change in behaviour expected. |

"No change in behaviour expected" means: none of these candidates announces an expected
change in error rates (such as "more 4xx on /v1/upload"). If a candidate had one, it would
be passed to the controller with --expected, for example --expected 4xx:/v1/upload.

To start the local platform with a candidate as the canary:

    python platform/run_local.py --canary 2.16.0-rc1
