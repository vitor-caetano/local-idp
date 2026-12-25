# ABOUTME: Install first, enforce last. Every Kyverno rule ships Audit, except the golden-path set
# ABOUTME: your working copy flips in phase 7, and every policy is scoped to the opt-in namespace label.
import os

import pytest

pytest.importorskip("yaml")

from conftest import SOLUTION, tree_docs

ENROL_LABEL = "local-idp.dev/policy"


def _policies(tree):
    for path, doc in tree_docs(tree):
        assert doc.get("kind") != "ClusterPolicy", f"Kyverno 1.20 ignores {path}"
        if doc.get("kind") == "ValidatingPolicy":
            assert doc["apiVersion"] == "policies.kyverno.io/v1"
            assert doc["spec"]["validations"] and all(
                rule.get("expression") for rule in doc["spec"]["validations"]
            )
            yield path, doc


def test_there_are_policies_to_check(tree):
    assert len(list(_policies(tree))) >= 7


def test_every_rule_ships_audit(tree):
    golden_actions = set()
    for _, doc in _policies(tree):
        name = doc["metadata"]["name"]
        actions = doc["spec"]["validationActions"]
        if tree != SOLUTION and name.startswith("golden-path-"):
            assert actions in (["Audit"], ["Deny"]), name
            golden_actions.add(actions[0])
        else:
            assert actions == ["Audit"], name
    assert len(golden_actions) <= 1, "Flip all golden-path policies together"


def test_no_policy_uses_the_deprecated_spec_level_action(tree):
    offenders = [doc["metadata"]["name"] for _, doc in _policies(tree)
                 if "validationFailureAction" in doc["spec"]]
    assert not offenders, f"use spec.validationActions: {offenders}"


def test_every_rule_is_scoped_to_the_enrolment_label(tree):
    offenders = []
    for _, doc in _policies(tree):
        match = doc["spec"]["matchConstraints"]
        labels = match.get("namespaceSelector", {}).get("matchLabels", {})
        if labels != {ENROL_LABEL: "enforce"}:
            offenders.append(doc["metadata"]["name"])
        assert match["resourceRules"] == [{
            "apiGroups": [""], "apiVersions": ["v1"],
            "resources": ["pods"], "operations": ["CREATE", "UPDATE"],
        }]
        controllers = doc["spec"]["autogen"]["podControllers"]["controllers"]
        assert {"deployments", "replicasets", "statefulsets", "daemonsets",
                "replicationcontrollers", "jobs", "cronjobs"} <= set(controllers)
    assert not offenders, f"rules not scoped to {ENROL_LABEL}=enforce: {offenders}"


def test_golden_path_policy_names_are_distinguishable_from_the_baseline(tree):
    # Phase 7 flips exactly the golden-path-* set. The prefix is how both the flip and its test
    # tell the two sets apart.
    for path, doc in _policies(tree):
        in_golden_path = f"{os.sep}golden-path-policies{os.sep}" in path
        assert doc["metadata"]["name"].startswith("golden-path-") == in_golden_path, path
