#!/usr/bin/env bash
# Shared entry points for Devbox and the host-tool fallback.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
export LOCAL_IDP_KUBECONFIG="$HOME/.kube/local-idp"
source provision/lib.sh

command_name="${1:?expected a development command}"
shift
unset KUBECONFIG_FILE LOCAL_IDP_LIVE
case "$command_name" in
    doctor)
        require_tools docker kind kubectl helm node npm npx corepack yarn uv go git curl perl shasum
        [[ "$(node -p 'process.versions.node.split(".")[0]')" == 24 ]] || die "Backstage requires Node 24"
        node --version
        corepack --version
        uv run --no-project --python "$(cat .python-version)" python --version
        go version
        kind version
        kubectl version --client
        helm version --short
        check_docker_capacity
        if [[ -s "$KUBECONFIG" ]]; then
            guard_context
            echo "Context: $EXPECTED_CONTEXT"
        else
            echo "No local kubeconfig yet. Run ./provision/create-cluster.sh for phase 0."
        fi
        ;;
    check-context)
        guard_context
        echo "$EXPECTED_CONTEXT"
        ;;
    status)
        guard_context
        kubectl get nodes
        kubectl get applications -n argocd
        kubectl get rollouts,scaledobjects -n apps
        ;;
    test)
        exec uv run --locked --group test pytest "$@"
        ;;
    test-phase|test-live|test-cluster)
        case "$command_name" in
            test-phase)
                [[ ${1:-} =~ ^[0-7]$ ]] || die "usage: devbox run test-phase <0-7> [pytest options]"
                phase=$1
                shift
                set -- tests/test_phase_"${phase}"_*.py "$@"
                ;;
            test-live)
                export LOCAL_IDP_LIVE=1
                # Exclude build-time assumptions and the registry write probe.
                set -- tests/test_phase_*.py \
                    --deselect=tests/test_phase_0_preflight.py::test_cluster_is_bare \
                    --deselect=tests/test_phase_0_preflight.py::test_pod_pulls_from_localhost_5001 \
                    --deselect=tests/test_phase_2_secrets_and_policy.py::test_every_rule_is_audit \
                    --deselect=tests/test_phase_2_secrets_and_policy.py::test_audit_admits_and_reports \
                    --deselect=tests/test_phase_6_golden_path.py::test_ci_workflow_succeeded "$@"
                ;;
            test-cluster)
                set -- -v "$@"
                ;;
        esac
        guard_context
        export KUBECONFIG_FILE="$KUBECONFIG" EXPECTED_CONTEXT
        exec uv run --locked --group test pytest "$@"
        ;;
    *) die "unknown development command: $command_name" ;;
esac
