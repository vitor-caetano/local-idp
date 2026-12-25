# Decisions

Dated log of how the architecture was reached. Newest last. A decision is superseded by a later
entry, never edited in place.

## D1, 2026-09-29: Kind instead of EKS

The sibling platform runs on EKS. This one exists to run the same foundation at no cost on one
machine, so it drops the cloud provider. Kind over k3d and minikube: multi-node from a config file,
and a documented local-registry pattern.

## D2, 2026-09-29: No AI plane

kgateway, agentgateway, kagent, KServe, vLLM, llm-d and LLM Guard are out. What remains is the
foundation and self-service planes, which are useful without any AI component.

## D3, 2026-09-29: Envoy Gateway for Gateway API

ingress-nginx is end of life. On EKS the AWS Load Balancer Controller fronted the cluster; on Kind
nothing does, so the Gateway API implementation also has to be the edge. Envoy Gateway ships the
Gateway API CRDs, and its EnvoyProxy resource can pin the data plane to fixed NodePorts.

## D4, 2026-09-29: Two Git sources, one switch

The in-cluster Gitea keeps the build offline and self-contained. GitHub is useful to experiment with
a remote source. Both are supported through placeholders that `set-git-source.sh` rewrites, rather
than two copies of the manifests. Gitea stays installed in GitHub mode because the golden-path
service repos and their webhooks live there.

## D5, 2026-09-29: Charts from upstream, not vendored

Vendoring made the EKS build immune to network hiccups during a timed live session. A laptop build
has no such constraint, and vendored tarballs cost repo size and a vendoring script. Charts are
pulled at the pinned version from upstream.

## D6, 2026-09-29: A Go service golden path with in-cluster CI

The sibling platform's golden path scaffolds an AI agent. This one scaffolds a Go HTTP service and
builds it in the cluster, so the path exercises Argo Events, Argo Workflows, the registry, Rollouts
and KEDA end to end. The service uses only the standard library, so there is no `go.sum` for the
template to keep current.

## D7, 2026-09-29: Rootless BuildKit over Kaniko

The original Kaniko project is archived. Rootless BuildKit is maintained, needs no Docker socket, and
runs as uid 1000. Its cost is seccomp and AppArmor Unconfined, which confines it to the privileged
`ci` namespace.

## D8, 2026-09-29: Postgres for Backstage from a plain StatefulSet

The Backstage chart's bundled PostgreSQL is Bitnami's, whose images moved behind a paid tier. One
Postgres pod needs nothing a chart adds, and a plain StatefulSet makes its ExternalSecret-sourced
password easy to follow.

## D9, 2026-09-29: Application health drives the sync waves

ArgoCD stopped assessing child Application health in 1.8, which reduces sync waves in an App-of-Apps
to creation order. The health check is restored in `argocd-values.yaml`, so a wave waits for the one
before it. The trade: a stuck early wave holds everything after it, which points straight at the
problem.

## D10, 2026-10-29: Spell out cluster defaults instead of ignoring drift

The first build kept the foundation Synced with per-Application `ignoreDifferences` on every field
the ESO and Kyverno webhooks default. That also hid a deliberate change to any of those fields. The
manifests now carry the defaults, and no Application ignores anything. Fields that cannot live in
Git (CRD conversion `None`, the empty metadata maps on Kyverno's CRDs, the deprecated
`validationFailureAction` Kyverno copies onto ClusterPolicies) are cluster-wide ignores in
`argocd-values.yaml`, each matching only the value the cluster adds. Build rule 9 states it, and
`tests/test_spelled_out_defaults.py` enforces it on both trees.

## D11, 2026-12-25: Upgrade the platform on the supported Kind release

Keep Kubernetes 1.36.4 because KEDA 2.21 lists Kubernetes 1.34 through 1.36.
Kind 0.33.0 provides the matching pinned node digest. Upgrade the controllers and charts
independently, and verify the installed image versions. See the dependency upgrade report.

## D12, 2026-12-25: Move policy definitions to CEL

Kyverno 1.20 no longer supports the old ClusterPolicy execution path. Use
`policies.kyverno.io/v1` ValidatingPolicy with pod controller autogeneration,
namespace enrollment, background evaluation and admission checks. Audit stays the
foundation default. The phase 7 commit changes only the golden-path actions to Deny.

## D13, 2026-12-25: Preserve the local storage model through major upgrades

Tempo 3 uses monolithic local storage. PostgreSQL 19 uses the versioned PGDATA layout
on its fresh volume, and Gitea 28 uses the verified rootless override on chart 12.7.0.
The clean rebuild avoids reusing incompatible database files. Backstage 1.58 uses an
immutable Yarn lock and a multi-stage runtime image. Argo Events uses the explicitly
mapped JetStream 2.14 minor series. The selected mapping pins NATS 2.14.11 and the
config reloader 0.25.0 and metrics exporter 0.20.3, addressing high and critical advisory findings in the chart defaults.
