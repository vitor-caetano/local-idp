# Tests

Two kinds, one suite.

**Cluster-free** tests read the reference build under `solution/` and run anywhere, including CI.
The ones marked "both trees" also check your `platform/` working copy once it exists:

| File | What it holds |
|---|---|
| `test_components.py` | Every component pinned, the lock file current, every chart Application on its pin |
| `test_platform_contract.py` | The defect classes in `AGENTS.md` that a manifest can show without a cluster |
| `test_argocd_health_checks.py` | Every shipped kind has a health decision |
| `test_policies.py` | Every Kyverno rule ships Audit and is scoped to the enrolment label |
| `test_spelled_out_defaults.py` | No Application ignores drift; manifests carry the defaults the cluster adds (both trees) |
| `test_portal_wiring.py` | The Backstage ArgoCD token, read-only role, tab filter and Kubernetes selector (both trees) |
| `test_git_source.py` | `set-git-source.sh` switches Gitea to GitHub and back, on a throwaway copy |
| `test_golden_path_template.py` | The template renders to manifests the AppProject, Gateway and policies accept, and its Go code passes `go test` |
| `test_writing_standards.py` | No dashes or banned words in any Markdown |

**Cluster-bound** tests, `test_phase_N_*.py`, are the phase gates. They skip unless both variables
are set, and abort if the current context is not the expected one:

```bash
KUBECONFIG_FILE=$HOME/.kube/local-idp EXPECTED_CONTEXT=kind-local-idp \
  uv run --group test pytest tests/test_phase_3_observability.py -v
```

Some phase tests create short-lived probe pods or Workflows and delete them afterwards. None of them
changes anything ArgoCD manages.

## Reference parity

Run `uv run --group test pytest tests/test_git_source.py` to check a completed working tree.
The test renders a temporary reference copy through the Git source script with the working
tree's Gitea or GitHub URL. It compares file paths and bytes, including the Go skeleton.
Plane README files are optional. The golden-path file may switch all three rules to Enforce
together. A partial switch fails. An absent working tree skips this comparison.

Run live gates at their own phase. Phase 0 expects no ArgoCD namespace. Phase 2 expects Audit
everywhere. Phase 6 needs a successful hello-go Workflow, retained for 24 hours. After phase 7,
use the governance gate to check enforcement and the baseline.
