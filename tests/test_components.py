# ABOUTME: components.yaml is pinned and complete, and versions.lock.md agrees with it.
# ABOUTME: Cluster-free.
import importlib.util
import os
import subprocess
import sys

import pytest

yaml = pytest.importorskip("yaml")

from conftest import REPO_ROOT


def _load_checker():
    path = os.path.join(REPO_ROOT, "scripts", "check_components.py")
    spec = importlib.util.spec_from_file_location("check_components", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _components():
    with open(os.path.join(REPO_ROOT, "components.yaml")) as handle:
        return yaml.safe_load(handle)


def test_every_component_is_pinned():
    errors = _load_checker().validate(_components())
    assert not errors, "\n".join(errors)


def test_checker_catches_an_unpinned_helm_chart():
    bad = {"components": [{"name": "x", "plane": "foundation", "phase": 1,
                           "install_method": "helm", "app_version": "1"}]}
    assert any("chart_version" in e for e in _load_checker().validate(bad))


def test_versions_lock_matches_components():
    res = subprocess.run(
        [sys.executable, os.path.join(REPO_ROOT, "scripts", "gen-versions-lock.py"), "--check"],
        capture_output=True, text=True,
    )
    assert res.returncode == 0, res.stdout + res.stderr


def test_every_helm_application_matches_its_pin():
    """An Application's targetRevision is the pin that actually runs; components.yaml must agree."""
    import glob

    pins = {
        c["chart_name"]: str(c["chart_version"])
        for c in _components()["components"]
        if c.get("chart_name")
    }
    mismatches = []
    for path in glob.glob(os.path.join(REPO_ROOT, "solution", "platform", "**", "application.yaml"),
                          recursive=True):
        with open(path) as handle:
            app = yaml.safe_load(handle)
        source = app["spec"]["source"]
        chart = source.get("chart")
        if chart is None:
            continue
        if chart not in pins:
            mismatches.append(f"{path}: chart {chart} is not in components.yaml")
        elif str(source["targetRevision"]) != pins[chart]:
            mismatches.append(f"{path}: {chart} {source['targetRevision']} != pinned {pins[chart]}")
    assert not mismatches, "\n".join(mismatches)


def test_provisioning_and_build_images_match_inventory():
    from pathlib import Path

    root = Path(REPO_ROOT)
    pins = {item["name"]: item["app_version"] for item in _components()["components"]}
    config = yaml.safe_load((root / "provision/kind-config.yaml").read_text())
    assert {node["image"] for node in config["nodes"]} == {"kindest/node:" + pins["kind-node"]}
    assert f'REGISTRY_IMAGE="{pins["local-registry"]}"' in (root / "provision/lib.sh").read_text()
    build = (root / "images/backstage/build-and-push.sh").read_text()
    assert f'BACKSTAGE_RELEASE="{pins["backstage"]}"' in build
    for tree in (root / "platform", root / "solution/platform"):
        if not tree.exists():
            continue
        foundation = tree / "1-foundation"
        for path, image in {
            "backstage-config/manifests/postgres.yaml": pins["backstage-postgres"],
            "backstage-config/manifests/argocd-token.yaml": pins["job-tools"],
            "gitea-config/manifests/seed-job.yaml": pins["job-tools"],
            "openbao-config/manifests/seed-job.yaml": "quay.io/openbao/openbao:" + pins["openbao"].removeprefix("v"),
        }.items():
            obj = yaml.safe_load_all((foundation / path).read_text())
            images = [c["image"] for doc in obj if doc and doc["kind"] in ("Job", "StatefulSet")
                      for c in doc["spec"]["template"]["spec"]["containers"]]
            assert images == [image], path
        service = tree / "2-self-service"
        event_bus = yaml.safe_load((service / "ci-pipeline/manifests/eventbus.yaml").read_text())
        jetstream_version = event_bus["spec"]["jetstream"]["version"]
        events = yaml.safe_load((foundation / "argo-events/application.yaml").read_text())
        jetstream_mappings = events["spec"]["source"]["helm"]["valuesObject"]["configs"]["jetstream"]["versions"]
        mapping, = [entry for entry in jetstream_mappings if entry["version"] == jetstream_version]
        assert mapping["natsImage"].startswith(f"nats:{jetstream_version}@sha256:")
        assert "@sha256:" in mapping["configReloaderImage"]
        assert "@sha256:" in mapping["metricsExporterImage"]
        workflow = yaml.safe_load((service / "ci-pipeline/manifests/workflowtemplate.yaml").read_text())
        images = [t["container"]["image"] for t in workflow["spec"]["templates"] if "container" in t]
        assert sorted(images) == sorted([pins["golang"]] * 3 + [pins["buildkit"]])
        skeleton = service / "go-service/skeleton"
        assert f'FROM {pins["golang"]} AS build' in (skeleton / "Dockerfile").read_text()
        template = yaml.safe_load((service / "go-service/template.yaml").read_text())
        assert template["apiVersion"] == pins["go-service-template"]


def test_installed_tree_matches_reference():
    from pathlib import Path

    root = Path(REPO_ROOT)
    tree = root / "platform"
    if not tree.exists():
        return
    reference = root / "solution/platform"
    def files(base):
        return {p.relative_to(base) for p in base.rglob("*") if p.is_file() and p.name != ".DS_Store"}

    assert files(tree) == files(reference)
    url = yaml.safe_load((tree / "0-bootstrap/root-app.yaml").read_text())["spec"]["source"]["repoURL"]
    raw = url.removesuffix(".git") + "/raw/branch/main"
    if url.startswith("https://github.com/"):
        raw = url.removesuffix(".git").replace("github.com", "raw.githubusercontent.com") + "/main"
    for path in files(tree):
        actual = (tree / path).read_text()
        expected = (reference / path).read_text()
        if path.suffix in (".yaml", ".yml"):
            assert "REPLACE_WITH_" not in actual, path
            expected = expected.replace("REPLACE_WITH_PLATFORM_REPO_URL", url)
            expected = expected.replace("REPLACE_WITH_PLATFORM_RAW_BASE", raw)
        if path.name == "golden-path-policies.yaml":
            if "validationActions: [Deny]" in actual:
                expected = expected.replace("validationActions: [Audit]", "validationActions: [Deny]")
        assert actual == expected, path
