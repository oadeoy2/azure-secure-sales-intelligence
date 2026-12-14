"""Isolated backend-disabled Phase 2 validation and mock-only plan suites.

Copies no variable files, state, backend metadata or credentials. Provider
downloads may need separately authorized network access; Azure is never used.
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


SUITES = {
    Path("modules/ingestion"): ("ingestion.tftest.hcl", 6),
    Path("environments/ingestion-access"): ("access.tftest.hcl", 8),
}


def checked(command, cwd, environment):
    print("CHECK: " + " ".join(command), flush=True)
    result = subprocess.run(command, cwd=cwd, env=environment, check=False)
    print(f"RESULT: exit={result.returncode}", flush=True)
    return result.returncode == 0


def mocked(executable, directory, environment, minimum):
    command = [executable, "test", "-test-directory=tests", "-json"]
    print("CHECK: " + " ".join(command), flush=True)
    result = subprocess.run(command, cwd=directory, env=environment, capture_output=True, text=True, check=False)
    try:
        events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
        summaries = [event["test_summary"] for event in events if event.get("type") == "test_summary"]
        valid = (result.returncode == 0 and len(summaries) == 1
                 and summaries[0].get("status") == "pass" and summaries[0].get("passed", 0) >= minimum
                 and all(summaries[0].get(key) == 0 for key in ("failed", "errored", "skipped")))
    except (ValueError, KeyError, TypeError):
        valid = False
    if valid:
        print(f"PASS: {directory.name} mock plans ({summaries[0]['passed']} passed; zero failures/errors/skips)", flush=True)
    else:
        print(result.stdout, end="", flush=True)
        print(result.stderr, end="", flush=True)
        print("FAIL: mock suite failed, was empty, or did not execute the required cases", flush=True)
    return valid


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terraform", default="terraform", help="Previously verified Terraform 1.15.2 executable")
    args = parser.parse_args()
    executable = shutil.which(args.terraform)
    if executable is None:
        parser.error("Verified Terraform executable is unavailable")
    repository = Path(__file__).resolve().parents[1]
    infra = repository / "infra"
    # Preserve only tooling/cache variables; drop inherited identity and command
    # overrides. An empty CLI config prevents using a workstation login cache.
    environment = {name: value for name, value in os.environ.items()
                   if not name.startswith(("ARM_", "AZURE_", "ACTIONS_ID_TOKEN_", "TF_VAR_", "TF_CLI_ARGS", "TF_LOG", "TF_PLUGIN_", "TF_TOKEN_"))
                   and name not in {"TF_DATA_DIR", "TF_WORKSPACE", "TF_CLI_CONFIG_FILE", "TF_REATTACH_PROVIDERS"}}
    environment.update(CHECKPOINT_DISABLE="1", TF_IN_AUTOMATION="1")
    with tempfile.TemporaryDirectory(prefix="phase02-validate-") as temporary:
        isolated = Path(temporary) / "infra"
        environment["AZURE_CONFIG_DIR"] = str(Path(temporary) / "empty-azure-config")
        cli_config = Path(temporary) / "empty-terraform.rc"
        cli_config.write_text("", encoding="utf-8")
        environment["TF_CLI_CONFIG_FILE"] = str(cli_config)
        if not checked([executable, "fmt", "-check", "-recursive", str(infra)], repository, environment):
            return 1
        version = subprocess.run([executable, "version", "-json"], cwd=repository, env=environment,
                                 capture_output=True, text=True, check=False)
        try:
            if version.returncode != 0 or json.loads(version.stdout)["terraform_version"] != "1.15.2":
                raise ValueError("Wrong Terraform version")
        except (ValueError, KeyError, TypeError):
            print("FAIL: Terraform 1.15.2 is required; no upgrades are performed", flush=True)
            return 1
        for relative, (suite_name, _) in SUITES.items():
            source = infra / relative
            destination = isolated / relative
            suite = source / "tests" / suite_name
            lock = source / ".terraform.lock.hcl"
            if not suite.is_file() or not lock.is_file() or not re.search(r'version\s*=\s*"4\.81\.0"', lock.read_text()):
                print("FAIL: reviewed mock suite or pinned AzureRM 4.81.0 lock is missing", flush=True)
                return 1
            files = sorted(source.glob("*.tf")) + sorted(source.glob("*.tf.json")) + [lock, suite]
            if len(files) <= 2 or any(path.is_symlink() for path in files):
                print("FAIL: source is missing or symlinked", flush=True)
                return 1
            for path in files:
                target = destination / path.relative_to(source)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
        results = []
        for relative in SUITES:
            directory = isolated / relative
            print("ROOT: infra/" + relative.as_posix(), flush=True)
            initialized = checked([executable, "init", "-backend=false", "-input=false", "-lockfile=readonly", "-no-color"], directory, environment)
            validated = initialized and checked([executable, "validate", "-no-color"], directory, environment)
            results.append(validated and mocked(executable, directory, environment, SUITES[relative][1]))
        return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
