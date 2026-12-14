# Supplement: git re-read of the 12 repositories the API could not read (14 Dec 2026, 03:05 to 03:06 UTC)
Method: anonymous shallow git clone through the session proxy (gh api answered 403 for these repositories; attaching them with credentials was refused in this session). Gives default branch heads, commits since the cutoff, branches and pull request refs; no PR state, reviews or workflow runs.
openamrobot-manifest 9681dafeffd4a8ee7b77b2973afa5b166b2827af 2026-12-07T00:49:20+01:00 03:05:46Z
openamrobot-interfaces 3e2bee2f53619403edc99b976518fcedd877196e 2026-12-07T00:45:45+01:00 03:05:47Z
openamrobot-ui 185d6a2078e30b927adfbe220f1b8e1f886b2fe3 2026-12-12T16:48:09+01:00 03:05:48Z
openamr-platform-fw 7455e0af1cd51cd3cfdfe8ad2e2523663dfac7b0 2026-12-13T12:32:35+01:00 03:05:48Z
openamr-upperbody-fw 43def4477c179ba436afe3ce0cda2279f5dd12bb 2026-12-13T12:24:21+01:00 03:05:49Z
openamrobot-embodied-ai 32f056016dd4b77d010c396d35e1422a41c120df 2026-12-12T11:42:02+01:00 03:05:49Z
openamrobot-release 5f749907b72b4bd2235d470c78d52bf513c320a4 2026-12-12T03:04:14+01:00 03:05:49Z
openamr-upperbody-hw 464e3bc8c1a3c8a65776c49f6a6345408d74e042 2026-12-07T00:47:29+01:00 03:05:50Z
openamr-platform-hw 54ebd606e50236dd448776f159b2a7448c95406f 2026-12-07T00:46:47+01:00 03:05:53Z
openamrobot-manipulation 13565a5ab7994a1be60f56587d5632a932970959 2026-12-07T00:45:24+01:00 03:05:54Z
openamr c6527193397d490e0c771ba13f8af92a17137d9b 2026-11-29T02:14:21+01:00 03:05:57Z
openamrobot-comm a332dccf4259b1d28be84649e92cef231b21c518 2026-11-29T02:12:16+01:00 03:05:58Z
Commits since 2026-12-08 03:52 UTC: platform-fw 2 (#93 CODEOWNERS, #76 CI host-test runner/C harness/cppcheck), upperbody-fw 1 (#24 CODEOWNERS), embodied-ai 1 (merge of #15 Gym foundations), release 1 (#14 CI pins), ui 5 (#55, #83, #86, #87, #89); others 0.
Verification 3: manifest PR 30 head c1c7be4 (refs/pull/30/head = branch release/v2.0.0-rc.2-working-pins), adds releases/v2.0.0-rc.2.repos pinning platform-sw 27fb05b, upperbody-sw 24edb9e; main still 9681daf: not merged.
Verification 4: upperbody-fw 43def44 tree = .github/CODEOWNERS, PULL_REQUEST_TEMPLATE.md, dco.yml, workflows/repository-quality.yml, CONTRIBUTING.md, LICENSE, LICENSING.md, NOTICE.md, README.md: no lift controller source.
Release tags: v0.0.1, v2.0.0-rc.1 only.
audits: cloned (private, head 147918990c0d), used as evidence only.
