# Dependency upgrade report

## Executive summary

The dependency upgrade was executed against the disposable local-idp Kind environment
on 2026-12-25. All 25 inventory entries were evaluated and 22 upgraded. The clean rebuild
passed all 48 installation checks; final offline and live acceptance suites passed.
The final validated environment runs 30 healthy Argo CD Applications and a service
canary under golden-path Deny policies. The Kubernetes 1.36.4 node image remains pinned
to the compatible Kind/KEDA combination. Security review identified additional safe
JetStream patches, applied via Git, and the latest Python test interpreter. Outstanding
upstream vulnerabilities, image holds, resource comparison and verified results follow.

## Before-and-after dependency matrix

Research date 2026-12-25. Baseline 37f63ee on main. Local Gitea.
The selected targets were installed from scratch and verified through phase 7. Chart versions are independent
of the container versions. Each pair reads application / chart. A dot means no chart.
The target is the selected upstream release unless a hold is specified. The domain
notes distinguish chart defaults from overrides. Baseline chart revisions matched Argo CD.
The baseline portal image was 0.1.2. CI images are build inputs, not permanent pods.

| Upstream | Method | Before | Target | Classification | Risk | Migration and validation |
|---|---|---|---|---|---|---|
| [Kind](https://kind.sigs.k8s.io) | cli | v0.33.0 / . | v0.33.0 / . | Already current | Low | Keep signed release checksums and matching node list |
| [Kind node image](https://hub.docker.com/r/kindest/node) | image | v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed / . | v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed / . | Held back for compatibility | Medium | Kubernetes 1.38.0 lacks a Kind release image. 1.37.0 exceeds KEDA coverage |
| [Local image registry](https://distribution.github.io/distribution/) | image | registry:3.1.2 / . | registry:3.1.5 / . | Patch upgrade | Medium | Keep port 5001 and the containerd mirror |
| [Argo CD](https://argo-cd.readthedocs.io) | helm | v3.4.4 / 9.5.22 | v3.6.7 / 10.20.14 | Minor upgrade | Medium | Bootstrap first, verify resource health and read-only portal access |
| [Gitea](https://gitea.com) | helm | 1.26.1 / 12.6.0 | 28.5.0 / 12.7.0 | Migration required | High | Override chart default 1.27.0 for the LFS fix. Verify SQLite, webhook and SCM API |
| [Job tools image (kubectl, curl, jq)](https://github.com/alpine-docker/k8s) | image | alpine/k8s:1.36.4 / . | alpine/k8s:1.36.8 / . | Held back for compatibility | Medium | Match server minor for seed and token Jobs. 1.38.0 is newer |
| [cert-manager](https://cert-manager.io) | helm | v1.20.2 / v1.20.2 | v1.22.0 / v1.22.0 | Minor upgrade | Medium | Reissue local CA and Gateway certificate |
| [Envoy Gateway](https://gateway.envoyproxy.io) | helm-oci | v1.9.2 / 1.9.2 | v1.10.1 / 1.10.1 | Minor upgrade | Medium | Use bundled Gateway API CRDs and retain NodePort listeners |
| [OpenBao](https://openbao.org) | helm | v2.5.5 / 0.28.4 | v2.7.4 / 0.30.9 | Minor upgrade | Medium | Dev storage needs reseeding before External Secrets |
| [External Secrets Operator](https://external-secrets.io) | helm | v2.6.0 / 2.6.0 | v3.0.0 / 3.0.0 | Major upgrade | High | Verify v1 Vault provider against OpenBao |
| [Kyverno](https://kyverno.io) | helm | v1.18.1 / 3.8.1 | v1.20.0 / 3.10.0 | Migration required | High | Replace ClusterPolicy rules with CEL. Verify reports and denial |
| [kube-prometheus-stack](https://github.com/prometheus-community/helm-charts) | helm | operator v0.91.0 / 86.3.2 | operator v0.96.0 / 96.9.5 | Major upgrade | High | Refresh monitoring CRDs and check all-namespace discovery |
| [Loki](https://grafana.com/oss/loki/) | helm | 3.7.2 / 17.4.7 | 3.7.11 / 22.6.1 | Patch upgrade | Medium | Keep single binary and filesystem storage |
| [Grafana Alloy](https://grafana.com/oss/alloy/) | helm | v1.20.0 / 1.13.0 | v1.23.0 / 1.17.0 | Minor upgrade | Medium | Check pod log access against Loki |
| [Tempo](https://grafana.com/oss/tempo/) | helm | 2.9.0 / 1.25.0 | 3.1.2 / 3.2.2 | Migration required | High | Use monolithic mode. Check flushed traces |
| [OTel Collector](https://opentelemetry.io/docs/collector/) | helm | 0.153.0 / 0.158.2 | 0.167.0 / 0.185.0 | Minor upgrade | Medium | Use otlp_grpc exporter to Tempo |
| [Argo Workflows](https://argoproj.github.io/workflows/) | helm | v4.0.6 / 1.0.16 | v4.1.8 / 2.0.23 | Minor upgrade | Medium | Keep CI namespace scope and server auth |
| [Argo Events](https://argoproj.github.io/events/) | helm | v1.9.10 / 2.4.22 | v1.9.14 / 2.5.1 | Patch upgrade | Medium | Use patched JetStream 2.14.11 and the verified reloader override |
| [Argo Rollouts](https://argoproj.github.io/rollouts/) | helm | v1.9.0 / 2.41.0 | v1.11.0 / 2.44.2 | Minor upgrade | Medium | Verify weighted replica canaries |
| [KEDA](https://keda.sh) | helm | 2.20.1 / 2.20.1 | 2.21.2 / 2.21.2 | Minor upgrade | Medium | Verify Prometheus scaler and Kubernetes 1.36 |
| [Backstage](https://backstage.io) | helm | 1.51.2 / 2.8.2 | 1.58.0 / 2.13.0 | Migration required | High | Local 0.1.2 to 0.2.0. Rebuild plugins and lock Yarn dependencies |
| [PostgreSQL for Backstage](https://www.postgresql.org) | kubectl | postgres:17.6 / . | postgres:19.0 / . | Migration required | High | Use fresh volume with versioned data path. Old data needs export before reuse |
| [BuildKit (rootless)](https://github.com/moby/buildkit) | image | moby/buildkit:v0.33.0-rootless / . | moby/buildkit:v0.35.2-rootless / . | Minor upgrade | Medium | Keep rootless worker and isolated CI permissions |
| [Go toolchain image](https://go.dev) | image | golang:1.27.0 / . | golang:1.27.5 / . | Patch upgrade | Medium | Match skeleton and workflow images. No external Go modules |
| [Go service golden path](https://backstage.io/docs/features/software-templates/) | kubectl | scaffolder.backstage.io/v1beta3 / . | scaffolder.backstage.io/v1beta3 / . | Already current | Low | API identifier. Test publish action and catalog registration |

## Infrastructure and tooling

[Kind 0.33.0](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) lists the
1.36.4 node digest in versions.lock.md. Docker Buildx verified both architectures for
1.37.0, digest sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5.
[Kubernetes stable](https://dl.k8s.io/release/stable.txt) returned 1.38.0.
Keep Kind's local-path provisioner, containerd mirror and host port mappings.
[Distribution](https://github.com/distribution/distribution/releases/tag/v3.1.5)
registry 3.1.2 to 3.1.5, index sha256:b16f50434f3fc0f545c4b340b166b0d80f229c027859729bff1407396d006586.
[BusyBox](https://hub.docker.com/_/busybox) 1.37 to 1.38.0 and
[curl](https://hub.docker.com/r/curlimages/curl) 8.11.0 to 8.24.0 support both node architectures.

Devbox on Apple Silicon resolved Helm 4.3.0 to 4.3.3, Go 1.27.1 to 1.27.4,
uv 0.12.17 to 0.13.13, Git 2.55.0 to 2.56.1, curl 8.22.0 to 8.23.0,
Node 24.20.0 to 24.22.3 and bundled Corepack 0.35.0 to 0.36.0.
Node 24.24.0 failed package resolution. Keep Corepack for Yarn.
Go 1.27.5 is available in CI but absent from the Devbox search results.
Keep kubectl 1.36.3 on the server minor and Perl 5.42.3 on the newest available Devbox line. The initial Python 3.12.16 pin was advanced to 3.15.3 during final review.
uv upgraded pytest 9.1.1 to 9.2.0 and PyYAML 6.0.3 to 6.0.5.
Actions [checkout](https://github.com/actions/checkout/releases) v4 to v7.0.1,
[setup-python](https://github.com/actions/setup-python/releases) and
[setup-go](https://github.com/actions/setup-go/releases) v5 to v7.1.0.
Hosted CI execution remains unverified.

## Baseline

Doctor passed. Three Ready nodes, 30 of 30 Applications Synced and Healthy.
72 offline passes with all 48 live tests skipped by design. 43 live passes.
The live command excludes bare cluster and registry write tests, two Audit checks
and the transient CI workflow check. Run them during phases 0, 2 and 6 respectively.
Six warning events at the last check were policy violations. No scheduling warnings.
The original startup duration was not measured. The VM had 6 CPUs and 15.6 GiB.
Docker snapshot across nodes and registry measured 50.3% CPU and 9.42 GiB RAM.
Docker images used 8.394 GB, volumes 18.75 GB and build cache 6.295 GB.
66 pods and 2 container restarts. No metrics-server installed.

## Observability and delivery evidence

On 2026-12-25 all nine selected chart archives matched the SHA-256 digests in their official repository indexes. Helm rendered 239 documents with the project values and CRDs for both 1.36.4 and 1.37.0. The [KEDA 2.21 matrix](https://keda.sh/docs/2.21/operate/cluster/) covers Kubernetes 1.34 through 1.36. Rendering alone does not demonstrate 1.37 support. KEDA chart minimum is 1.23. Loki and kube-prometheus-stack require 1.25 or later. Other charts declare no minimum in the index.

The GitHub latest stable releases of each controller matched the rendered application versions. The [Prometheus community chart](https://prometheus-community.github.io/helm-charts/index.yaml) selects operator v0.96.0, Prometheus v3.17.0-distroless and Grafana 13.4.1-distroless. Monitor selectors render empty maps so all namespaces remain discoverable with the chart defaults. Alertmanager stays disabled, upstream v0.35.1. Use fresh CRDs and keep server-side apply.

The [community charts](https://grafana-community.github.io/helm-charts/index.yaml) render one Loki 3.7.11 replica with the standard storage class. Loki 22 no longer routes some operational paths through the gateway. This deployment uses log ingestion and query paths. No deprecated MinIO values remain. [Alloy v1.23.0](https://grafana.github.io/helm-charts/index.yaml) retains API log access. [Tempo issue 6436](https://github.com/grafana/tempo/issues/6436) closed. [Tempo 3 migration](https://grafana.com/docs/tempo/latest/set-up-for-tracing/setup-tempo/migrate-to-3/) permits one binary without Kafka. Chart 3.2.2 emits the 3.1.2 config for local storage, HTTP 3200 and OTLP 4317/4318. Check a flushed trace in addition to immediate ingestion. [Collector 0.167.0](https://open-telemetry.github.io/opentelemetry-helm-charts/index.yaml) uses the canonical otlp_grpc exporter to Tempo. The receiver retains OTLP HTTP and gRPC.

[Argo charts](https://argoproj.github.io/argo-helm/index.yaml) use a bundled full CRD installer for Workflows chart 2. We keep minified CRDs, ci-runner in ci and server authentication. Events 2.5.1 offers the explicit JetStream 2.14.4 mapping, replacing 2.10.10. [NATS v2.15.4](https://github.com/nats-io/nats-server/releases/tag/v2.15.4) is newer but lacks an explicit controller mapping. Rollouts keeps the replica-weighted canary. [KEDA](https://kedacore.github.io/charts/index.yaml) retains the Prometheus scaler.

GitHub repository advisories reviewed include [Workflows event broadcaster exhaustion](https://github.com/argoproj/argo-workflows/security/advisories/GHSA-4xv9-fx75-9f9h) fixed in 4.1.8, [KEDA privilege escalation](https://github.com/kedacore/keda/security/advisories/GHSA-637c-6jxx-4rwm) fixed in 2.21.0, [collector Jaeger UDP crash](https://github.com/open-telemetry/opentelemetry-collector-contrib/security/advisories/GHSA-jvhw-69x8-wj4r) fixed in 0.167.0 and [BuildKit path escape](https://github.com/moby/buildkit/security/advisories/GHSA-vwjg-v86h-w7hx) fixed in 0.35.2. The [2023 Grafana ResourcePicker advisory](https://github.com/grafana/grafana/security/advisories/GHSA-8xmm-x63g-f6xv) lists no patched version. Applicability to 13.4.1 remains unconfirmed. Keep editor rights restricted to trusted users. Advisory review does not replace a full image scan.

Docker Buildx verified linux/arm64 and linux/amd64 entries for the following image indexes, including the chart test image and controller-selected dependencies.

```text
docker.io/bats/bats:1.14.0 sha256:5322b877351fda0cc435de8c6116de7d0a2ec79d7c680132a0ef329a633bc66f
docker.io/grafana/alloy:v1.23.0 sha256:b209f37fad4426ba7ce4bc9911a5b4db3d369502543558845c7d3699fd48fb74
docker.io/grafana/grafana:13.4.1-distroless sha256:f7c88e29d25c4fa73c4fdce494830fa7141a7ade75d1afcb03df277590eddf4c
docker.io/grafana/loki:3.7.11 sha256:4c86f2ad5003304c8da84d29da2279b04eb999d716f8089c88e4fa4a44b0781e
docker.io/grafana/tempo:3.1.2 sha256:9864b014568ad47fb5e8aab0a7b177c93fd4c0de73d80b2d7375a17cf0b0a731
docker.io/kiwigrid/k8s-sidecar:2.18.1 sha256:5ad9e6ff618ac86426de929a17837bdd049375601a74566b3fd22f1f9a6214da
docker.io/nginx/nginx-unprivileged:1.31.11-alpine3.24 sha256:7ed6972cf804e680256d3dabe6e60e74eb47ea5ca385e9bb82e49d534cc9d6c5
ghcr.io/jkroepke/access-log-exporter:1.0.5 sha256:1e6a541bc86c6e4f6d91d710142445ea583d05860242e3868743a8c70af440a0
ghcr.io/jkroepke/kube-webhook-certgen:1.11.3 sha256:93ac24a189296873a8b30673649ed00da3d014d7009cb88dd817a99f84e45457
ghcr.io/kedacore/keda-admission-webhooks:2.21.2 sha256:6cdf87de6a64d0822bc575d6a630d77256ebc5ec64a8e4de3b3d021192ab8804
ghcr.io/kedacore/keda-metrics-apiserver:2.21.2 sha256:312450410c89ef0e0aa0d3f93457f6ffa474d34931da2050d45e4ff63fe7c3ca
ghcr.io/kedacore/keda:2.21.2 sha256:23a924c8e5af169e337d6dd2615428b568e7512aeafb09cf292805ddd623a9f0
nats:2.14.4 sha256:ecf677bae6a0ae7900bd3217be041c6614d5dcd2cae780000f9cd69462b36541
natsio/nats-server-config-reloader:0.23.0 sha256:64cb6c858e794906d3167378e02b7e0feb83c4e14c07b371eb8d921ef8c4a60b
natsio/prometheus-nats-exporter:0.20.1 sha256:4fbf6dacb84780a45a1c3af9b1080c69451a288d20902deae671b80717bb8f61
otel/opentelemetry-collector-contrib:0.167.0 sha256:f563e1c93442c64c14b6922c9ec92ef611b74af509987e17014e685d64f2b8d0
quay.io/argoproj/argo-events:v1.9.14 sha256:99df82daf0bce5428184144b8a5a06949c3f0fcb94433671fb0163379afaa6d8
quay.io/argoproj/argo-rollouts:v1.11.0 sha256:33929dffd2f74bb328e16b0575c821a5afcee0c032465145b6ffd2ba491212fb
quay.io/argoproj/argocli:v4.1.8 sha256:320a471e7f87519e45f62e0627da1dcd33cf108def7effacbc816a3ff2ee40e8
quay.io/argoproj/argoexec:v4.1.8 sha256:b041871f5110d3233f95ccb5e69b3226e19cfad99f7e7d8745285a331efc29ee
quay.io/argoproj/workflow-controller:v4.1.8 sha256:87c01c73eb277bc16cf84ce24e3acbbbbaa16aa32be614ecad4bc2f8de803e51
quay.io/kiwigrid/k8s-sidecar:2.18.1 sha256:5ad9e6ff618ac86426de929a17837bdd049375601a74566b3fd22f1f9a6214da
quay.io/prometheus-operator/prometheus-config-reloader:v0.94.2@sha256:a1897c67478bc23434534e91ad3855280771196b1daf17144db9dbcb655bef71 sha256:a1897c67478bc23434534e91ad3855280771196b1daf17144db9dbcb655bef71
quay.io/prometheus-operator/prometheus-operator:v0.96.0 sha256:a723905fc35f36f63aad2cfbf2487d284fc0f5250ab64995581798a4750aabb0
quay.io/prometheus/node-exporter:v1.13.1-distroless sha256:dbc46b5381ae47c5634a6ad16d7b4862191979b0ba4f4cfbdee85e5aa2fcd1e3
quay.io/prometheus/prometheus:v3.17.0-distroless sha256:733d21052814f68f8d65a336342f7f6e946a9c0575cf5a61da8a5f81dec9dba7
registry.k8s.io/kube-state-metrics/kube-state-metrics:v2.21.0 sha256:f087de8d12aa88c73469aaec9e72371c299bab95ee662144ba7a31ce848b0b47
quay.io/prometheus-operator/prometheus-config-reloader:v0.96.0 sha256:02d6d5a3370df886addab82bc6c117c7b103899964e886d919a12bdd3a775a2d
```


### Developer portal and service builds, 2026-12-25

[Backstage 1.58.0](https://github.com/backstage/backstage/releases/tag/v1.58.0)
changes the default backend logger. The platform uses createBackend without custom transports.
[Chart 2.13.0](https://backstage.github.io/charts/index.yaml) declares Kubernetes >=1.19.0-0
and app 1.55.2. Its downloaded archive matched index SHA256
`4854c867e12d64096aa1753629490b35ca3f0b2c74fa9bda793997ef555b9565`.
Helm rendered both config arguments, UID 1000 and the 0.2.0 platform image with bundled
PostgreSQL disabled. Version 1.58.0 uses a release-specific generated scaffold and a
checked-in Yarn lock. The previous ignored scaffold stays untouched.

| Dependency | Previous | Target | Basis |
|---|---|---|---|
| create-app | 0.8.3 | 0.9.5 | [Backstage release manifest](https://versions.backstage.io/v1/releases/1.58.0/manifest.json) |
| Gitea scaffolder backend | 0.2.21 | 0.2.28 | Release manifest |
| Kubernetes backend and frontend | 0.21.4 and 0.12.19 | 0.22.0 and 0.12.26 | Release manifest |
| Roadie Argo CD | 2.12.5 | 2.14.0 | [npm](https://registry.npmjs.org/@roadiehq%2fbackstage-plugin-argo-cd/latest) |
| pg | 8.23.0 | 8.23.1 | [npm](https://registry.npmjs.org/pg/latest) |
| Yarn core | 4.9.1 | 4.9.3 | [npm](https://registry.npmjs.org/@yarnpkg%2fcore/latest), plain got dependency |
| Yarn CLI | 4.4.1 | 4.13.0 | create-app owns yarnPath, packageManager and the 3-day age gate. [Upstream CLI](https://registry.npmjs.org/@yarnpkg%2fcli-dist/latest) 4.19.0 held to keep the scaffold intact |
| Node runtime | 24-trixie-slim | 24.24.0-trixie-slim | [Node releases](https://nodejs.org/dist/index.json). 26.15.1 would require a separate Corepack install and a coordinated host ABI change. Scaffold supports ^24.15.0 or ^26.13.0 |
| Service API | scaffolder.backstage.io/v1beta3 | unchanged | [Template format](https://backstage.io/docs/features/software-templates/writing-templates/). Standard library only, Go module language level 1.27 and scratch runtime remain appropriate |

All four Docker Hub tags advertised linux/arm64 and linux/amd64. Native pulls returned
the following manifest digests. The postgres, node and rootless build users returned
UIDs 999, 1000 and 1000 respectively via id. Go defaults to root. The workflow pins UID 1000.

| Image | SHA256 |
|---|---|
| [postgres:19.0](https://hub.docker.com/v2/repositories/library/postgres/tags/19.0) | `a3b48114862b375a73475637947e96ac529f8833eb805f85e9b3c7257e5f03e8` |
| [node:24.24.0-trixie-slim](https://hub.docker.com/v2/repositories/library/node/tags/24.24.0-trixie-slim) | `fc3d17e5f2086c620cceb5410af6a7b1e44e6e3079865fbd991101784c896fe6` |
| [golang:1.27.5](https://hub.docker.com/v2/repositories/library/golang/tags/1.27.5) | `3e9fdd830830e9c6005d172aefd8a14aa1fd193c9975c6cb244b7810173f6d1a` |
| [moby/buildkit:v0.35.2-rootless](https://hub.docker.com/v2/repositories/moby/buildkit/tags/v0.35.2-rootless) | `0d706fe3ed5604c894881c3c2b15a15f786f90520c3e40d3954b93c03db52585` |

[PostgreSQL 19.0](https://www.postgresql.org/support/versioning/) uses
[the 18+ volume layout](https://github.com/docker-library/postgres/pull/1259).
Mount a fresh PVC at /var/lib/postgresql and set PGDATA to /var/lib/postgresql/19/docker.
Reusing version 17 data requires pg_upgrade or a dump and restore.
[Go 1.27.5](https://go.dev/doc/devel/release#go1.27.5) updates CI and Docker together.
[BuildKit 0.35.2](https://github.com/moby/buildkit/releases/tag/v0.35.2) fixes state directory
escapes and malformed build input denial of service. Keep untrusted CI off this local system.

The production Yarn audit initially returned 41 high or critical records. Updating node-gyp
10.3.1 to 13.2.0, Yarn core's tar 7.5.24 to 8.1.12 and websocket-driver 0.7.5 to 0.8.3
removed both critical findings, [tar](https://github.com/advisories/GHSA-23hp-3jrh-7fpw)
and [websocket-driver](https://github.com/advisories/GHSA-v36f-rjg3-3v46).
Three high findings remain. domutils 2.8.0 has
[selector](https://github.com/advisories/GHSA-42h4-gpjh-8xhf) and
[feed](https://github.com/advisories/GHSA-67qx-9g9r-35qr) CPU or memory risks through
css-select 4.3.0. The first published unaffected domutils 4.x release is 4.1.0. React Router 6.30.6 has a
[path matching DoS](https://github.com/advisories/GHSA-x8j4-g9rr-8j87), fixed in 7.18.3.
Both fixes require incompatible major ranges in scaffold dependencies. Limit access to
trusted local users and trusted documents. Recheck when the parent packages support them.
Yarn reported peer warnings for React, testing libraries and typings. TypeScript,
the frontend and backend bundles, and 11 portal wiring checks passed.
## GitOps, networking, secrets and admission evidence

Research and render checks ran on 2026-12-25. All six HTTPS archives matched the SHA-256 values in the Helm indexes. Helm pulled the [Envoy OCI chart](https://hub.docker.com/r/envoyproxy/gateway-helm/tags) at `sha256:6f8228d0f6828ae86956ac0654d64d5687b6cfc61af41dc163f69e42f1599058`. All seven charts rendered using project values and CRDs for Kubernetes 1.36.4. Chart minimums alone do not establish runtime compatibility.

| Dependency | Compatibility and migration | Security review |
|---|---|---|
| [Argo CD](https://argo-cd.readthedocs.io/en/stable/operator-manual/installation/) | 3.6 covers Kubernetes 1.34 through 1.37. [3.5](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/3.4-3.5/) adopts Helm 4 with stricter OCI TLS. Docker Hub already uses TLS. [3.6](https://argo-cd.readthedocs.io/en/stable/operator-manual/upgrading/3.5-3.6/) enables server-side diff with server-side apply. Check drift after sync. | [Repo-server execution via symlinks](https://github.com/argoproj/argo-cd/security/advisories/GHSA-32j2-vqvw-hj3m) fixed in 3.6.7. |
| [Gitea](https://github.com/go-gitea/gitea/releases/tag/v28.0.0) | Chart 12.7.0 defaults to 1.27.0. Override with 28.5.0 rootless by tag and digest. Keep SQLite and Recreate. The [egress setting](https://github.com/go-gitea/gitea/blob/v28.5.0/custom/conf/app.example.ini) moved to security. Permit private destinations on the Argo Events port 12000. Pin the optional Helm connection test to BusyBox 1.38.0. Verify admin provisioning, pushes and webhook delivery live. | [LFS mirror hook overwrite](https://github.com/go-gitea/gitea/security/advisories/GHSA-8g5w-8wjf-8gmg) affects versions through 28.4.0. |
| [Job tools](https://hub.docker.com/r/alpine/k8s/tags) | 1.38.0 available. Use 1.36.8 to match the API server minor for both Jobs. | Keep numeric UID 65534. |
| [cert-manager](https://cert-manager.io/docs/releases/) | 1.22 tested with 1.34 through 1.37. Preserve CA issuers and wildcard certificates. | [ACME challenge bypass](https://github.com/cert-manager/cert-manager/security/advisories/GHSA-8rvj-mm4h-c258) affected 1.20.2. Local issuers do not require ACME. |
| [Envoy Gateway](https://gateway.envoyproxy.io/news/releases/matrix/) | 1.10 covers 1.34 through 1.37 with bundled Gateway API 1.6.1. Keep the NodePort data plane. | [Certificate validation issue](https://github.com/envoyproxy/gateway/security/advisories/GHSA-hj9h-c8g8-hvq5) fixed in 1.10.1. |
| [OpenBao](https://github.com/openbao/openbao/releases/tag/v2.7.4) | Chart needs Kubernetes 1.30 or later. Seed Job uses the same 2.7.4 image as the server. Dev mode loses in-memory secrets on restart. | [MySQL file access](https://github.com/openbao/openbao/security/advisories/GHSA-g232-fw5f-824v) fixed in 2.7.4. The platform uses KV v2. |
| [External Secrets](https://external-secrets.io/latest/introduction/stability-support/) | 3.0 chart accepts Kubernetes 1.30 or later. Upstream tests 1.37 only. Verify on 1.36 with the actual ClusterSecretStore and both v1 ExternalSecrets. [Major changes](https://github.com/external-secrets/external-secrets/releases/tag/v3.0.0) harden target ownership and deletion. Keep explicit Owner and Retain. | [ClusterSecretStore bypass](https://github.com/external-secrets/external-secrets/security/advisories/GHSA-ghx2-3pvr-6px5) fixed in 2.15.0. |
| [Kyverno](https://kyverno.io/docs/installation/releases/) | 1.20 supports 1.34 through 1.37. [1.19](https://release-1-19-0.kyverno.io/docs/installation/releases/) reached end of life with 1.20 and covered through 1.35. | [Privilege escalation](https://github.com/kyverno/kyverno/security/advisories/GHSA-39w8-hv5g-f73w) patched in 1.19.2. Legacy policies no longer execute on 1.20. |

The [Kyverno migration](https://kyverno.io/docs/guides/migration-to-cel/) replaces all seven ClusterPolicies with [ValidatingPolicy](https://kyverno.io/docs/policy-types/validating-policy/) resources. The checks retain the namespace selector, controller generation, admission and background evaluation. The four baseline policies always use Audit. Change the three golden-path action lists from Audit to Deny only after phase 6. Argo CD now checks conditionStatus.ready. The phase gates read the new API and verify policy reports and rejection. The [Kyverno 1.20 CLI](https://github.com/kyverno/kyverno/releases/tag/v1.20.0) verified all seven expressions with a valid Pod and reported all seven violations for a privileged, unlabelled Pod with an external latest image and missing probes and resource settings. This offline result does not verify live admission.

Docker Buildx found Linux amd64 and arm64 for each image below. These are index digests observed during research. Helm manages the controller images.

| Image | SHA-256 index |
|---|---|
| `busybox:1.38.0` | `sha256:850f8d5ddea5167d5818f023fbbf809d9dcffc9d3c844e597e26b27b401ab7d5` |
| `docker.gitea.com/gitea:28.5.0-rootless` | `sha256:90653821ae0010ec43d8cc186521dc4a967f24c48b28cece3200468e5409da06` |
| `docker.io/envoyproxy/gateway:v1.10.1` | `sha256:2a44052a88f02ae07e693543b19f88a8b800e6487433b9ec63d3eefff05cf9fd` |
| `docker.io/envoyproxy/ratelimit:a7a61514` | `sha256:0277b070ac7c1856d7bf430cecc413d84d7cb2023443e8560aaa12d30aba6e55` |
| `ecr-public.aws.com/docker/library/redis:8.6.4-alpine` | `sha256:2cc044fc5a07c9b701f8f1255a309ae9ad7856e694ac03513bf3648c01e40763` |
| `ghcr.io/external-secrets/external-secrets:v3.0.0` | `sha256:2400b8eb28f4e58ddfba772facbe46bb8cffd0dae3c8d66a75bfe8744d1c2069` |
| `ghcr.io/kyverno/readiness-checker:v1.20.0` | `sha256:6079a30d75fe7ba868a5a7e5dfa71ee92a3a8bae97adcea1c8cfb1009280ee6c` |
| `quay.io/argoproj/argocd:v3.6.7` | `sha256:a7a33ec4006a976e962585ba7333777e5c065ba92e7860b4d5f8a91f6e826910` |
| `quay.io/jetstack/cert-manager-cainjector:v1.22.0` | `sha256:bdadc8b553f396f148ad62586b573f8faf47a1e4fc4891114374e1ac387aa7ca` |
| `quay.io/jetstack/cert-manager-controller:v1.22.0` | `sha256:cf1702d844d598bb53e8a4dd4effe4f841b3794859283f82fb8f450dd0e46802` |
| `quay.io/jetstack/cert-manager-startupapicheck:v1.22.0` | `sha256:311055fc234654f6a1fa2d2ab3056e4e50c78bd5bad8874122da53ff19cb151b` |
| `quay.io/jetstack/cert-manager-webhook:v1.22.0` | `sha256:22153db422d5069ee492b77d62891e4b8b9ab9dd11f18eaee0ff24d4af89ee5b` |
| `quay.io/openbao/openbao:2.7.4` | `sha256:6e7c059d654591ae0bc342e9d86d7f8e8c63ecc3353d1b7ea9087da302969908` |
| `reg.kyverno.io/kyverno/background-controller:v1.20.0` | `sha256:c72df38320a48fc9de10f9d23d087a117853bb08207b7f60f6d1e8457fb3ddb7` |
| `reg.kyverno.io/kyverno/cleanup-controller:v1.20.0` | `sha256:0f9ce0c203561c52499e871a987ff987371f57385fcafe7af1a01dfd6db1feee` |
| `reg.kyverno.io/kyverno/kyverno-cli:v1.20.0` | `sha256:bd2b8b7c9d550ecf04e0bacaf351adce2f82ce67fd3f291075edcee7f8ab4ab4` |
| `reg.kyverno.io/kyverno/kyverno:v1.20.0` | `sha256:9de49c5416ea536f00a205527197ac048abdf32c5a75d633cd9afff8928f359d` |
| `reg.kyverno.io/kyverno/kyvernopre:v1.20.0` | `sha256:339067e083430e0c97007541bef9cfdbac89bee13f7228772c77ae8aead14b8b` |
| `reg.kyverno.io/kyverno/reports-controller:v1.20.0` | `sha256:f54e3cc106fadb1a615d0ec11c42f741f51d3580a5f70dfbe7bd7ec58864ef03` |
| `alpine/k8s:1.36.8` | `sha256:b8b23ddaa464e75889d71fcd8581d19bcad4d0b84d42ee7532afe2806031c034` |

## Final image and schema preflight

The multi-stage Backstage 0.2.0 build completed. Its local image index is
`sha256:236bfd9e3f6813f5809a05c86eef43f8901fac3f29edb7276b071ecd3d3ce71f`.
The runtime Trivy scan found 52 high Debian package findings, all without a
reported fixed version, and no critical findings. Trivy reported no Node package
findings in this runtime scan. The separate Yarn audit findings above remain open.
Kubeconform checked 231 resources across ten files, with 159 valid, zero invalid,
zero errors and 72 skipped for missing schemas. Live CRD admission remains to be
verified during installation.

## Installation and final acceptance evidence

25 inventory entries were evaluated. 22 changed their application or chart version,
two were current (Kind and the scaffolder API), and one retained its original node
image for compatibility. The upgraded job-tools image also stays below the newest
minor to match the Kubernetes server. The two compatibility holds therefore overlap
with the upgrade count by one. The matrix above records every component's versions.
Additional independently versioned dependencies, including CLIs, plugins, controllers,
chart subcomponents and CI inputs, are covered in the domain sections.

Local Gitea was used for the clean installation. The old repository mirrors were
verified with git fsck and compared to the live refs before destruction. Only the three
Kind nodes, their project volumes and local registry were removed. The new cluster
uses the pinned Kind node and registry 3.1.5 digest. The full installation procedure
in [provision/README.md](../provision/README.md) reproduces these steps. Initial worker
readiness, secret initialization, and the initial service image placeholder caused
transient failures which cleared without bypassing a gate or changing admission controls.

| Phase | Tests passed | Evidence |
|---|---:|---|
| 0 | 5 | Bare Kind, correct Kubernetes minor, host push, node pull, pod registry reachability |
| 1 | 6 | Argo CD, Gateway, local CA, NodePorts, redirect |
| 2 | 6 | OpenBao, ESO targets, Audit admission and report |
| 3 | 5 | Prometheus, Grafana, Loki logs, OTLP trace |
| 4 | 5 | Delivery controllers, hello Workflow, CRDs and webhook |
| 5 | 6 | PostgreSQL, Backstage catalog, TLS UI and Argo CD authentication |
| 6 | 10 | Webhook readiness, scaffolder task, CI tag, service canary and metrics |
| 7 | 5 | Scoped Deny, baseline Audit, healthy service under enforcement |

The final `doctor` and `status` passed. The cluster-free suite passed 77 tests;
48 live-only tests were skipped as designed. `test-live` passed 43 tests, with
five installation-only deselections: bare cluster and registry write from phase 0,
Audit actions and admission report from phase 2, and the CI workflow completion
from phase 6 (CI workflows are transient). All five passed at their own gates.
No applicable test remained skipped. Final phase gates and commands are recorded
in [upgrade-progress.md](upgrade-progress.md).

The live snapshot at final acceptance had 30 of 30 Synced and Healthy Applications;
three nodes were Ready, 62 pods Running and four Succeeded. All Deployments,
StatefulSets and DaemonSets had their required replicas available. No containers
were waiting and no pods were Pending or Failed. All 110 CRDs were Established.
All seven HTTPRoutes reported Accepted and ResolvedRefs; the Gateway reported
Programmed. Root and wildcard certificates were Ready, expiring 2036-12-22 and
2027-03-25 respectively. The two ExternalSecrets reported SecretSynced and Ready.
All 16 chart Application revisions matched components.yaml and the bootstrap Helm
release was argo-cd-10.20.14 (v3.6.7). Running image IDs matched the verified upstream
indexes for the selected versions. The digest-pinned Gitea image reported 28.5.0
through its API; Backstage reported 1.58.0 from backstage.json on image 0.2.0 and
PostgreSQL reported 19.0 from the running binary. The registry endpoint responded
and hello-go answered over TLS. Prometheus reported 22 of 22 active targets up.

Backstage Scaffolder task ba117da1-41ea-494e-82ed-4370cf53bb13 registered hello-go.
CI workflow ci-go-service-nrkr5 built 609af26ee7a9. Its tag-bump commit was
502caa9a03a99eff5347f4249c51addc554203ae. The Phase 7 service commit
02d2c687658718032bc811df6d96fe664f61cde5 triggered ci-go-service-fsv5b under Deny.
That workflow Succeeded, published 02d2c6876587, and committed the resulting tag
at 0439a1d36f51a33b53bb6ffbfaa1b0dfaf396dfa. The observed canary paused at step 1,
then completed step 2 with both replicas Ready. KEDA reported Ready, no fallback,
and minimum two replicas. Its inactive trigger is expected at idle service load.

### Seven manifest defect classes

1. The platform tree has no unresolved placeholders; intentional reference placeholders remain.
2. Offline security-context tests passed. Backstage, PostgreSQL, Gitea and OpenBao ran as UIDs
   1000, 999, 1000 and 100. The service pod runs as 65532. No container config errors occurred.
3. Static registry/repository checks passed; image pulls and both CI pushes completed.
4. The running Backstage user can traverse /app, read the backend package and serve its API.
5. The Gitea automation token copies match in argocd, ci and backstage. The PostgreSQL Secret
   and both workload password values match and a TCP password-authenticated SQL query succeeded.
   No credential values were written into the evidence. The provider and ExternalSecrets are Ready.
6. The custom health check contract and live CRD/condition checks passed, including CEL policy
   readiness and child Applications.
7. Seven live HTTPRoutes were Accepted and ResolvedRefs, the Gateway is Programmed, and each
   host passed TLS route checks. The correct NodePorts were verified in phase 1.

Backstage's Kubernetes service account lists pods and cannot create pods or read Secrets.
The CI sensor can create Workflows in ci and cannot create them in default. The portal's
Argo CD token authenticates as its restricted account. Golden-path admission denies the
external latest image, absent labels, probes and resource limits only in the enrolled namespace.

## Resource consumption comparison

The baseline and final snapshots were taken on the same 6 CPU, 15.6 GiB VM. Docker CPU
and memory are point-in-time samples. Docker disk figures include cached host images and
build cache; they do not attribute every byte to the platform. The final sample was captured
before additional security analysis image pulls.

| Metric | Before | After | Change |
|---|---:|---:|---:|
| Four container CPU | 50.3% | 53.63% | +3.33 percentage points |
| Four container memory | 9.42 GiB | 9.20 GiB | -0.22 GiB |
| Docker images | 8.394 GB | 11.45 GB | +3.06 GB |
| Docker volumes | 18.75 GB | 17.44 GB | -1.31 GB |
| Build cache | 6.295 GB | 8.327 GB | +2.03 GB |
| Pods | 66 | 66 | 0 |
| Container restarts | 2 | 2 | 0 |
| Scheduling warning records | 0 at baseline snapshot | 5 historical startup records | Resolved |
| OOMKilled events | 0 observed | 0 observed | 0 |

Final Prometheus metrics measured 0.232 CPU cores across named containers over five minutes
and 7.17 GiB container working-set memory. Comparable baseline Prometheus metrics were not
retained. The final cluster had no failed scheduling conditions or unresolved critical events.
The warning history contains expected policy violations and resolved startup and placeholder
image errors; it contains no current failed workloads. No metrics-server was installed.

Initial startup elapsed time was not measured in the old deployment. From the new cluster's
first node creation (10:26:55 UTC) to the initial phase 7 healthy canary (10:53:08 UTC) was
26 minutes 13 seconds, including the interval between execution stages. The foundation root
started at 10:35:04 UTC and converged at 10:41:09 UTC, about 6 minutes. A like-for-like startup
comparison is unavailable. The VM resource floor remains 14 GiB and six CPUs; the recommended
16 GB and six CPUs remains sufficient. The larger image and build-cache footprint motivates
an updated disk recommendation of 45 GB free.

The final Tempo check also searched for the earlier phase 3 probe, found two traces and
retrieved trace be26f6b7d310cb1ef485a74e4a9925d9 via a blocks-only query. This verifies
flushed block retrieval as well as the immediate OTLP ingestion test.
[Tempo query API](https://grafana.com/docs/tempo/latest/api_docs/).

## Expanded security review

Trivy 0.77.0 scanned the exact selected upstream image indexes and CI inputs, the
previously built Backstage runtime, the local service image, and the ten bundled Kind
system images exported from the node's content store. The retained scan database was
used on 2026-12-25. Five initial scans encountered a shared cache lock; each passed
when retried sequentially. The [security findings CSV](dependency-security-findings.csv)
contains the image, target binary or OS, advisory, package version, reported fix and source
URL for every high and critical record. It includes evaluated alternatives separately.
The selected set of 63 image scans yielded 1,940 high and 36 critical records (278 and
14 distinct advisory IDs respectively). Records repeat across packages and images.
The local hello-go runtime image had no high or critical results. The runtime Backstage
scan found 52 high Debian findings without reported fixes and no critical findings. Its
Yarn production audit separately found the three compatibility-held high advisories
listed above. Scanner results identify affected package versions and do not establish
runtime reachability or exploitability by themselves.

### Critical findings and compatibility decisions

| Affected area | Critical advisories | Decision and mitigation |
|---|---|---|
| Kind node, Kubernetes 1.36.4, CoreDNS 1.14.2 and etcd 3.6.8 | CVE-2026-37236, CVE-2026-33186; Kind OS CVE-2026-111497, CVE-2026-13221, CVE-2026-42496, CVE-2026-8376 | Package fixes are listed in the CSV (grpc-gateway v2.29.0 and gRPC 1.79.3 among them). Retain the published digest until a compatible Kind node release incorporates fixes. Kubernetes 1.37 exceeds the validated KEDA matrix. Keep the API local, node containers private and access restricted to trusted developers. |
| Kindnetd bundled image | CVE-2026-31789, CVE-2025-68121 | The OpenSSL advisory concerns a 32-bit certificate handling path; the Go TLS finding requires patched Go builds. Both package fixes are listed. Keep Kind bundled networking and upgrade with the supported Kind node image. |
| Argo CD, Events, Rollouts and Workflows binaries | CVE-2026-37236 | Affected grpc-gateway v1.16.0 has no published fix in that major line. The supported current controller images already contain the other upstream advisory fixes documented above. Restrict the local UIs and CI to trusted users, preserve RBAC, and avoid adding method-only proxy authorization rules. Runtime reachability of each vulnerable library call is unverified. |
| PostgreSQL 19.0 | CVE-2026-6653 (libxml2), CVE-2025-68121 (gosu Go TLS) | The official 19.0 Debian image is the current pinned digest. The scanner reports no fixed libxml2 package. gosu is a startup helper and the pod runs as numeric UID 999. Alternative 19.0-bookworm had four critical findings; 19.0-alpine had one, the same gosu finding. Alpine changes the OS, libc and database image user while leaving that finding. Keep the validated versioned PostgreSQL volume and ClusterIP access restricted to trusted local workloads; avoid untrusted XML input. |
| Go builder 1.27.5 | CVE-2026-143060, CVE-2026-146371, CVE-2026-157425, CVE-2026-157469, CVE-2026-60002 | Findings involve Debian kernel development headers and OpenSSH client. No fixes reported for these packages. The runtime is scratch; the builder is an ephemeral CI input. Keep CI restricted to trusted repos and inputs. |

The official [grpc-gateway advisory](https://github.com/advisories/GHSA-6gx8-r37x-4vw8)
describes HTTP method override bypass of upstream method-based authorization. It is fixed
in the v2 line at 2.29.0; the legacy v1 line remains affected. The Kind release notes
list the pinned node images, and the [KEDA compatibility matrix](https://keda.sh/docs/2.21/operate/cluster/)
sets the supported Kubernetes line. [Kind 0.33.0 release](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0).
For high findings, the CSV distinguishes package fixes from those without a published fix.
A package fix is not necessarily available in a newer compatible upstream container.
Use vendor-rebuilt images and compatible controller releases when published. Do not patch
running containers or replace bundled system images independently of Kind's supported release.

The final acceptance scan identified three critical records in the chart-mapped NATS
config reloader 0.23.0. Registry metadata confirmed 0.25.0 as the newer stable image,
with linux/arm64 and linux/amd64, index digest
`sha256:24bacde6b844f8875f93424ed153d33b3d9e9367fcccc14b683eb71fab3a4d8c`.
Its scan found zero critical and 21 high records, compared with three critical and 58
high in 0.23.0. Its isolated CLI accepted the same `-pid` and `-config` options.
The GitOps chart values explicitly map the installed JetStream 2.14.4 to 0.25.0.
[Registry metadata](https://hub.docker.com/v2/repositories/natsio/nats-server-config-reloader/tags/0.25.0).

### Host toolchain and remaining holds

Final review resolved Python 3.15.3 (released 2026-12-08) and verified that the
existing PyYAML 6.0.5 lock already includes cp315 arm64 macOS and amd64 Linux
wheels. The official GitHub Actions Python manifest lists stable 3.15.3 for Linux
arm64 and amd64. The project pin and setup-python workflow now match. `uv lock --check`
passed and Devbox doctor and the full offline suite passed using Python 3.15.3.
[Python release](https://www.python.org/downloads/release/python-3153/),
[CI Python versions](https://github.com/actions/python-versions/blob/main/versions-manifest.json).

Devbox itself is 0.23.2, the latest upstream release verified on the research date.
Rancher Desktop is 1.25.0, its latest upstream release; the host Docker client is
29.9.3-rd and engine 29.9.2. Moby publishes 29.10.2 but the engine is managed by
Rancher Desktop. Keep the host installation as provided and validate the project
on its supported engine. No host-wide tool upgrade or factory reset was needed.
[Devbox release](https://github.com/jetify-com/devbox/releases/tag/0.23.2),
[Rancher Desktop release](https://github.com/rancher-sandbox/rancher-desktop/releases/tag/v1.25.0),
[Moby release](https://github.com/moby/moby/releases/tag/docker-v29.10.2).

Perl 5.44.0 is the latest stable release but `devbox search perl@5.44.0` returned
no result; 5.42.3 is its current resolved Apple Silicon package. Go 1.27.5 is used
in CI; Devbox search for that exact host version also returned no result and the
host stays on 1.27.4. The highest kubectl search results were 1.37.4, outside the
chosen server minor; the latest available 1.36 Devbox pin is 1.36.3. Registry,
Backstage runtime and the golden-path Go builders all used the selected native
architecture. The bundled Kubernetes node, CNI and storage helpers remain tied to
the published Kind node digest. [Perl releases](https://www.cpan.org/src/README.html).

## Reloader-corrected deployment

GitOps commit 9979a55 installed the reloader 0.25.0 on all three JetStream pods.
Their image IDs matched the verified digest and all three StatefulSet replicas
became Ready. The webhook listener and Sensor readiness gate passed. A new Git
verification commit a33271659485bd3c8a46e8a3975b56e2d5183e09 triggered
ci-go-service-pfj2h, which Succeeded. Its tag-bump commit was
5d88abc98375ad74011fc6ea99b06a90875902f6. The canary entered its timed pause and
completed healthy with two ready replicas on tag a33271659485. Both service image
IDs matched registry digest
`sha256:1bd0c195300ad2b97f20d313831478cf76fb334d869a71870f5a0bffd55b91fb`.
The final image Trivy scan reported zero high or critical findings. The golden-path
Deny policies remained active throughout the new deployment.

The final mandatory live suite passed again using Python 3.15.3: 43 passed, five
installation-specific deselections. Doctor and the offline suite also passed with
that interpreter (77 passes, 48 expected live-only skips). The actual live Application
name set exactly matched the 30 expected names from the platform roots and service.
35 Deployments, seven StatefulSets and three DaemonSets were available. All 110 CRDs,
two certificates, two ExternalSecrets, the ClusterSecretStore and the Gateway were
ready, and all seven routes were accepted and resolved. Final post-correction snapshot:
66 pods, 61 Running and five Succeeded, zero waiting containers, two restarts and no
observed OOMKilled conditions. The service was Healthy with two replicas, KEDA Ready.

The post-correction Docker snapshot was 42.96% CPU and 9.32 GiB memory for the four
project containers. Compared with the original baseline, CPU decreased 7.34 percentage
points and memory decreased 0.10 GiB. Docker images were 11.45 GB, volumes 17.49 GB,
and build cache 8.327 GB. These measurements confirm the same VM sizing remains adequate.
The system and service images scanned for further analysis remain in normal project cache;
no host-wide cleanup was performed.

Helm rendered all 17 selected charts for Kubernetes 1.36.4. Kubeconform checked 511
rendered resources in 17 files: 362 valid, zero invalid, zero errors and 149 skipped for
missing external schemas. The live API admitted the installed CRDs and resources, and
phase gates verified conditions and behavior. The schema skips were documented with the
live results rather than treating them as schema passes. The new mapping renders with the
exact pinned sidecar and does not change provisioning or bootstrap order. Reconciliation
and end-to-end CI after the correction verify the changed runtime configuration without
another destructive rebuild.

## Consistency and final Git review

The component validator found all 25 entries pinned. The generated version table matched
components.yaml; uv lock check passed and the immutable Yarn lock matched the built scaffold.
The Devbox package lock, chart targets, reference tree parity including source substitutions
and final policy actions, provision and builder pins, health checks, YAML and shell contracts
are asserted in the 77-test cluster-free suite. The Python toolchain test now also verifies
the workflow and project Python versions agree. Manifest migrations remove ClusterPolicy
and its deprecated failure action; `policies.kyverno.io/v1` policies and controller readiness
are tested. Kustomize's v1beta1 configuration identifier and Backstage's v1beta3 template
identifier are tool-specific formats, not removed served Kubernetes APIs.

Source and lockfile review found no temporary debug configuration, unrelated user changes,
or real credentials. Trivy secret scan of the staged Git archive reported zero findings.
The local Gitea/OpenBao/Grafana development credentials remain the documented disposable
credentials. The clean rebuild and subsequent reconciliation changes were committed locally.
No external GitHub repository was pushed and no external PR was created. Hosted GitHub
Actions execution remains unverified; the workflow's pins and matching offline checks ran
locally. The original specification is retained as part of this execution's record.

The following limitations remain documented: upstream package advisories and compatible
image release holds above; no baseline startup duration or Prometheus resource snapshot;
no direct GitHub Git source deployment during this local Gitea execution; no cloud or
AI layer; ephemeral OpenBao and Tempo data. These limitations do not represent failed
installation or live gates. Recovery, rollback and disk sizing guidance is in
[provision/README.md](../provision/README.md) and [prerequisites.md](prerequisites.md).

### Commits and file inventory

The upgrade began at 37f63ee. The implementation and installation checkpoints are:

- `bd88c4b` Record pre-upgrade cluster and test baseline
- `70b232c` Refresh the Devbox and Python locks, Actions and registry probes
- `3fe7441` Build Backstage 1.58 from an immutable Yarn lock and update Postgres and service builders
- `26951f5` Refresh telemetry and delivery charts and migrate Tempo and JetStream
- `8dd4a20` Upgrade GitOps and governance controllers and complete offline preflight
- `a9fdca7` Record clean rebuild and passing phase 0 gate
- `647532f` Record passing phase 1 gate
- `16a69ea` Record passing phase 2 gate
- `80babeb` Record passing phase 3 gate
- `c18f7f8` Record passing phase 4 gate
- `b2209ab` Record passing phase 5 gate
- `883ad1e` Record passing phase 6 golden-path gate
- `8289286` Enforce golden-path validating policies after successful CI gate
- `7652db7` Record passing phase 7 and enforced canary checkpoint
- `9979a55` Pin patched JetStream config reloader
- `e47b306` Upgrade and align Python toolchain pins to 3.15.3
- `f0df928` Upgrade JetStream to patched NATS 2.14.11
- `994227e` Patch JetStream metrics exporter to 0.20.3

The final documentation and verification checkpoint is committed separately. The complete
file inventory is reproducible using `git diff --name-only 37f63ee..HEAD`. It includes the
component inventory, version and package locks, CI workflow, Devbox and Python pins,
Backstage Dockerfile and immutable build script, mirrored foundation and self-service
manifests, provisioning and denial scripts, tests, phase specifications, and updated project
documentation. The security CSV captures the individual high/critical package records.

### Acceptance checklist

| Criterion | Evidence |
|---|---|
| All component and additional dependencies evaluated | 25-row matrix, tool and image sections; compatibility holds and security CSV |
| Safe compatible upgrades implemented, deferred versions explained | Verified release/download evidence, rendered chart targets, reloader fix, Python final upgrade and compatibility notes |
| Synchronized dependency inventories and locks | Component validator, version generator check, uv lock check, immutable Yarn install, Devbox lock and tree contract tests |
| Clean rebuild and reproducible installation | Project scripts, fresh Kind and registry, preserved source mirrors, phase gates, final correction rendered and reconciled |
| All applicable phase, offline and live tests pass | 48 installation checks, 77 offline and 43 final live checks; five expected live exclusions exercised at installation |
| Expected Argo CD Applications Synced and Healthy | Exact expected set of 30, all verified from final live snapshot |
| Newly scaffolded service and CI deploy | Backstage task and first workflow, registry tag, TLS and Prometheus checks |
| Deployment under enforcement | Two subsequent successful CI workflows and healthy canaries while Deny active |
| Documentation reflects implementation | README, status, architecture, decisions, prerequisites, provision guide, components, specs and this report |
| Project changes committed and source reviewed | Local commits, final secret scan and version/tree checks; no external push |
| No unresolved upgrade regression | Healthy final workloads, route, secret, CRD and policy conditions, no waiting containers, passing integration tests |

### Additional official advisory review

The final review reused the retained official advisories for Argo CD, Gitea,
cert-manager, Envoy Gateway, OpenBao, ESO and Kyverno. It also checked repository
advisory metadata for Distribution, Prometheus Operator, Prometheus, Grafana,
Loki, Alloy, Tempo, both OpenTelemetry repositories, Argo Workflows, Events,
Rollouts, KEDA, Backstage, BuildKit, Go, NATS, PostgreSQL, pytest, PyYAML, uv and
the three upgraded GitHub Actions on 2026-12-25. PostgreSQL's own security page
identifies minor releases as the security update path; the selected 19.0 is the
current major's release. [PostgreSQL security](https://www.postgresql.org/support/security/).
Absence of repository advisories alone is not proof of safety, which is why the
container and application scans were collected.

Additional examples of fixed upstream advisories include Distribution's forwarded
header denial of service (3.1.5), Argo Events privileged EventSource/Sensor access
(fixed in 1.9.6), KEDA file-read and credential issues (2.21.2), and uv's root
certificate removal (0.13.4). Backstage's locked integration 2.4.0, backend-defaults
0.20.0, scaffolder 4.3.2 and catalog 4.1.0 exceed the published affected ranges in its
recent repository advisories. The Tempo distributed memcached advisory concerns an
unused component and old Alpine package. The old Grafana ResourcePicker XSS
advisory does not identify a fixed release; keep trusted editor access only.
[Distribution advisory](https://github.com/advisories/GHSA-xg3h-gv6q-4qgx),
[Argo Events advisory](https://github.com/advisories/GHSA-hmp7-x699-cvhq),
[KEDA advisory](https://github.com/advisories/GHSA-g2j2-cwr8-7p65),
[uv advisory](https://github.com/advisories/GHSA-hq85-5cpj-mr62),
[Backstage advisory catalog](https://github.com/backstage/backstage/security/advisories).

NATS 2.14.4, initially selected from the controller chart's explicit mapping,
was affected by current high-severity leafnode, authorization and route advisories.
The fixes landed in the 2.14 patch series, notably 2.14.10. The newest stable same-minor
release on the execution date is 2.14.11; the official release notes include JetStream
and reload fixes. The verified image digest is
`sha256:58d48332a141c3659b2fae4aa1497ef6723cd7f106c6fe66635e9f79f142d85d`,
with linux/amd64 and linux/arm64 registry entries. The scan of 2.14.11 reported zero
high or critical findings versus 18 highs in 2.14.4. The controller's explicit mapping
and the EventBus version now agree on 2.14.11, and the dependency consistency assertion
checks the two. NATS 2.15.4 remains the newest upstream minor; it is outside the selected
chart-mapped minor line and has no upstream controller mapping in this chart release.
[NATS 2.14.11 release](https://github.com/nats-io/nats-server/releases/tag/v2.14.11),
[NATS security advisories](https://github.com/nats-io/nats-server/security/advisories),
[registry tag](https://hub.docker.com/v2/repositories/library/nats/tags/2.14.11).

The latest stable metrics exporter patch is 0.20.3, with digest
`sha256:4b8ddc1c86fec360b5cd3d5e1fbc6fb52bdafd5805bba3901cc52926538af255`
and verified linux/amd64 and linux/arm64 images. The release contains dependency
updates and the scan reports 22 high and zero critical entries, down from 53 high
entries in the mapped 0.20.1 build. Its isolated CLI supports every flag used by
the EventBus (`connz`, `routez`, `subz`, `varz`, `prefix`, `use_internal_server_id`
and `jsz`). Pin the exact digest in the selected controller mapping.
[Exporter release](https://github.com/nats-io/prometheus-nats-exporter/releases/tag/v0.20.3),
[registry tag](https://hub.docker.com/v2/repositories/natsio/prometheus-nats-exporter/tags/0.20.3).

## Final NATS security correction and service evidence

Commit f0df928 changed the selected NATS version to 2.14.11 and kept JetStream
replicas and configuration unchanged. The foundation root observed the mapping
before the self-service root's Git poll, briefly degrading the old-version
EventBus. Both roots reconciled automatically and all three NATS StatefulSet
replicas completed on the verified digest. The webhook readiness test passed.
Service verification commit 60dc9a08b29b85110a440f2f8d27a86ebfe39f53 triggered
ci-go-service-ggx25, which Succeeded. CI published tag 60dc9a08b29b and tag-bump
commit faaf7e82288e2e7d157ed1fd63f6eb9c4a7c9bf2. Argo CD observed the exact commit,
the canary entered step 1 and completed step 2 with two ready replicas. The
registry digest is
`sha256:3e3eec9493018bc89c45f01d15093fd0e7d6ee02f37d2abfb2bbae23792ecacf`.
The final service scan found zero high or critical records. The zero-critical
NATS configuration reloader stayed at 0.25.0.

Commit 994227e then upgraded the read-only NATS metrics exporter to 0.20.3. All
three updated sidecars reached Ready. Queries of their actual `/metrics` endpoints
returned 131, 139 and 132 NATS sample lines respectively. No further service source
change was needed because the CI delivery path passed under the final NATS server
and reloader, and the exporter was validated independently. The final mapping's
Helm render and Kubeconform check passed (six valid, zero invalid or errors, three
missing-schema resources). The component contract asserts the EventBus version
matches the explicit controller image mapping and all three relevant image references
carry the digest pins. The corrected installation retains the same cluster setup,
Gateways, namespaces, secret management, RBAC and admission enforcement.

The final full acceptance suite after the exporter replacement passed 43 live
checks with the same five installation-only exclusions. The 77 offline tests,
Python 3.15.3 doctor, generated version and dependency lock checks had passed on
this configuration. Both plane roots were Synced at deployment commit
994227eac19eab126675cff4c5ea8ac3f7871ebf. The exact expected set of 30 Applications
was Synced and Healthy. All 35 Deployments, seven StatefulSets and three DaemonSets
were available, and each of the three JetStream pods had the exact pinned NATS,
reloader and exporter digests Ready. The final scope was 110 Established CRDs,
seven accepted and resolved HTTPRoutes, two Ready certificates, two Ready
ExternalSecrets, one Ready ClusterSecretStore and a Programmed Gateway. All three
Deny and four Audit policies were Ready. All four service CI workflows Succeeded.

Final resource snapshot after all corrections and probes:

| Metric | Original baseline | Final | Difference |
|---|---:|---:|---:|
| Docker CPU | 50.3% | 40.20% | -10.10 percentage points |
| Docker memory | 9.42 GiB | 10.42 GiB | +1.00 GiB |
| Docker images | 8.394 GB | 11.47 GB | +3.08 GB |
| Docker volumes | 18.75 GB | 18.74 GB | -0.01 GB |
| Docker build cache | 6.295 GB | 8.327 GB | +2.03 GB |
| Pods | 66 | 65 | -1 |
| Container restarts | 2 | 2 | 0 |
| Waiting containers, Pending or Failed pods | 0 | 0 | 0 |
| Observed OOMKilled | 0 | 0 | 0 |

The final memory sample is higher than the baseline and the two earlier upgraded
snapshots, after additional CI builds and rolling updates. The measured 10.42 GiB
remains within the 15.6 GiB VM. No persistent scheduling or critical workload
condition was present. The old startup duration was not retained and the new
startup and reconciliation timings are recorded above. The final deployment
configurations required no further provisioning changes or destructive operations.

The complete local source and documentation review covers 106 changed paths from
37f63ee, including both mirrored GitOps trees, the inventory and dependency locks,
reproducible Backstage build, toolchain and automation, upgraded test contracts,
phase specifications, the security evidence CSV and the project guides. The final
report commit includes the originally provided upgrade specification for traceability.
