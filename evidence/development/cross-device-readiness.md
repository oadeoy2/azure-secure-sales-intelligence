# Cross-device development readiness

Status: **Implemented / locally tested, with a failing security baseline**. This is a credentialless code/test handoff for a clean reviewed checkout, not deployment readiness. Six Checkov findings remain unsuppressed and blocking. The intended PR is a **draft, not merge-ready**. Local Windows passes and verified Linux wheel artifacts do not establish Linux/Cloud runtime success; the new Linux CI result is pending.

## Recording scope and time

Client date: **December 13, 2026, America/Chicago**. The clock observation when this record was started was **2026-12-14 03:06:59 UTC**, or **December 13, 2026, 9:06:59 p.m. America/Chicago**. This is a recording/checkpoint time, not a reconstructed start/end time for every command. Results below are reported by the executing coordinator/specialists unless expressly identified as this author's read-only review.

This task performed no fresh Azure deployment, RBAC, resource/state inspection, billing query, event send or Capture read. Historical phase evidence is historical, not a current cloud-health/billing/permission assessment. No merge, paid-service activation or live identity workflow is authorized by passing these offline checks. Use the current [handoff](../../HANDOFF.md) and [development guide](../../docs/development/CODEX_CLOUD.md) at the reviewed commit, with the repository's approval gates intact.

## Integrity checks actually completed

The coordinator reported zero Gitleaks findings in Git history and in an initial redacted scan of **174 publication candidates**, with zero forbidden private paths in that candidate set. That is a scoped publication scan, not proof that every later edit or the whole workstation is clean. Recheck the final staged/publication manifest after changes; never publish `.local/`, `.private/`, credentials, Terraform state/plans, real variable files or raw private evidence.

Terraform **1.15.2** was checked against the official HTTPS-served versioned checksum manifest: the verified Windows ZIP's extracted executable matched the installed executable. Cached AzureRM **4.81.0** package content matched the reviewed lock's Go-directory `h1` digest. Retained Gitleaks **8.24.3** and actionlint **1.7.12** release ZIP/checksum material and the corresponding executable bytes also matched. These are artifact/content integrity checks; no fresh detached GPG-signature verification or global host-forensics conclusion is claimed.

For the existing CPython **3.12.10 Windows x86-64** producer environment, all **18 cached wheel hashes** matched its reviewed Windows lock and **776 installed files** matched wheel RECORD entries. `pip check` exited **0**. This confirms the checked artifacts/files and declared dependency compatibility, not every unrecorded host file or a portable Windows virtual environment.

The separate CPython 3.12 **Linux x86-64, glibc >= 2.28** lock preserves the same **18 package versions**. Selected Linux wheel SHA-256 and size were checked against official PyPI metadata and downloaded bytes; Security independently reviewed that artifact selection. No resolver upgrade or source-build fallback was used. This does **not** mean those wheels have executed successfully on Linux. The Windows lock remains separate.

The scanner's previously open transitive-artifact gap is now **prepared and independently reviewed**, not runtime-proven: `security/requirements-linux.lock` records **94 exact versions** from the existing scanner environment, with **516 Linux marker/extra dependency edges** audited and all 94 selected official wheel SHA-256/size checks passing independent Security review. No package-version upgrade was introduced. The security workflow now selects Python 3.12.10 and hash-checked binary-only installation from that lock. Linux installation/runtime results remain pending.

Producer and scanner locks require **separate virtual environments**. Their exact pins differ, including certifi; combining/sequentially installing them into one environment would replace a reviewed pin. SRE identified that documentation P2, and Platform corrected the guide to separate `.local/producer-venv` and `.local/scanner-venv` with the corresponding interpreter/activation paths. Read-only re-review confirmed the correction.

## Current test outcomes

The existing Windows environment passed **52 offline SDK/producer/Capture tests**. These use fake transports and synthetic local Capture material; they do not send events, obtain live credentials or verify real ADLS Capture. The workflow-security suite passed **13**, existing OIDC smoke mocks **14**, access mocks **12**, and budget configuration tests **12**. Those mocked OIDC results are not a new live authentication run.

Three documented standard-library first-session subsets were also reported passing on Windows: event generation **12**, fake-ledger accounting **8**, and reconciliation **8**. They are a **subset** of the broader test result, not 28 additional independent cases to add to 52. They establish a useful no-download starting point; they are not Linux execution evidence.

The security harness's semantic guards/canaries passed: **14 Blob-audit mutations**, **25 Bronze-audit mutations**, **12 state-profile mutations**, **14 initial-CMK frozen-clock cases**, named TLS positive/negative fixtures and Gitleaks history/source/generated-canary checks. These passing subchecks do **not** make the overall harness green.

**Overall Checkov baseline: FAIL**, with **27 passed, 6 failed, 9 scoped skipped, 0 parsing errors and 38 resources**. No new suppression or soft-fail was added. The sanitized standalone report identifies these six findings on the Bronze ingestion module:

- `CKV_AZURE_59`: storage public-access posture control, `module.ingestion.azurerm_storage_account.bronze`.
- `CKV_AZURE_33`: Queue service read/write/delete logging, the same storage account.
- `CKV_AZURE_206`: storage replication, the same storage account.
- `CKV2_AZURE_33`: private-endpoint configuration, the same storage account.
- `CKV2_AZURE_1`: customer-managed encryption, the same storage account.
- `CKV2_AZURE_21`: Blob read logging, `module.ingestion.azurerm_storage_container.bronze`.

The actual source is [infra/modules/ingestion/main.tf](../../infra/modules/ingestion/main.tf), storage lines **55-87** and container lines **90-94** at this checkpoint. Some graph-check report paths flatten to `main.tf`; use the module/resource address and source rather than assuming a root-level file exists. These are reported control findings, not six proven exploit paths. Passing modern audit semantic checks does not erase a failing legacy graph check. The next scoped task must distinguish actual risk, control equivalence and applicability, with independent review and human decisions before any exception or redesign. Do not call the baseline clean or the draft merge-ready.

The first Terraform formatting check exited **3**. After a format-only alignment correction to one mock test file, formatting and the coordinator's final isolated validator **passed for 12 root/module directories**, including **11 bootstrap mock runs**. Initialization used `-backend=false` with reviewed read-only dependency locks; no live backend or resource plan/apply was invoked. The final isolated Phase 2 validator also passed **six ingestion and eight access mock cases**, as reported by Platform. Registry downloads are network activity even when Azure is not contacted. Do not use live backends, `init -upgrade`, lock regeneration or infrastructure writes to repair local validation.

Both validators were subsequently hardened to use a **fresh empty `TF_CLI_CONFIG_FILE`**, strip inherited dev-overrides/global cache/reattached-provider and identity/command-override settings, and use an empty Azure CLI profile. Security reviewed that P2 correction. Platform reported final corrected-helper passes for **12 Phase 1 directories / 11 bootstrap mocks**, and **six ingestion / eight access mocks**. SRE also flagged the Phase 2 helper's generic six-case floor as insufficient for the eight-case access suite. Platform added per-suite minima; SRE independently confirmed ingestion >=6/access >=8 with zero failures/errors/skips, and Platform reported an offline regression rejecting a truncated six-case access result. Both P2 findings are resolved; these execution results are specialist-reported, not this author's reexecution.

## Cross-device/runtime limits and publication gate

The new `producer-linux` job is configured for credentialless Ubuntu 24.04 / CPython 3.12.10, hash-checked binary wheels, `pip check` and the offline producer/Capture suites. **Actual Linux execution is pending** until the coordinator reports the GitHub run/job and conclusions. A configured job or Windows pass does not change that status. Cloud/VS Code environment creation, setup, authentication and network rules have not been exercised by this record.

The reviewed Linux Terraform installer verifies both archive and extracted binary hashes before isolated installation; its documented verification does not claim a fresh GPG signature check. Manual setup still needs explicit approved package/registry destinations and matching OS/CPU/runtime. Do not transfer laptop environments, cached credentials, ignored helpers or raw state into another device/Cloud task.

SRE independently reviewed `docs/development/CODEX_CLOUD.md` against the current installer, workflows, locks and the initial subset imports: no actionable accuracy/reproduction finding was identified. This was a read-only source/document review, not execution of Linux setup or validation of live Cloud behavior. Root owns the final HANDOFF/PLANS scope and publication manifest. A different agent must review this evidence record before release.

The later scanner-lock refresh required the separate-environment correction described above; that re-review passed. SRE also read the ignored private cross-device teaching lesson and found no actionable accuracy issue. That private lesson/index is outside this evidence/publication set and is not copied here.

A feature-branch push and draft PR are the authorized publication boundary. Do not merge, weaken protections or dispatch a live plan/apply/identity workflow. Required security is expected to remain **failing** until the six findings are resolved in a separately scoped change; the handoff's next engineering task is that remediation/review, not deployment. The initial 174-candidate secret scan is a historical snapshot, not a claim about the evolving final manifest (currently reported as 182 files, with final audit pending). Final commit, manifest audit, Linux job outcome and required-check conclusions remain pending. This file is frozen at the local-readiness checkpoint for manifest review; a later scoped evidence update must record actual publication and CI results.
