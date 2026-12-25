# versions.lock.md

Pinned chart and image versions for the platform. `components.yaml` is the machine-readable source
of truth; this file is the quick lookup. The table below is generated: run
`python3 scripts/gen-versions-lock.py` after changing `components.yaml`, and
`python3 scripts/gen-versions-lock.py --check` fails when the two disagree.

| Component | App version | Chart | Chart version | Chart repo |
|---|---|---|---|---|
| Kind | v0.33.0 | n/a (cli) | n/a | n/a |
| Kind node image | v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed | n/a (image) | n/a | n/a |
| Local image registry | registry:3.1.5 | n/a (image) | n/a | n/a |
| Argo CD | v3.6.7 | argo-cd | 10.20.14 | argoproj.github.io/argo-helm |
| Gitea | 28.5.0 | gitea | 12.7.0 | dl.gitea.com/charts/ |
| Job tools image (kubectl, curl, jq) | alpine/k8s:1.36.8 | n/a (image) | n/a | n/a |
| cert-manager | v1.22.0 | cert-manager | v1.22.0 | charts.jetstack.io |
| Envoy Gateway | v1.10.1 | gateway-helm | 1.10.1 | oci://docker.io/envoyproxy |
| OpenBao | v2.7.4 | openbao | 0.30.9 | openbao.github.io/openbao-helm |
| External Secrets Operator | v3.0.0 | external-secrets | 3.0.0 | charts.external-secrets.io |
| Kyverno | v1.20.0 | kyverno | 3.10.0 | kyverno.github.io/kyverno |
| kube-prometheus-stack | operator v0.96.0 | kube-prometheus-stack | 96.9.5 | prometheus-community.github.io/helm-charts |
| Loki | 3.7.11 | loki | 22.6.1 | grafana-community.github.io/helm-charts |
| Grafana Alloy | v1.23.0 | alloy | 1.17.0 | grafana.github.io/helm-charts |
| Tempo | 3.1.2 | tempo | 3.2.2 | grafana-community.github.io/helm-charts |
| OTel Collector | 0.167.0 | opentelemetry-collector | 0.185.0 | open-telemetry.github.io/opentelemetry-helm-charts |
| Argo Workflows | v4.1.8 | argo-workflows | 2.0.23 | argoproj.github.io/argo-helm |
| Argo Events | v1.9.14 | argo-events | 2.5.1 | argoproj.github.io/argo-helm |
| Argo Rollouts | v1.11.0 | argo-rollouts | 2.44.2 | argoproj.github.io/argo-helm |
| KEDA | 2.21.2 | keda | 2.21.2 | kedacore.github.io/charts |
| Backstage | 1.58.0 | backstage | 2.13.0 | backstage.github.io/charts |
| PostgreSQL for Backstage | postgres:19.0 | n/a (kubectl) | n/a | n/a |
| BuildKit (rootless) | moby/buildkit:v0.35.2-rootless | n/a (image) | n/a | n/a |
| Go toolchain image | golang:1.27.5 | n/a (image) | n/a | n/a |
| Go service golden path | scaffolder.backstage.io/v1beta3 | n/a (kubectl) | n/a | n/a |

A bump is done when the phase suite passes against it, not when the number changes.
