# Dependency integrity review

Reviewed December 13, 2026, America/Chicago. This is a bounded local publication
review, not a host-forensics report or a fresh Azure attestation.

## HashiCorp incident and retained artifacts

The [December 11 HCSEC-2026-64 update](https://discuss.hashicorp.com/t/hcsec-2026-64-security-update-regarding-hashicorp-ci-systems-updated-december-11-2026/78844)
states that self-managed Terraform is outside the HCP Terraform incident scope
and that official Terraform releases and HashiCorp-maintained Azure provider
releases were verified authentic. This repository uses Azure Blob backends,
not HCP Terraform. Continue using official distribution channels, reviewed
dependency locks and explicit upgrades; do not automatically upgrade during
the investigation.

The coordinator's private integrity records report that the Terraform 1.15.2
Windows binary matches the official archive whose digest matches the official
TLS-delivered checksum manifest. The cached AzureRM 4.81.0 provider directory
matches a previously reviewed lock-file h1 digest. Seven candidate provider
locks consistently select the official HashiCorp AzureRM 4.81.0 provider, with
two h1 and twelve zh entries each. These comparisons do not constitute fresh
detached-signature verification or independent recovery of signing trust.

The coordinator also verified retained Gitleaks 8.24.3 and actionlint 1.7.12
archive checksums and executable/archive equality, plus all eighteen cached
Windows producer artifacts against their reviewed lock. Security's literal
search of candidate code, infrastructure, tests, docs and evidence found no
matches for the bulletin's five indicators. This does not inspect runtime
connections, private logs or historical host activity and cannot prove absence
of compromise. Coordinator-reported redacted history/current-source Gitleaks
scans passed; secret scanning is not a malware detector.

## Producer platform locks

The Windows lock targets CPython 3.12 on Windows x86_64. The separate
[Linux lock](../../scripts/producer/requirements-linux.lock) targets CPython
3.12, Linux x86_64 and glibc 2.28 or newer. Security independently compared all
eighteen Linux artifact names, versions, byte lengths and SHA-256 digests to
the retained official PyPI metadata, downloaded wheel bytes and lock entries.
All matched. No packages were installed or imported for that review. Hashes
establish artifact identity relative to those records, not package safety or
runtime compatibility. The coordinator owns subsequent installation and test
results. Other interpreters, architectures and operating systems need their
own reviewed artifact selection; do not silently fall back to source builds.

## Open publication and execution gates

The Security workflow now selects Python 3.12.10 and installs Checkov 3.2.495
through a [94-package Linux hash lock](../../security/requirements-linux.lock)
with `--require-hashes --only-binary=:all:`. Security independently compared
every selected version, lock digest, downloaded wheel digest/length and retained
official PyPI artifact record: all 94 matched. The Data specialist's independent
wheel-METADATA audit reports 516 marker/extra dependency edges evaluated for the
Linux target and a complete closure. This prepares the fix for the former
unbounded transitive-resolution gap. Linux CI run `49205305402`, Security job
`151372089590`, subsequently installed the hash-locked closure successfully and
executed the offline identity/workflow tests, semantic controls, scanner canaries
and Gitleaks stages. The required Security job failed when the full Checkov
baseline returned exit 1. Its logs do not establish Linux finding counts; the
27 passed / six failed / nine skipped report remains the separate local Windows
result. The Linux validation and producer jobs passed in run `49205305410`.
See the [cross-device evidence record](../../evidence/development/cross-device-readiness.md)
for runner-setup history and exact outcome limits. No package safety,
vulnerability-free status or universal-platform
support follows from a complete hash lock. Do not remove hash enforcement or
fall back to source builds if installation fails.

The full Terraform scanner baseline still includes six unsuppressed Phase 2
ingestion findings documented in the [exception register](../../security/SCANNER_EXCEPTIONS.md).
The required Security check must remain red until explicit scoped disposition
and validation are completed. A draft publication may disclose these failures;
it must not weaken branch protections, copy bootstrap exceptions into workload
resources, or claim scanner-clean status. Draft publication does not authorize
merge, workflow enablement, Azure writes or Phase 2 deployment.

Phase 1's accepted MTP grants are recorded in its
[acceptance report](../../evidence/phase-01/ACCEPTANCE.md); this dependency review
does not reopen that resolved lab exception or recertify its present state.
