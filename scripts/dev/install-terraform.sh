#!/usr/bin/env bash
# Explicit installation only. No Azure login, Terraform initialization or upgrade.
set -euo pipefail
umask 077

[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || {
  echo 'This installer supports Linux x86-64 only.' >&2
  exit 1
}
[[ $# == 1 ]] || { echo 'Supply an isolated installation directory.' >&2; exit 1; }
for command in curl unzip sha256sum realpath install mktemp; do
  command -v "$command" >/dev/null || { echo "Required preparation tool missing: $command" >&2; exit 1; }
done
repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
install_dir="$(realpath -m -- "$1")"
local_dir="$repo_root/.local/cloud-tools/bin"
allowed=false
if [[ "$install_dir" == "$local_dir" && "$(realpath -m -- "$local_dir")" == "$local_dir" ]]; then
  allowed=true
elif [[ -n "${RUNNER_TEMP:-}" && "$RUNNER_TEMP" == /* && "$RUNNER_TEMP" != / ]]; then
  runner_dir="$(realpath -m -- "$RUNNER_TEMP")"
  [[ "$install_dir" == "$runner_dir/"* ]] && allowed=true
fi
[[ "$allowed" == true ]] || { echo 'Use .local/cloud-tools/bin or a subdirectory of RUNNER_TEMP.' >&2; exit 1; }
[[ ! -e "$install_dir/terraform" && ! -L "$install_dir/terraform" ]] || {
  echo 'Terraform already exists at this target; preserve it and review manually.' >&2
  exit 1
}

work_dir="$(mktemp -d "${TMPDIR:-/tmp}/terraform-1.15.2.XXXXXXXX")"
trap 'rm -rf -- "$work_dir"' EXIT
archive="$work_dir/terraform_1.15.2_linux_amd64.zip"
curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' --tlsv1.2 \
  https://releases.hashicorp.com/terraform/1.15.2/terraform_1.15.2_linux_amd64.zip \
  --output "$archive"
printf '%s  %s\n' \
  c56ff2bc7e6ce9b3879a50392b03c2ea074b47688bf503ff966c87fb01b2aab8 \
  "$archive" | sha256sum --check --status
# Extract one fixed member to a private file; never unpack archive paths.
unzip -p "$archive" terraform > "$work_dir/terraform"
printf '%s  %s\n' \
  679db0a1074a9d5bbbd5407a28c9104fc45bfee600987a8ec81824298264a10b \
  "$work_dir/terraform" | sha256sum --check --status
mkdir -p -- "$install_dir"
[[ ! -e "$install_dir/terraform" && ! -L "$install_dir/terraform" ]] || { echo 'Target changed during preparation.' >&2; exit 1; }
install -m 0755 -- "$work_dir/terraform" "$install_dir/terraform"
printf '%s  %s\n' \
  679db0a1074a9d5bbbd5407a28c9104fc45bfee600987a8ec81824298264a10b \
  "$install_dir/terraform" | sha256sum --check --status
echo 'Installed checksum-verified Terraform 1.15.2 for Linux x86-64 into the requested isolated directory.'
# Deliberately do not execute the downloaded binary or alter global PATH.
