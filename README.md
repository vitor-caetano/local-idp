# local-idp

A GitOps Internal Developer Platform that runs on a laptop, built by a coding agent from a written
spec, one phase at a time, with a test that proves each phase landed.

It is the foundation and self-service planes of a full IDP, sized for a three-node Kind cluster:

- **GitOps:** ArgoCD reconciling from an in-cluster Gitea, or from GitHub, switchable with one script
- **Traffic:** Gateway API through Envoy Gateway, every UI at `https://<name>.localtest.me` with a
  local CA
- **Secrets and policy:** OpenBao, External Secrets, Kyverno
- **Observability:** Prometheus, Grafana, Loki with Alloy, Tempo, the OpenTelemetry Collector
- **Delivery:** Argo Workflows, Argo Events, Argo Rollouts, KEDA
- **Portal:** Backstage, with a golden path that scaffolds a Go service, builds it in the cluster,
  and deploys it as a canary

No cloud account, no AI plane, no cost to run.

## Start here

0. `STATUS.md`: where the build stands and what to do next
1. `docs/prerequisites.md`: tools, and the Docker VM size (16 GB, 6 CPUs)
2. `provision/README.md`: creating and tearing down the cluster
3. `spec/BUILD-SPEC.md`: the build, phase by phase
4. `docs/opening-the-uis.md`: the UI URLs, and how to sign in to ArgoCD and the rest

For a visual tour of both paths, building from the spec and running a saved platform, open
[`docs/platform-overview.html`](docs/platform-overview.html) in a browser from your local clone.

`solution/platform/` is the finished build, for comparing against rather than copying blind.
`AGENTS.md` is the project memory your agent reads.

The dependency set was resolved on 2026-12-25 and rebuilt through phase 7.
See [the upgrade report](docs/dependency-upgrade-report.md) for the tested versions,
compatibility decisions, security findings and resource measurements.

## Local development

Start Rancher Desktop and install Devbox. See [prerequisites](docs/prerequisites.md) for
the host requirements, full command list and Homebrew alternative.

```bash
devbox run doctor
devbox run test
# For an existing phase 7 cluster
devbox run status
devbox run test-live
```

## Fresh cluster

This is the first build. To recreate a cluster from a `platform/` you have already committed, follow
[Rebuild from your saved platform](provision/README.md#rebuild-from-your-saved-platform) instead. The
`cp` below overwrites your version.

Run these commands from the repository root. Each Devbox invocation uses the project kubeconfig.

```bash
devbox run ./provision/create-cluster.sh
devbox run kubectl wait --for=condition=Ready nodes --all --timeout=120s
devbox run test-phase 0
cp -a solution/platform/. platform/
devbox run ./provision/set-git-source.sh gitea
devbox run ./provision/bootstrap-argocd.sh
devbox run build-backstage
devbox run ./provision/seed-gitea.sh
devbox run ./scripts/smoke-test.sh
```

Follow [the phase gates](spec/BUILD-SPEC.md) in order. Wait for the foundation root to be
Synced and Healthy before phase 1. The reference tree starts the golden-path policies in Audit.
In phase 6 apply the self-service root and run `devbox run test-phase 6 -k webhook_ready`
before scaffolding `hello-go` in Backstage. Commit and push Deny only after phase 6 passes.
Run the denial demonstration and deploy a new service revision under enforcement before the
phase 7 gate.

## Tests

```bash
devbox run test
```

Cluster-free by default. See `tests/README.md` for the phase gates.
