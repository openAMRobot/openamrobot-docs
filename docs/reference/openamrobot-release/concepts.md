---
title: Release concepts
description: How OpenAMRobot product releases are built from several repositories, what is frozen, and how to read the version table.
---

<section class="oamr-hero oamr-hero--compact"><div><span class="oamr-status oamr-status--experimental">Experimental</span><h1>How releases work</h1><p>One frozen, checksummed archive for a platform that lives in many repositories.</p></div><img src="https://avatars.githubusercontent.com/u/175850144?v=4" alt="OpenAMRobot logo"></section>

## For

Anyone who needs to reproduce, study or cite a specific state of the OpenAMRobot platform, rather than the moving `main` branches.

**When you finish:** you will know what a product release contains, why component tags are only a convenience, and which versions exist and which are still planned.

**Applies to:** the process described in the [`openamrobot-release`](https://github.com/openAMRobot/openamrobot-release) repository README.

## The idea

OpenAMRobot is developed across several repositories. A GitHub source archive covers only one repository, and the archive of the release repository contains only the release builder. So the official product-level release is a custom archive, built by `openamrobot-release`, that combines the participating repositories.

According to the repository README:

- Each release is a GitHub release in `openamrobot-release`. It carries an immutable source archive of every component repository.
- A `MANIFEST.json` records the exact commit and archive checksum of each component. `checksums.sha256` covers every file.
- A published release is never edited. A correction is a new release.
- `main` in a component repository is never a release.

## Component tags are for navigation

Component repositories carry a tag with the release version, on the commit that `MANIFEST.json` records. The tags let you open a component at its release state. If a component tag and the release archive ever disagree, the archive is authoritative.

The README notes that the `v0.0.1` component tags were added on 6 October 2026, after the release, and that they point to the commits recorded in the `v0.0.1` manifest.

## Versions

| Version | Status | What it is |
| --- | --- | --- |
| `v0.0.1` | **Released** (11 July 2026) | The first public platform release: the existing robot. |
| `v2.0.0-rc.1` | **Published 29 November 2026 (pre-release)** | A pre-release candidate for OpenAMRobot 2.0: a Digital Twin release, software and simulation only. The README listed it as planned for 20 November 2026; it was tagged on 28 November and published on 29 November 2026. Pre-releases are published as GitHub pre-releases. |
| `v2.0.0-rc.2` | **Not published** | The next release candidate: target 18 December 2026 (owner plan of 5 December 2026), conditional on its gates. A draft manifest with working pins is an open pull request ([openamrobot-manifest #30](https://github.com/openAMRobot/openamrobot-manifest/pull/30)). Firmware for the 2.0 hardware is not on a default branch, and nothing in rc.2 is proven on a moving 2.0 robot. |
| `v2.0.0` | **Not published** | The planned 2.0 final release, after physical integration, testing and acceptance. The README lists 18 December 2026; the owner plan of 5 December 2026 gives 22 January 2027 as the target and 18 December 2026 as the target of rc.2, and the README and the decisions register are not yet updated. |

Checked again on 14 December 2026 through the API: no new release; release main is 5f74990 (release #14 merged 12 December 2026, pinned release actions and failure diagnostics); the rc.2 qualification pull request [openamrobot-release #26](https://github.com/openAMRobot/openamrobot-release/pull/26) is still a draft with all gates Pending; manifest #30 is not merged (git read). Checked on 8 December 2026: the GitHub releases list of `openamrobot-release` shows `v0.0.1` and the pre-release `v2.0.0-rc.1` (published 29 November 2026). Planned dates can move, so the repository README and its releases page are the record, not this table.

The `v2.0.0-rc.1` candidate builder exists in the repository and builds from exact commit SHAs. Its own documentation says the candidate is dated 2026-10-19 and that final component acceptance is pending. A candidate build is evidence that sources can be reproduced. It is not evidence that the robot works or is safe.

## What a release does not prove

- A checksum detects corruption. It is not a signature and it is not approval of the release.
- Bundling source does not validate package builds, firmware, robot operation or physical safety.
- Build-time downloads of upstream dependencies are not locked by the source bundle.

## Next step

[Set up and verify a release build](setup.md), or look up the [files and outputs](reference.md).
