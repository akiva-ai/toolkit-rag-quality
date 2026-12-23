# Security policy

## Supported versions

| Version | Supported |
| ------- | --------- |
| 1.0.x   | Yes       |
| < 1.0   | No        |

Security fixes are released as patch versions of the latest minor release.

## Reporting a vulnerability

Please do not report security problems in a public issue, pull request or
discussion. Report them privately through GitHub: open this repository's
**Security** tab and choose **Report a vulnerability**
(<https://github.com/AKIVA-AI/toolkit-rag-quality/security/advisories/new>). Include:

- what the problem is and its impact;
- steps or input files to reproduce it;
- the affected version or commit.

We aim to acknowledge a report within 7 days and ask for up to 90 days to
release a fix before public disclosure. We credit reporters who want to be
credited.

## Guidance

- Treat corpora, queries, and retrieved results as untrusted inputs.
- Run in sandboxed CI when testing untrusted content.

## Known advisories

CI runs `pip-audit` over the package with every optional extra installed. Advisories it ignores are listed here; each is re-checked by the date shown and removed once a fix is available.

| Advisory | Package | Reaches you through | Status | Re-check by |
|---|---|---|---|---|
| CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9) | `pillow` <= 13.0.0 | `llamaindex` extra: `llama-index-core` requires `pillow` | No fixed `pillow` release exists. Not exploitable through this package: `toolkit_rag_quality` never imports `PIL`, and `llama-index-core` (0.14.26) does not use `ImageMath`. | 2027-01-05 |

CVE-2026-137940 is a crash (denial of service) in `ImageMath` integer division and modulo on a crafted mode-`I` image. If your own code runs `ImageMath` on untrusted images, follow the upstream advisory and upgrade `pillow` as soon as a fixed release ships. When one does, the `llamaindex` extra will gain a floor pin on it and the ignore will be removed.
