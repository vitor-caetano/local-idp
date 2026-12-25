"""Verify the development commands without requiring Nix or a cluster."""
import json
import os
import re
import subprocess
from pathlib import Path

import pytest
import yaml

from conftest import REPO_ROOT

ROOT = Path(REPO_ROOT)
CONFIG = json.loads((ROOT / "devbox.json").read_text())


def test_toolchain_matches_lock_and_platform():
    packages = CONFIG["packages"]
    lock = json.loads((ROOT / "devbox.lock").read_text())["packages"]
    for name, version in packages.items():
        assert re.fullmatch(r"\d+\.\d+\.\d+", version), name
        assert lock[f"{name}@{version}"]["version"] == version
    spec = yaml.safe_load((ROOT / "components.yaml").read_text())
    versions = {c["name"]: c["app_version"] for c in spec["components"]}
    assert f'KIND_VERSION="{versions["kind"]}"' in (ROOT / "scripts/install-kind.sh").read_text()
    assert packages["kubectl"].rsplit(".", 1)[0] == spec["metadata"]["kubernetes_version"]
    assert packages["go"].rsplit(".", 1)[0] == versions["golang"].split(":")[1].rsplit(".", 1)[0]
    assert packages["nodejs"].startswith("24.")
    python_version = (ROOT / ".python-version").read_text().strip()
    assert re.fullmatch(r"3\.15\.\d+", python_version)
    workflow = yaml.safe_load((ROOT / ".github/workflows/tests.yml").read_text())
    setup_python = next(step for step in workflow["jobs"]["suite"]["steps"]
                        if step.get("uses", "").startswith("actions/setup-python@"))
    assert setup_python["with"]["python-version"] == python_version
    assert CONFIG["env"]["KUBECONFIG"] == CONFIG["env"]["LOCAL_IDP_KUBECONFIG"] == "$HOME/.kube/local-idp"


@pytest.fixture
def invoke(tmp_path):
    # Execute the exact Devbox script with a recording uv and a local context stub.
    for name, body in {
        "kubectl": 'echo "$TEST_CONTEXT"',
        "uv": 'echo "${KUBECONFIG_FILE:-offline}"; printf "%s\\n" "$@"',
    }.items():
        tool = tmp_path / name
        tool.write_text("#!/bin/sh\n" + body + "\n")
        tool.chmod(0o755)

    def run(name, *args, context="kind-local-idp"):
        env = {**os.environ, "HOME": str(tmp_path), "PATH": f"{tmp_path}:{os.environ['PATH']}",
               "KUBECONFIG_FILE": "/unexpected", "TEST_CONTEXT": context}
        script = CONFIG["shell"]["scripts"][name]
        return subprocess.run(["bash", "-c", script, name, *args], cwd=ROOT, env=env,
                              text=True, capture_output=True)

    return run


@pytest.mark.parametrize("name", ["test", "test-phase", "test-cluster", "test-live"])
def test_devbox_forwards_arguments(invoke, name):
    prefix = ["7"] if name == "test-phase" else []
    args = ["--collect-only", "-k", "denied or admitted"]
    result = invoke(name, *prefix, *args)
    assert result.returncode == 0, result.stderr
    lines = result.stdout.splitlines()
    assert lines[-len(args):] == args
    if name == "test":
        assert lines[0] == "offline"
    else:
        assert lines[0].endswith("/.kube/local-idp")
    if name == "test-phase":
        assert [f for f in lines if f.endswith(".py")] == ["tests/test_phase_7_governance.py"]
    if name == "test-live":
        excluded = [line.split("=", 1)[1] for line in lines if line.startswith("--deselect=")]
        assert len(excluded) == 5
        for node in excluded:
            path, test = node.split("::")
            assert f"def {test}(" in (ROOT / path).read_text()


def test_devbox_rejects_invalid_targets(invoke):
    for phase in ("", "8", "*", "01"):
        assert invoke("test-phase", phase).returncode != 0
    for name in ("test-live", "test-cluster", "test-phase", "status", "check-context"):
        result = invoke(name, "7", context="other")
        assert result.returncode != 0 and "expected 'kind-local-idp'" in result.stderr
