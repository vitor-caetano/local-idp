# Dependency upgrade report

Research date 2026-12-25. Baseline 37f63ee on main. Local Gitea.
Targets below are candidates pending clean installation. Chart versions are independent
of the container versions. Each pair reads application / chart. A dot means no chart.
The target is the selected upstream candidate unless a hold is specified. The domain
notes distinguish chart defaults from overrides. Baseline chart revisions matched Argo CD.
The baseline portal image was 0.1.2. CI images are build inputs, not permanent pods.

| Upstream | Method | Before | Target | Classification | Risk | Migration and validation |
|---|---|---|---|---|---|---|
| [Kind](https://kind.sigs.k8s.io) | cli | v0.33.0 / . | v0.33.0 / . | Already current | Low | Keep signed release checksums and matching node list |
| [Kind node image](https://hub.docker.com/r/kindest/node) | image | v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed / . | v1.36.4@sha256:099e049362a1526b2db71494e1947aae99bd16290d7c895f2b7ea312e3cbfaed / . | Held back for compatibility | Medium | Kubernetes 1.38.0 lacks a Kind release image. 1.37.0 exceeds KEDA coverage |
| [Local image registry](https://distribution.github.io/distribution/) | image | registry:3.1.2 / . | registry:3.1.5 / . | Patch upgrade | Medium | Keep port 5001 and the containerd mirror |
| [Argo CD](https://argo-cd.readthedocs.io) | helm | v3.4.4 / 9.5.22 | v3.6.7 / 10.20.14 | Minor upgrade | Medium | Bootstrap first, verify resource health and read-only portal access |
| [Gitea](https://gitea.com) | helm | 1.26.1 / 12.6.0 | 28.5.0 / 12.7.0 | Migration required | High | Override chart default 1.27.0 for the LFS fix. Verify SQLite, webhook and SCM API |
| [Job tools image (kubectl, curl, jq)](https://github.com/alpine-docker/k8s) | image | alpine/k8s:1.36.4 / . | alpine/k8s:1.36.8 / . | Held back for compatibility | Medium | Match server minor for seed and token Jobs. 1.37.4 is newer |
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
| [Argo Events](https://argoproj.github.io/events/) | helm | v1.9.10 / 2.4.22 | v1.9.14 / 2.5.1 | Patch upgrade | Medium | Use mapped JetStream 2.14.4 |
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
Keep kubectl 1.36.3 on server minor, Perl 5.42.3 and Python 3.12.16.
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

GitHub repository advisories reviewed include [Workflows event broadcaster exhaustion](https://github.com/argoproj/argo-workflows/security/advisories/GHSA-4xv9-fx75-9f9h) fixed in 4.1.8, [KEDA privilege escalation](https://github.com/kedacore/keda/security/advisories/GHSA-637c-6jxx-4rwm) fixed in 2.21.0, [collector Jaeger UDP crash](https://github.com/open-telemetry/opentelemetry-collector-contrib/security/advisories/GHSA-jvhw-69x8-wj4r) fixed in 0.167.0 and [BuildKit path escape](https://github.com/moby/buildkit/security/advisories/GHSA-vwjg-v86h-w7hx) fixed in 0.35.2. The [2023 Grafana GeoMap advisory](https://github.com/grafana/grafana/security/advisories/GHSA-8xmm-x63g-f6xv) lists no patched version. Applicability to 13.4.1 remains unconfirmed. Keep editor rights restricted to trusted users. Advisory review does not replace a full image scan.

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
css-select 4.3.0. The first published unaffected 4.x release is 4.1.0. React Router 6.30.6 has a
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
