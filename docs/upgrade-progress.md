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

## Phase 0: rebuild started

Confirmed context kind-local-idp, six CPUs and 15.6 GiB Docker VM memory.
The kind network contains only the three labelled local-idp nodes and kind-registry.
Each of the four data volumes has one consumer, its corresponding project container.
The old registry contains only Backstage, the preflight probe and hello-go images.
Both retained Gitea mirrors passed git fsck and match the current live refs.
Upgraded source is committed at 8dd4a20. Starting authorized clean destruction.

## Phase 0: passed

The destruction script removed the old nodes and registry. Kind removed the three
node volumes. The remaining verified registry volume was removed explicitly.
The creation script pulled registry:3.1.5 with the expected index digest
sha256:b16f50434f3fc0f545c4b340b166b0d80f229c027859729bff1407396d006586,
created three Kubernetes v1.36.4 nodes, wired containerd and the kind network,
and published the registry ConfigMap. All nodes are now Ready.

The initial Phase 0 gate passed four tests, including the bare cluster, version,
host push and node pull, and in-cluster registry access. The readiness assertion
ran before the workers had become Ready. Inspection confirmed all three nodes
Ready shortly afterward, with startup scheduling and probe events. Reran only
that assertion, which passed. All five Phase 0 checks are verified.

Next stage: Phase 1. Configure the existing Gitea source, bootstrap upgraded Argo CD,
build and publish Backstage 0.2.0 to the new registry, seed Gitea, then allow GitOps
reconciliation and run the Phase 1 gate. Keep golden-path policies in Audit.
The clean cluster is at the pre-bootstrap checkpoint. Phases 1 through 7 and final
acceptance remain pending.

## Phase 1: bootstrap in progress

Context verified. Gitea source was already configured. Argo CD chart 10.20.14
installed successfully. Published the retained, scanned arm64 Backstage 0.2.0
image to the fresh registry with the recorded digest. Next seed Gitea and wait
for the phase 1 traffic Applications before running the gate.

Gitea was installed and seeded successfully. The platform repository was pushed
and the foundation root applied. Next wait for Phase 1 traffic readiness.

All six traffic Applications became Synced and Healthy and the Gateway is
Programmed. The root remains OutOfSync during its subsequent foundation sync
waves, which also gate Phase 1. A bounded read-only convergence poll is running.
Next run `devbox run test-phase 1` after the foundation root is Synced. No later
phase gate has been run.

## Phase 1: passed

The foundation root converged after its automatic retries while ExternalSecret
initialization finished. All six phase 1 tests passed, including Argo CD readiness,
root sync, local CA issuance, Gateway NodePorts and HTTP redirect. Next Phase 2
secrets, Audit policies and policy reports gate.

## Phase 2: passed

All six tests passed. OpenBao and External Secrets are healthy, the demo secret
is materialized, four baseline ValidatingPolicies are ready in Audit, and the
invalid probe was admitted and reported. Next Phase 3 observability gate.

## Phase 3: passed

All five tests passed. Observability Applications are healthy, Prometheus scrapes
kube-state-metrics, Alloy has shipped Argo CD logs to Loki, an OTLP probe reached
Tempo, and Grafana has all three required datasources. Next Phase 4 delivery gate.

## Phase 4: passed

All five tests passed. Argo Workflows, Events, Rollouts and KEDA are healthy;
the CI hello workflow succeeded, CRDs are established, the automation token
was verified and the services organization has the expected webhook.
Next Phase 5 portal gate.

## Phase 5: passed

All six tests passed. Backstage and PostgreSQL are healthy, every platform route
is accepted and resolves references, the TLS UIs answer, the golden-path catalog
is readable, and the Argo CD integration authenticates with the portal account.
Next Phase 6: apply the self-service root, wait for webhook readiness, scaffold
hello-go through Backstage, then validate CI, canary and service observability.

## Phase 6: scaffold created

Applied the documented self-service root. All four self-service Applications
are Synced and Healthy. The pre-scaffold webhook readiness gate passed.
Backstage authenticated Scaffolder task ba117da1-41ea-494e-82ed-4370cf53bb13
completed successfully, creating hello-go and registering its catalog entry.
Next wait for the CI build, image tag commit, service Application and healthy
Rollout, then run the full Phase 6 gate (all ten tests required).

The Gitea push triggered CI workflow ci-go-service-nrkr5, which Succeeded.
Next wait for svc-hello-go reconciliation and the healthy rollout, then run
Phase 6 validation.

## Phase 6: passed

All ten checks passed across the pre-scaffold webhook gate and nine remaining
assertions. CI workflow ci-go-service-nrkr5 built the image tag 609af26ee7a9 and
committed it to service main at 502caa9a03a99eff5347f4249c51addc554203ae.
Argo CD picked up that commit after its poll interval. svc-hello-go is Synced
and Healthy, the rollout is healthy, TLS serves hello-go and Prometheus scrapes
its counter. The prior placeholder image experienced ImagePullBackOff until the
CI tag was reconciled. Next Phase 7: flip only golden-path policies to Deny,
commit and push, verify admission, trigger a new service deployment under Deny.

## Phase 7: enforcement published

Golden-path Deny commit 8289286 published through devbox run push. Foundation
baseline remains Audit. Next wait for live policies to be Ready with correct
actions and the golden-path-policies Application to become Synced and Healthy,
then run the denial demo and trigger an actual service deployment.

The live policy actions and readiness matched the committed state: three Deny
and four Audit. The denial demonstration rejected the invalid Pod in apps and
admitted the same Pod in default via dry run. The offline suite also passed
77 tests with 48 live-only skips after the policy change. Next commit a service
README verification update to hello-go main and monitor its CI and canary.

Service commit 02d2c687658718032bc811df6d96fe664f61cde5 pushed to Gitea main
under enforced policy. The matching new CI workflow ci-go-service-fsv5b started.
Next wait for it to Succeed and for the new image tag and Git revision to be
reconciled, then run the Phase 7 gate. The prior deployment remains Healthy.

The enforced CI workflow ci-go-service-fsv5b Succeeded and published image tag
02d2c6876587. Its tag-bump commit is 0439a1d36f51a33b53bb6ffbfaa1b0dfaf396dfa.
Argo CD observed that exact revision and the new rollout entered its timed
canary pause at step 1 with two ready replicas. Next wait for healthy completion
of this revision and run the Phase 7 gate.

## Phase 7: passed

The enforced revision 0439a1d36f51a33b53bb6ffbfaa1b0dfaf396dfa completed its
canary at step 2 with both replicas ready. The Application is Synced and Healthy
and the Rollout is Healthy on image 02d2c6876587. All five phase 7 tests passed,
including Deny on the three golden-path policies, Audit on all four baseline
policies, scoped admission denial and healthy service reconciliation.

All installation gates completed: Phase 0 (5), Phase 1 (6), Phase 2 (6), Phase 3
(5), Phase 4 (5), Phase 5 (6), Phase 6 (10), Phase 7 (5). No gate was bypassed.
The golden-path enforcement configuration is committed and published. The clean
cluster has reached the requested installation checkpoint. Stop here as requested.

Next execution: final platform-wide acceptance, documentation and dependency
report review, and final Git review under FULL-PLATFORM-UPGRADE.md. These are
pending and were intentionally deferred by the latest execution instructions.

## Final acceptance: live gate passed

Mandatory doctor and status passed. All 30 Applications Synced and Healthy.
Offline 77 passed, 48 live-only skipped. Final live suite 43 passed, 5 deselected.
The deselections were executed at their applicable installation stages. Snapshot
confirmed 66 pods (62 Running, four Succeeded), all controller workloads available,
no waiting containers, two restarts, all 110 CRDs Established, seven accepted
HTTPRoutes, two Ready certificates and two synchronized ExternalSecrets.
Resource and deployed image evidence captured. Additional Trivy scans are running.
Documentation updates under way. Next complete the security and resource comparison,
review all changes and publish the final documentation commits to local Gitea.

Final security scan completed for the selected platform/CI images plus variants.
A newer NATS config reloader 0.25.0 removes the three critical entries reported
in the chart-mapped 0.23.0. Registry verified both architectures and the digest;
its isolated CLI supports the exact current -pid and -config flags. Updated both
GitOps trees to explicitly map 2.14.4 to the verified sidecar. Helm rendered the
correct mapping and the static suite passed. Next commit/publish this correction,
verify the EventBus sidecars and revalidate its delivery path under enforcement.
The existing cluster remains available; the change is a controller image mapping,
with no provisioning script or bootstrap ordering changes.

All three JetStream replicas completed their rolling sidecar replacement to
0.25.0, and the Argo Events Application is Synced and Healthy. The webhook
readiness test passed. Tempo block-only retrieval of a previous probe also passed.
Next trigger a service Git commit under Deny to verify event delivery and CI after
the sidecar change, then rerun final live acceptance on the corrected configuration.

Final review also verified the supported Python 3.15.3 release and matching locked
PyYAML wheels and Actions Python manifest. Updated the project pin and hosted CI
pin; the consistency test checks their equality. Devbox doctor, lock check and
77 offline tests passed with the new interpreter. Retained Perl and host Go due
Devbox availability; Rancher Desktop's host-managed engine remains unchanged.
The staged source tree secret scan reported zero findings. All ten bundled Kind
image archives were scanned in addition to the application and CI images.

## Final acceptance: corrected deployment passed

The new reloader delivery probe triggered ci-go-service-pfj2h from service
commit a33271659485bd3c8a46e8a3975b56e2d5183e09. CI Succeeded and its tag-bump
commit 5d88abc98375ad74011fc6ea99b06a90875902f6 reconciled with both replicas ready
on image a33271659485. The new runtime image scan reported zero high/critical
findings. Final `doctor`, `status`, `test` and `test-live` passed with Python
3.15.3 (77 offline and 43 live). All five live exclusions passed during their
original installation gates. All 30 expected Applications were Synced and
Healthy, all workloads available and all CRD, route, certificate and secret
conditions ready. Final resource comparison and security findings are documented.
Kubeconform verified 362 of 511 rendered resources, with zero invalid or errors
and 149 missing-schema skips backed by live admission/conditions. Next stage:
commit final documentation, publish to Gitea, and verify the committed revision
has reconciled before reporting completion.

The final official upstream advisory review identified additional high-severity
NATS 2.14.4 advisories patched in 2.14.10. Verified current same-minor 2.14.11 release,
both architectures, digest and zero high/critical Trivy findings. Changed the explicit
controller mapping and EventBus pin in both trees; added a consistency assertion.
Offline 77 passed and chart render verified. Commit f0df928 published via GitOps.
Next wait for three updated NATS replicas; verify webhook and a fresh CI delivery
under Deny, then final live acceptance. This runtime configuration correction does
not alter provisioning or bootstrap ordering.

The foundation root observed f0df928 before the self-service root's next Git poll,
so the old EventBus version briefly reported Degraded against the new mapping.
The self-service root then observed 2.14.11 and its StatefulSet started rolling.
No manual patch or destructive operation was needed. Waiting for all replicas.

All three NATS replicas now run the pinned 2.14.11 image, Ready, and the webhook
readiness test passed. A fourth service verification commit
60dc9a08b29b85110a440f2f8d27a86ebfe39f53 triggered workflow ci-go-service-ggx25.
Next wait for successful CI and exact new canary, then run final status/live gate.

The final security-correction workflow ci-go-service-ggx25 Succeeded. Its registry
image 60dc9a08b29b has digest
sha256:3e3eec9493018bc89c45f01d15093fd0e7d6ee02f37d2abfb2bbae23792ecacf,
and its fresh Trivy scan has zero high/critical records. The GitOps tag bump is
faaf7e82288e2e7d157ed1fd63f6eb9c4a7c9bf2. Waiting for this exact service revision
and healthy canary before the final live suite.

The NATS-patched CI canary completed at step 2 with two ready replicas, tag
60dc9a08b29b and matching Git revision. The final mapped metrics exporter also
had a newer compatible patch (0.20.3, 22 high findings versus 53 in 0.20.1 and
no critical findings). Verified its registry digest, architectures and existing
CLI flag compatibility, rendered the chart, and passed 77 offline tests. Commit
994227e published the read-only exporter pin. Next wait for all three updated
exporters, verify their metrics endpoint and conduct the final live suite. CI
was already verified under the patched NATS server and reloader.

Final metrics exporter replacement completed, with three of three updated and
ready. Each actual endpoint exposed NATS metrics (131, 139, 132 sample lines).
All 30 Argo CD Applications reported Synced and Healthy, the service remained
healthy with two replicas, and KEDA was Ready. The final full live suite is now
running against the fully corrected configuration. Next gather final snapshot,
finish Git review, publish the final report commit and verify reconciliation.

## Final checkpoint: acceptance and Git review complete

The final live suite passed 43 tests, with five installation-only deselections.
All five were passed earlier in their proper phases. Both plane roots were Synced
at deployment revision 994227e, exact 30 expected Applications Healthy, 35
Deployments, seven StatefulSets and three DaemonSets available. All three pinned
JetStream images were Ready in each replica and all four service workflows Succeeded.
The final live snapshot had 65 pods, 61 Running and four Succeeded, two restarts,
no waiting containers or OOMKilled conditions. All required CRD, Gateway, route,
certificate, ExternalSecret, provider and policy conditions were verified.
The final security report records 63 selected image scans, 1,940 high and 36
critical package records (278 and 14 distinct IDs), assessed compatibility holds,
and actual fixes applied through Git. Final Docker resource comparison is recorded.
All required installation and acceptance gates passed. Documentation and Git
review are complete, subject only to publishing this documentation checkpoint to
local Gitea and verifying its revision. The final documentation commit does not
change the already verified deployment configuration. No external push is required.
