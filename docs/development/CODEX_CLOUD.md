# Cloud and VS Code development handoff

Use a clean checkout of the reviewed feature-branch commit for local development
and offline tests. This guide does not authorize Azure access, event sends,
Terraform plans against a live backend, deployment, GitHub settings changes or
merge. Start with [HANDOFF.md](../../HANDOFF.md), [PLANS.md](../../PLANS.md),
[AGENTS.md](../../AGENTS.md) and the [engineering workflow](../agents/WORKFLOW.md).
Repository files and explicit evidence carry the handoff; a previous chat or
an ignored laptop directory is not a reproducible dependency.

## Select the right environment

The current [Cloud environments guide](https://learn.chatgpt.com/docs/environments/cloud-environments)
describes reusable environments, installation instructions and task workspaces.
The older [Codex environment URL](https://developers.openai.com/codex/cloud/environments)
now leads to a legacy guide for integration and review environments. Confirm
which surface is being configured before following its setup instructions.
New tasks and existing tasks have separate saved state; inspect the selected
repository and commit rather than assuming an environment refresh selects this
branch. Ask for the exact tool versions below during environment preparation.
Review installation and network changes separately before publishing a reusable
environment. No environment configuration was created or tested by this guide.

For VS Code on Linux or WSL, use the same checkout, Linux interpreter and commands
below. For VS Code on Windows, use the Windows-specific producer setup documented
in [scripts/producer/README.md](../../scripts/producer/README.md). A VS Code
terminal, a local Codex session and a Cloud task do not share authentication,
installed tools or working files automatically.

Root `AGENTS.md` remains the engineering contract. Inspect
[.codex/config.toml](../../.codex/config.toml) and
[specialist definitions](../../.codex/agents/) when the client supports them.
Their presence does not prove that a surface loads the configuration or exposes
the six specialist roles. Report actual delegation capability; do not claim a
review occurred when no reviewer ran. Cloud documentation distinguishes
repository skills from personal skills, which are not synced from a laptop.

## Credential and network boundary

Begin without Azure credentials, GitHub tokens, outbound cloud identities or a
VPN. Do not transfer `.local/`, `.private/`, `.azure/`, `.terraform/`, state,
saved plans, private variable files, raw evidence, cached credentials or laptop
execution helpers into Cloud. They are neither required by offline tests nor a
replacement for separately approved identity and evidence procedures.

Allowing package hosts is a network decision, not permission to use a service.
Review required registry and download destinations explicitly; keep Azure
management, identity and data-plane destinations inaccessible for this offline
development session. The current Cloud guide
lists Azure CLI identity support separately from ARM/Blob/ADLS OIDC support.
Do not assume that the repository's GitHub Actions federation authenticates a
Cloud task. This handoff requires neither mechanism.

Inspect setup/start instructions before running them. Automatic dependency
discovery must not select newer versions, initialize default Terraform backends
or add credential setup. Keep `WORKFLOW_PLAN_ENABLED` and
`WORKFLOW_APPLY_ENABLED` disabled unless a separate task expressly approves a
change. Publishing code or obtaining passing PR checks does not authorize
dispatch of plan, apply or live identity-test workflows.

## Toolchain and manual preparation

The reproduction target is CPython **3.12.10**, Terraform **1.15.2**, AzureRM
**4.81.0**, Checkov **3.2.495**, Gitleaks **8.24.3** and actionlint **1.7.12**.
Terraform and scanner pins appear in the workflows and security harness;
AzureRM is selected by committed `.terraform.lock.hcl` files. The Security,
`validate` and `producer-linux` jobs select Python 3.12.10 explicitly; this is
not a claim about other hosted runners. actionlint is a local validation tool,
not currently a workflow installation.

Check what is installed before proposing installation:

```bash
python3 --version
CHECKPOINT_DISABLE=1 terraform version -json
checkov --version
gitleaks version
actionlint -version
```

Missing or different tools are a setup blocker, not a reason to upgrade pins.
Use a reviewed installation step with the matching Linux CPU architecture.
Verify Python using its official release verification material, Terraform using
the versioned HashiCorp checksums/signature, and Gitleaks/actionlint using their
versioned upstream release checksums before unpacking executable archives.
Do not pipe a downloaded installer into a shell. The security workflow records
the specific Gitleaks Linux x86-64 archive digest; do not reuse that hash for
another platform. The reviewed [Security Linux lock](../../security/requirements-linux.lock)
preserves Checkov 3.2.495 and its 94-package closure with selected wheel hashes.
It prepares a bounded scanner installation rather than permitting new
transitive resolution or upgrades. Its artifact and dependency audit is recorded
in the [integrity review](../security/DEPENDENCY_INTEGRITY.md). Linux installation
and scanner execution subsequently completed in the bounded CI run recorded
below; the required baseline remains red. Install it only during
an approved setup step, with `--require-hashes --only-binary=:all:`. Do not use
one shared Python environment for the independently reviewed scanner and
producer locks; separate environments avoid silently replacing each other's
dependency versions.

Preparation sources: [Python 3.12.10](https://www.python.org/downloads/release/python-31210/),
[Terraform 1.15.2](https://releases.hashicorp.com/terraform/1.15.2/),
[Gitleaks 8.24.3](https://github.com/gitleaks/gitleaks/releases/tag/v8.24.3),
[actionlint 1.7.12](https://github.com/rhysd/actionlint/releases/tag/v1.7.12)
and [Checkov 3.2.495](https://pypi.org/project/checkov/3.2.495/).
These links are preparation references, not commands to install packages now.

For an explicitly approved Linux **x86-64** Terraform installation, use the
reviewed [isolated installer](../../scripts/dev/install-terraform.sh). It checks
both the archive and extracted binary **before installation**, extracts only the
fixed `terraform` member, refuses existing targets and does not execute the
downloaded binary:

```bash
set -euo pipefail
bash scripts/dev/install-terraform.sh .local/cloud-tools/bin
CHECKPOINT_DISABLE=1 .local/cloud-tools/bin/terraform version -json
```

The archive digest is
`c56ff2bc7e6ce9b3879a50392b03c2ea074b47688bf503ff966c87fb01b2aab8`;
the extracted binary digest is
`679db0a1074a9d5bbbd5407a28c9104fc45bfee600987a8ec81824298264a10b`.
The archive digest was checked against HashiCorp's HTTPS-served versioned
checksum manifest, then the binary digest was calculated from the verified ZIP.
A fresh detached GPG-signature verification was not performed for this handoff.
Other CPU architectures need separately reviewed archives and checksums. Do not
replace constants or existing executables to work around a failed check. The
installer accepts only this repository's `.local/cloud-tools/bin` or a
subdirectory of CI's `RUNNER_TEMP`; it does not alter global PATH. Linux setup
needs Bash, curl, unzip and coreutils. Windows continues to use its separately
verified CLI; this installer deliberately rejects Windows and macOS.

Use a dedicated ignored virtual environment after installation is approved. Its
Linux interpreter would normally be `.venv/bin/python`; activate it explicitly
or use that path. Do not copy a Windows `Scripts/python.exe` virtual environment
into Linux. Python tooling, Git and Bash are sufficient for the first tests;
no Azure CLI, Docker daemon, Kubernetes cluster or external database is needed.

## First session without downloads or credentials

From the checked-out repository root, inspect `git status --short`, the branch
and `git log -1 --oneline`. Record the commit in the task report and preserve
unrelated local changes. Read the handoff before treating any broad README
status as current verification evidence.

These standard-library tests run synthetic generation, fake-ledger accounting
and reconciliation without constructing Azure clients:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/producer -p test_events.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/producer -p test_send_ledger.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests/capture -p test_reconcile.py
```

They are an initial subset, not the complete Phase 2 acceptance suite. Report
commands, actual pass/fail counts and skipped or blocked checks from this
session. Historical Windows results are not Linux execution evidence.

## Validation after approved tooling preparation

Use the reviewed interpreter/environment containing the required dependencies:

```bash
source .local/scanner-venv/bin/activate
python3 security/tests/test_workflow_security.py
python3 security/tests/test_oidc_smoke.py
python3 security/tests/test_oidc_access.py
python3 security/tests/run_security_checks.py
actionlint .github/workflows/*.yml
python3 tests/validate_phase01.py --terraform .local/cloud-tools/bin/terraform
python3 tests/validate_phase02.py --terraform .local/cloud-tools/bin/terraform
```

Prepare `.local/scanner-venv` only in a separately approved installation step:
create it with the verified Python interpreter, then use its own `bin/python`
to install `security/requirements-linux.lock` with
`--require-hashes --only-binary=:all:`. The commands above assume that reviewed
installation has completed; activation does not install missing packages.

OIDC test files use mocked HTTP. Do not run the similarly named workflow helpers
directly with real context: those implement live exchanges and service reads.
The security harness includes positive/negative scanner controls and source
guards, including ingestion audit configuration. Its Git history scan needs the
actual repository history, not an exported source directory without `.git`.

The current readiness review identifies six Checkov failures. Keep their actual
results visible in the draft PR and handoff; do not add suppressions, soft-fail
the scanner or call the baseline clean. A red policy check is a review finding,
not permission to alter cloud configuration or quietly widen this task.

The Phase 1 Terraform helper copies source, locks and the approved bootstrap
mock suite to a temporary directory. The Phase 2 helper separately copies the
ingestion module and privileged access root with their reviewed suites. Both
use `init -backend=false -lockfile=readonly`, validate isolated roots/modules,
and run mock-provider plans only. Each uses a fresh empty Terraform CLI
configuration, removes inherited provider dev-overrides, reattachment and
plugin-cache settings, and isolates an empty Azure CLI profile. No workstation
provider overrides or credentials are needed. The tests reject zero executed
cases, failures, errors and skips rather than accepting an empty green run. Provider
installation can contact the Terraform registry and HashiCorp download hosts
unless a verified cache/mirror is already prepared. Do not call this operation
network-free merely because it never contacts Azure. Registry network access
needs approval or a pre-provisioned cache; missing providers remain blocked.
The committed Linux-compatible provider checksums must remain authoritative.
Do not use `init -upgrade`, regenerate locks, disable TLS verification, initialize
a default/live backend or run an infrastructure plan to make validation pass.

## Linux producer dependencies

[requirements.lock](../../scripts/producer/requirements.lock) explicitly locks
CPython 3.12 **Windows x86-64 installed artifacts**. It includes platform-specific
wheel hashes. It is not a Linux lock, a container build lock or permission to
drop hash checking. [requirements.txt](../../scripts/producer/requirements.txt)
pins direct dependencies only and does not lock their transitive resolution.

The separate [requirements-linux.lock](../../scripts/producer/requirements-linux.lock)
is prepared for CPython 3.12 on Linux x86-64 with glibc **2.28 or newer**.
It preserves all 18 Windows-lock package versions. Each selected Linux wheel's
size and SHA-256 were checked against official PyPI metadata and downloaded
bytes; packages were not installed or executed to prepare that lock. This is
artifact verification, not Linux runtime validation. Independent review and a
Linux test run remain distinct evidence gates.

After approval to prepare that environment, install only binary artifacts with
hash checking, using the reviewed target interpreter:

```bash
.local/producer-venv/bin/python -m pip install --require-hashes --only-binary=:all: \
  -r scripts/producer/requirements-linux.lock
```

Create `.local/producer-venv` with the verified Python interpreter during that
approved setup step, separately from the scanner environment. Activate it with
`source .local/producer-venv/bin/activate` before the full producer tests below.
That command contacts the package registry unless approved wheels are already
available. Do not use the Linux lock for Windows, ARM64, musl/Alpine or another
Python minor version; each needs its own reviewed artifact selection. Preserve
the Windows lock, and stop on missing wheels or hash mismatches without falling
back to source builds or unhashed dependencies.

The complete offline suites, after that preparation, are:

```bash
python3 -m unittest discover -s tests/producer
python3 -m unittest discover -s tests/capture
```

The separate `producer-linux` job in
[the validation workflow](../../.github/workflows/validate.yml) uses Ubuntu
24.04, Python 3.12.10, the reviewed Linux hash lock, `pip check` and these two
suites. It has repository read permission and no Azure identity, environment or
OIDC permission. The existing `validate` job name remains unchanged for required
checks; it installs verified Terraform into an isolated runner directory and
runs the existing temporary-copy validator. Workflow execution results must be
read from the actual PR checks rather than inferred from this configuration.

These tests use fake SDK transports and synthetic local Avro archives. They do
not establish live Entra permissions, sends, actual Capture arrival, throughput,
latency or recovery. Live `send --enable-live` and
`verify-capture --enable-live-read` remain separately gated operations.
**Linux CI verified December 13, 2026:** on Ubuntu 24.04, PR 3 revision
`6b22147` passed `pip check` and all 52 producer/Capture tests. Its Terraform
validation passed 12 isolated directories, 11 bootstrap mocks, six ingestion
mocks and eight access mocks. See the
[validation run](https://github.com/oadeoy2/azure-secure-sales-intelligence/actions/runs/49205010566)
and [cross-device evidence](../../evidence/development/cross-device-readiness.md).
These results apply to that revision, not every subsequent PR head.

This establishes Linux CI execution, **not a verified Codex Cloud environment**.
No Codex Cloud environment has been created or tested. The separate Security
job initially selected Ubuntu 26.04 through `ubuntu-latest` and stopped before
installation because Python 3.12.10 was unavailable. After the reviewed Ubuntu
24.04 pin, revision `d4927e0` completed Python 3.12.10 setup, the 94-package
hash-locked installation, offline controls and Gitleaks. Its
[Security job](https://github.com/oadeoy2/azure-secure-sales-intelligence/actions/runs/49205305402/job/151372089590)
then reached the Checkov baseline, which returned exit 1: the required Security
check remains **red**. The corresponding
[validation run](https://github.com/oadeoy2/azure-secure-sales-intelligence/actions/runs/49205305410)
passed Terraform and producer jobs. See the cross-device evidence for the
recorded results; Linux execution does not resolve the six policy findings or
establish a clean scanner baseline.

## Return a useful handoff

Report the exact commit, scoped changed paths, tool versions, test results,
unresolved dependency/network blockers and independent review findings. Keep
Azure observations tied to sanitized evidence and separate from local tests.
Update the agreed handoff files only within the assigned scope. A Cloud or
VS Code session can prepare a reviewable diff while deployment, publication,
merge, cost and identity decisions remain with the Lead Architect.
