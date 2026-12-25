# Upgrade checkpoint, 2026-12-25

Started on clean main at 37f63eef678a651b38c4998d258620d7121f0fbd.
Existing phase 7 cluster remains in service. Local Gitea source.
Devbox doctor passed after granting cache access. Three Ready 1.36.4 nodes.
Offline 72 passed, 48 live-only skipped. Live 43 passed, 5 installation checks excluded.
Docker 6 CPUs, 15.6 GiB. Four containers used 9.42 GiB and 50.3% CPU.
Images 8.394 GB, volumes 18.75 GB, build cache 6.295 GB. 66 pods, two restarts.

Kind 0.33.0 publishes 1.37.0 as its newest node. No published 1.38 node in that release.
Next verify registry and Devbox candidates, reconcile domain research and render charts.
Pending source backup, ownership checks, clean provisioning and all phase gates.

## Selection and recovery

KEDA 2.21 tests through Kubernetes 1.36. Keep 1.36.4 and its verified Kind release digest.
Registry 3.1.5 and both test probes have amd64 and arm64 indexes.
Devbox 24.24.0 Node lookup failed, 24.22.3 installed. Updated tools pass doctor and uv lock check.
All 30 Applications were Synced and Healthy. Only three local-idp nodes and the
project registry use the kind network. Inspected each mount and registry catalog.
Verified Gitea mirrors with git fsck in ~/.kube/local-idp-backup.7K39OY.
Service main ee59cd9bff89182a34269b67ef0c062f6ae18e37. Platform main matches the baseline.
Kyverno 1.20 requires CEL migration. Next validate policy and portal builds before teardown.

## Preflight

Toolchain, telemetry and portal changes committed. Offline 77 passed, 48 live-only skipped.
All charts rendered. Kubeconform found Gitea targetPort null. Set HTTP_PORT explicitly.
Trivy found build-only kernel headers and npm tar in the portal image. Rebuilding with
separate runtime. Next check Kubeconform, rescan runtime, commit CEL and Audit state,
then guard the existing cluster before destroying it. No destruction yet.

## Resume checkpoint: preflight complete

Devbox doctor passed. The existing cluster still has three Ready v1.36.4 nodes,
30 Synced and Healthy Applications, and the healthy hello-go rollout with two replicas.
The retained runtime build and Trivy scan completed before the interruption.
Kubeconform found no invalid resources after the Gitea port fix (72 resources
skipped for unavailable schemas). The report records scan findings and upstream
GitOps and governance evidence. The golden-path working tree now ships Audit,
matching solution. No changes were published to the existing cluster.
Final offline suite: 77 passed, 48 live-only skipped. Shell syntax and Git diff
whitespace checks passed, and platform YAML has no unresolved placeholders.
The suite also verifies the generated version table and source tree consistency.

Next stage: verify context, Docker resource ownership and the retained repository
backups again, then use the project destruction and creation scripts to perform
phase 0 on a clean registry and Kind cluster. Run the phase 0 gate before Argo CD
bootstrap. Stop at that gate and record its result. The old cluster is still intact.
Phases 1 through 7, live acceptance, security follow-up and final reporting remain pending.
