Perform a full dependency upgrade and clean rebuild of this local-idp
project, using components.yaml as the source of truth.

Read AGENTS.md and follow all repository conventions, GitOps rules,
cluster safety requirements and Devbox workflows.

The objective is to upgrade every component to its latest stable,
mutually compatible version available on the execution date, while
preserving the existing architecture, functionality and security
controls.

The existing local development environment is disposable. You have
explicit authorization to destroy and recreate it for this execution.

A complete clean rebuild is mandatory.

Work autonomously from research through implementation, deployment,
troubleshooting and final validation.

Do not stop after completing individual phases or ask for confirmation
between steps.

## Step 1. Establish the baseline

Read the following files before implementation:

- AGENTS.md
- README.md
- STATUS.md
- components.yaml
- versions.lock.md
- devbox.json
- devbox.lock
- docs/prerequisites.md
- docs/architecture.md
- docs/decisions.md
- docs/what-is-not-included.md
- provision/README.md
- spec/BUILD-SPEC.md
- All phase specifications under spec/phases/

Run:

- devbox run doctor
- devbox run status
- devbox run test
- devbox run test-live

Inspect the current Git status, branch and commit history.

Record:

- Initial Git commit.
- Current dependency versions.
- Actual deployed versions.
- Kubernetes version and node health.
- Argo CD application status.
- Existing test results.
- Pre-existing failures and inconsistencies.
- Current Git source configuration.
- Available Docker VM resources.

Identify every location where dependency versions are pinned.

Preserve unrelated user changes throughout the execution.

If the existing cluster is unavailable, document its state and
continue with the remaining baseline checks and upgrade work.

## Step 2. Discover available tools and research upstream versions

Discover available MCP servers, tools and integrations at the
beginning of the execution.

Use the following sources where available:

- Context7 MCP for version-specific documentation, migration guides,
  configuration changes, deprecated APIs and implementation examples.
- GitHub MCP for official releases, changelogs, upgrade guides,
  upstream issues and security advisories.
- Official project documentation and compatibility matrices.
- Official Helm chart repositories and OCI registries.
- Official container registries.
- Web search for additional compatibility research.
- Helm CLI for chart discovery, metadata and rendering.
- Crane, Skopeo or equivalent tools for container image verification.

If a particular integration is unavailable, continue using equivalent
authoritative sources.

Do not treat Context7 availability as a prerequisite.

Research the latest stable versions available on the actual execution
date.

For every dependency:

- Identify the current pinned version.
- Identify the latest stable upstream version.
- Verify that the release exists and is downloadable.
- Verify Helm chart versions and application versions independently.
- Verify which application version each Helm chart actually deploys.
- Verify container image tags and immutable digests where applicable.
- Verify linux/arm64 and linux/amd64 support where relevant.
- Verify Apple Silicon compatibility for local development.
- Review breaking changes and migration requirements.
- Review deprecated APIs, removed features and configuration changes.
- Review known vulnerabilities and security advisories.
- Review Kubernetes compatibility and support matrices.
- Review upstream support status and end-of-life announcements.
- Identify dependencies that have been renamed, moved, archived
  or discontinued.

Exclude prereleases, release candidates, beta releases, alpha releases,
nightly builds and floating tags unless an existing component requires
one and no compatible stable alternative exists.

Never invent version numbers, image tags, digests, release dates
or compatibility claims.

Treat official upstream release metadata and registries as the
authoritative sources for available versions.

Record source URLs and the research date for future verification.

## Step 3. Evaluate the complete dependency inventory

Evaluate every entry in components.yaml, including Helm charts,
container images, CLIs and API versions.

Also inspect dependencies outside components.yaml.

### Cluster and infrastructure

- Kind CLI and Kind node images.
- Kubernetes versions and supported node image digests.
- Docker and Rancher Desktop compatibility.
- Local container registry.
- Containerd registry configuration.
- Kubernetes API removals and deprecations.
- Storage provisioners.
- Gateway API CRDs.
- Host networking and port mappings.
- CPU architecture compatibility.
- Resource requirements and Docker VM capacity.

### GitOps and networking

- Argo CD.
- Argo CD Helm chart.
- Argo CD RBAC and custom health assessments.
- ApplicationSets and App-of-Apps.
- Gitea.
- Gitea Helm chart.
- Gitea API and webhook compatibility.
- Cert-manager.
- Envoy Gateway.
- Gateway API.
- TLS termination and local CA configuration.

### Secrets and governance

- OpenBao.
- External Secrets Operator.
- Kyverno.
- SecretStore and ExternalSecret API versions.
- ClusterPolicy API versions.
- Admission controller behavior.
- Audit and Enforce policy semantics.
- CRD compatibility and migration requirements.

### Observability

- kube-prometheus-stack.
- Prometheus.
- Grafana.
- Alertmanager.
- Loki.
- Alloy.
- Tempo.
- OpenTelemetry Collector.
- ServiceMonitor and PodMonitor compatibility.
- OTLP protocols and endpoints.
- Grafana datasource provisioning.
- Metrics, logs and distributed tracing integrations.

### Delivery and automation

- Argo Workflows.
- Argo Events.
- Argo Rollouts.
- KEDA.
- WorkflowTemplate API compatibility.
- EventSource and Sensor compatibility.
- Rollout strategies.
- Prometheus-based autoscaling.
- BuildKit and rootless image builds.

### Developer portal and golden path

- Backstage.
- Backstage Helm chart.
- Backstage plugins and application dependencies.
- Node.js.
- Yarn and Corepack.
- PostgreSQL.
- Gitea integrations.
- Backstage scaffolder APIs and actions.
- Go toolchain.
- Go modules.
- Golden-path service templates.
- CI builder images.
- Runtime base images.

### Development, testing and automation

- Devbox packages and lockfile.
- Python and uv.
- Python dependencies and uv.lock.
- pytest and PyYAML.
- Go modules and toolchains.
- Node.js dependencies and package manager lockfiles.
- Helm.
- kubectl.
- Kind.
- GitHub Actions versions.
- Dockerfile base images.
- Provisioning script dependencies.
- Other dependencies discovered during repository inspection.

Distinguish independently versioned dependencies from dependencies
managed internally by upstream Helm charts.

Avoid independently overriding chart-managed dependencies unless
required and verified as compatible.

Do not treat API identifiers such as scaffolder.backstage.io/v1beta3
as ordinary semantic-versioned software releases.

Evaluate the entire dependency graph before selecting target versions.

Do not assume that independently selected latest versions are mutually
compatible.

Prefer the newest stable combination that supports the entire platform.

Major version upgrades are explicitly allowed.

If the latest Kubernetes version is incompatible with required
platform components or unavailable as a supported Kind node image,
select the newest compatible Kubernetes version and document why.

Preserve the intended platform architecture.

Do not introduce unrelated components, cloud dependencies, commercial
services or a different deployment architecture.

## Step 4. Use parallel research where beneficial

Use parallel subagents for independent dependency research,
compatibility analysis, documentation review and validation where
beneficial.

Divide research by platform domain:

- Cluster and development tooling.
- GitOps and networking.
- Secrets and governance.
- Observability.
- Delivery and automation.
- Backstage and golden path.

Respect the available concurrency limits and process groups in
batches where necessary.

Coordinate target version selection centrally to ensure compatibility
across all domains.

Avoid conflicting edits to shared files.

Serialize destructive operations, cluster provisioning and GitOps
deployment changes.

## Step 5. Produce an upgrade matrix

Create an upgrade report at:

docs/dependency-upgrade-report.md

For every component, include:

- Component name.
- Installation method.
- Current application version.
- Latest stable application version.
- Recommended target application version.
- Current Helm chart version.
- Latest stable Helm chart version.
- Recommended target Helm chart version.
- Current and target image tags or digests where applicable.
- Breaking changes.
- Required migrations.
- Kubernetes compatibility constraints.
- Dependencies on other components.
- Risk level.
- Official upstream source URLs.
- Reason for holding back any upgrade.
- Validation status.

Classify each dependency as one of:

- Already current.
- Patch upgrade.
- Minor upgrade.
- Major upgrade.
- Migration required.
- Held back for compatibility.
- Replacement required.
- No longer required.
- Unable to verify.

Present a concise research summary and continue directly into
implementation without waiting for approval.

Keep the report updated throughout the execution.

## Step 6. Implement the upgrades

Upgrade dependencies in logical groups using the existing platform
phases and dependency relationships.

- Update components.yaml.
- Update its resolution date and relevant metadata.
- Update application and Helm chart version pins.
- Update every corresponding deployment and provisioning pin.
- Update platform/ and solution/ consistently.
- Preserve intentional REPLACE_WITH_* placeholders in solution/.
- Ensure platform/ contains no unresolved placeholders after Git
  source configuration.
- Update Kind configuration and Kubernetes node image digests.
- Update provisioning and bootstrap scripts.
- Update container images and Dockerfiles.
- Update Helm repositories, chart names and OCI references where
  necessary.
- Update Helm values to match target chart schemas.
- Update CRDs and custom resource API versions.
- Update RBAC permissions where required.
- Update Argo CD custom resource health checks.
- Update Kyverno policies while preserving their intended scope.
- Update Backstage dependencies and plugins.
- Update Backstage build configuration.
- Update golden-path templates.
- Update CI workflows and builder images.
- Update Go modules and toolchains.
- Update Python dependencies.
- Update Devbox dependencies.
- Update GitHub Actions dependencies.
- Update tests, documentation and examples affected by changes.
- Regenerate applicable lockfiles using their native tools.
- Regenerate versions.lock.md using scripts/gen-versions-lock.py.

Do not manually edit generated dependency tables or lockfiles when
a supported generator exists.

Do not introduce floating dependency versions or unpinned container
images.

Ensure that application versions actually installed by Helm agree
with the intended versions in components.yaml.

Preserve existing functionality, security controls, secret management,
namespace conventions and GitOps behavior.

Commit changes in small, logical, reversible batches with descriptive
commit messages.

Do not commit secrets, temporary files or unrelated user modifications.

## Step 7. Improve dependency consistency checks

Inspect existing automated tests and dependency validation scripts.

Add or extend automated tests where necessary to detect:

- Drift between components.yaml and versions.lock.md.
- Drift between components.yaml and Argo CD Application chart
  targetRevision values.
- Drift between components.yaml and provisioning scripts.
- Drift between components.yaml and container image references.
- Drift between platform/ and solution/, accounting for intentional
  Git source substitutions.
- Missing or floating dependency versions.
- Invalid or duplicated image registry prefixes.
- Deprecated or removed Kubernetes APIs.
- Missing Argo CD custom resource health assessments.
- Unresolved placeholders.
- Inconsistent versions across golden-path templates and CI images.

Use existing test conventions wherever possible.

Do not weaken, delete or bypass existing tests to make an upgrade
appear successful.

When an existing test encodes behavior that has legitimately changed
upstream, update the assertion to verify the equivalent intended
behavior and document why it changed.

## Step 8. Perform cluster-free validation

Before destroying the existing cluster:

- Run devbox run doctor.
- Run devbox run test.
- Verify versions.lock.md using the generator's --check option.
- Verify dependency lockfile consistency.
- Validate Kubernetes YAML syntax.
- Validate Helm chart availability.
- Render Helm charts with the actual project values.
- Validate rendered manifests against target Kubernetes APIs.
- Validate CRDs and custom resource compatibility where possible.
- Validate shell scripts.
- Validate Backstage dependency installation and build configuration.
- Validate container image availability and architecture support.
- Validate golden-path template rendering.
- Check for unresolved placeholders.
- Check for hardcoded credentials and credential drift.
- Review the complete Git diff.

Fix all discovered regressions before proceeding.

Ensure all required upgraded source code and configuration changes
are safely committed.

Do not deploy intermediate upgrade batches to the existing cluster
unless necessary for a specific diagnostic investigation.

## Step 9. Destructive operations and explicit authorization

For this upgrade execution, I explicitly authorize you to perform
the following operations without requesting additional task-level
confirmation:

- Destroy and recreate the existing local-idp Kind cluster.
- Delete persistent volumes and persistent volume claims belonging
  to the local-idp cluster.
- Delete associated local cluster data.
- Delete and recreate the project's local container registry.
- Perform irreversible migrations.
- Perform major version upgrades.
- Reinstall and reconfigure all platform components.
- Rebuild and republish container images to the local registry.
- Recreate in-cluster Gitea repositories.
- Recreate in-cluster databases and their contents.
- Recreate secrets, certificates and local platform credentials.
- Reset the platform to a clean state.
- Repeat destruction and provisioning when necessary to diagnose
  and resolve installation problems.

Treat the local-idp development environment as disposable.

A complete clean rebuild is mandatory, even if an in-place upgrade
would succeed.

Before destructive operations:

- Verify that the target cluster is kind-local-idp.
- Use KUBECONFIG=$HOME/.kube/local-idp exclusively.
- Verify ownership of Docker containers, volumes, networks and
  registry resources before deleting them.
- Ensure all required project source code and configuration changes
  are safely committed.
- Identify source code that exists exclusively inside the disposable
  cluster and preserve it locally where necessary.
- Preserve unrelated user changes, files and credentials.
- Use the repository's existing destruction and provisioning scripts.

This authorization does not extend to:

- Other Kubernetes clusters.
- Other Docker projects.
- Unrelated Docker images, containers, networks or volumes.
- The default ~/.kube/config.
- Unrelated local files or repositories.
- External GitHub repositories.
- External databases or cloud resources.
- Host-wide Docker cleanup or factory resets.
- Unrelated host credentials or security settings.

Do not use broad cleanup commands such as docker system prune.

Continue autonomously within the permissions available to the
execution environment.

This authorization applies exclusively to this upgrade execution
and resources belonging to the local-idp project.

## Step 10. Prepare the GitOps installation sequence

The repository currently contains a completed phase 7 deployment.

Account for phase-specific tests that require a bare cluster,
Audit mode or another temporary installation condition.

Prepare a controlled GitOps installation sequence that restores
golden-path policies to Audit before seeding Gitea.

Keep foundation baseline policies in Audit throughout the entire
execution.

Ensure the initial GitOps configuration does not prematurely enforce
golden-path policies or invalidate earlier phase gates.

Use the existing Git source configuration, preferring local Gitea
for this disposable development environment.

Use provision/seed-gitea.sh for the initial GitOps bootstrap and
devbox run push for subsequent commits in Gitea mode.

Enable golden-path enforcement only after phase 6 passes.

Restore the final phase 7 configuration through a Git commit.

The individual phase stopping instructions in the repository's
build specifications are explicitly overridden for this full
upgrade execution.

Continue autonomously through phases 0 to 7 without stopping for
individual phase confirmations.

## Step 11. Rebuild the entire platform from scratch

Use the repository's documented Devbox workflows and provisioning
scripts.

Destroy the existing local-idp cluster and its associated project
registry.

Rebuild the platform from a clean state using the upgraded versions.

Follow the actual provisioning dependencies and execute each phase
gate at the correct point in the installation.

### Phase 0. Preflight and cluster

- Verify the upgraded development toolchain.
- Verify Docker VM resources.
- Create the local registry.
- Create the Kind cluster using the upgraded Kubernetes version.
- Verify all nodes are Ready.
- Verify registry connectivity and image pulls.
- Run devbox run test-phase 0 before bootstrapping Argo CD.

### Phase 1. GitOps and traffic

- Configure the Git source.
- Bootstrap Argo CD using the upgraded chart and values.
- Build and publish the upgraded Backstage image before its
  deployment is reconciled.
- Install and seed Gitea.
- Start GitOps reconciliation.
- Configure cert-manager and the local CA.
- Deploy Envoy Gateway and Gateway API resources.
- Validate TLS, routing and Git reconciliation.
- Run devbox run test-phase 1.

### Phase 2. Secrets and policy

- Deploy OpenBao.
- Deploy External Secrets Operator.
- Populate required local development secrets.
- Deploy Kyverno.
- Validate baseline policies in Audit mode.
- Run devbox run test-phase 2.

### Phase 3. Observability

- Deploy the upgraded observability stack.
- Validate Prometheus metrics.
- Validate Grafana datasources.
- Validate Loki log ingestion.
- Validate Tempo trace ingestion.
- Validate OpenTelemetry integration.
- Run devbox run test-phase 3.

### Phase 4. Delivery and automation

- Deploy Argo Workflows.
- Deploy Argo Events.
- Deploy Argo Rollouts.
- Deploy KEDA.
- Validate controller integrations and CRDs.
- Run devbox run test-phase 4.

### Phase 5. Developer portal

- Deploy PostgreSQL and Backstage.
- Verify the upgraded Backstage image is running.
- Validate authentication and integrations.
- Validate service catalog functionality.
- Validate all platform UI routes.
- Run devbox run test-phase 5.

### Phase 6. Golden path

- Deploy the upgraded golden-path service template.
- Deploy the CI pipeline.
- Deploy the ApplicationSet.
- Ensure golden-path policies initially run in Audit mode.
- Verify webhook readiness before scaffolding.
- Scaffold a Go service using the actual Backstage workflow.
- Verify Gitea repository creation.
- Verify webhook delivery.
- Verify Argo Events triggering.
- Verify CI workflow execution.
- Verify image build and registry push.
- Verify image tag commit and GitOps reconciliation.
- Verify successful canary deployment.
- Verify service accessibility.
- Verify observability integration.
- Run devbox run test-phase 6 after CI and rollout completion.

### Phase 7. Governance

- Flip golden-path policies to Enforce through Git.
- Keep foundation baseline policies in Audit mode.
- Commit and publish the enforcement configuration.
- Wait for Argo CD reconciliation.
- Run the scripted admission denial demonstration.
- Verify that invalid workloads are denied.
- Verify that valid workloads are admitted.
- Trigger another service deployment under enforcement.
- Verify the resulting rollout succeeds.
- Run devbox run test-phase 7.

## Step 12. GitOps and cluster safety requirements

Throughout the entire execution:

- Use Devbox for project tools.
- Use KUBECONFIG=$HOME/.kube/local-idp exclusively.
- Verify the Kubernetes context before cluster mutations.
- Never modify ~/.kube/config.
- Never touch unrelated Kubernetes clusters.
- Follow the existing GitOps deployment workflow.
- Commit deployment changes before publishing them to Gitea.
- Use devbox run push for subsequent GitOps reconciliation.
- Allow Argo CD to apply platform changes.
- Use direct cluster mutations only for documented bootstrap,
  recovery, destruction and testing exceptions.
- Preserve ServerSideApply requirements.
- Preserve existing namespace conventions.
- Preserve existing hostname conventions.
- Preserve the local registry networking model.
- Preserve secret management through OpenBao and External Secrets.
- Preserve existing security controls.
- Never commit real credentials.

Follow existing architectural decisions unless an upstream
compatibility change requires a documented migration.

## Step 13. Troubleshooting and autonomous recovery

If any upgrade, build, installation, deployment or test fails:

1. Investigate the underlying cause.
2. Inspect relevant logs, events, rendered manifests and controller
   conditions.
3. Consult Context7 MCP and official upstream documentation.
4. Identify whether the failure is caused by version compatibility,
   configuration changes, removed APIs or environmental constraints.
5. Implement the appropriate fix in the repository.
6. Commit the fix.
7. Reconcile through GitOps where applicable.
8. Repeat the affected validation.
9. Continue with the remaining work.

When a selected version proves incompatible:

- Investigate supported configuration or migration options first.
- Select the newest compatible stable version if necessary.
- Document the incompatibility and supporting evidence.
- Update the upgrade matrix.

Do not silently downgrade dependencies.

Do not work around failures by disabling security controls,
removing health checks, skipping required tests or introducing
permanent manual cluster patches.

If a clean rebuild fails, fix the underlying cause and repeat the
rebuild when necessary.

If fixes affect initial installation, bootstrap ordering or
provisioning behavior, repeat the clean rebuild to verify that
the final committed configuration is reproducible.

Do not stop after destroying the cluster.

Do not leave the platform partially installed when an authorized
recovery path is available.

If the upgraded platform cannot be recovered, attempt to restore
a working platform from the last known-good Git configuration
without discarding the upgrade work.

Distinguish configuration rollback from persistent data recovery.

Deleted ephemeral cluster data is not expected to be recoverable.

## Step 14. Final live validation

Run:

- devbox run doctor
- devbox run status
- devbox run test
- devbox run test-live

Also verify:

- All Kubernetes nodes are Ready.
- All expected Argo CD Applications exist.
- Every Argo CD Application is Synced and Healthy.
- All expected workloads are available.
- No unexpected CrashLoopBackOff conditions exist.
- No unexpected ImagePullBackOff conditions exist.
- No unexpected CreateContainerConfigError conditions exist.
- No persistent unexpected Pending pods exist.
- No unresolved critical Kubernetes events exist.
- All required CRDs are established.
- All HTTPRoutes are accepted and have valid parents.
- All required TLS certificates are valid.
- All required ExternalSecrets are synchronized.
- OpenBao is functioning.
- Kyverno policies have the intended enforcement modes.
- Prometheus is collecting metrics.
- Grafana datasources are functional.
- Loki is receiving logs.
- Tempo is receiving traces.
- Backstage is operational.
- Gitea is operational.
- The golden-path service is accessible.
- CI workflows complete successfully.
- Canary deployments complete successfully.
- KEDA is operational.
- The local registry is functional.
- Actual deployed versions agree with the intended dependency pins.

Explicitly check the seven manifest defect classes documented
in AGENTS.md.

Do not rely solely on Argo CD reporting Synced and Healthy.

Verify actual component functionality and integration behavior.

Explain every skipped, deselected or excluded test and confirm
that applicable tests have been executed at the appropriate
installation stage.

## Step 15. Update project documentation

Update all affected documentation, including:

- README.md.
- STATUS.md.
- AGENTS.md where platform facts have changed.
- components.yaml.
- versions.lock.md.
- docs/prerequisites.md.
- docs/architecture.md.
- docs/decisions.md.
- docs/dependency-upgrade-report.md.
- provision/README.md.
- Build specifications and phase documentation.
- Relevant troubleshooting and recovery instructions.

Document:

- Dependency resolution date.
- Final tested version matrix.
- Major version migrations.
- Breaking changes encountered.
- Compatibility decisions.
- Deprecated components and APIs.
- Remaining limitations.
- Updated installation instructions.
- Updated resource requirements.
- Recovery and rollback procedures.
- Clean rebuild results.

Follow the repository's writing standards.

Ensure the documented installation procedure accurately reproduces
the successfully validated platform.

Retain historical decisions and append dated updates where appropriate.

## Step 16. Final Git review

- Review all changes.
- Verify that generated files are synchronized.
- Verify that dependency lockfiles are consistent.
- Verify that no real credentials are committed.
- Verify that no temporary debugging changes remain.
- Verify that no unrelated user modifications are included.
- Verify that platform/ and solution/ are consistent.
- Verify that the final golden-path policies are in Enforce mode.
- Verify that foundation baseline policies remain in Audit mode.
- Commit remaining project changes in logical batches.
- Verify the final working tree state.
- Ensure the final committed deployment configuration is reconciled
  by the local Argo CD instance.

Do not push to external GitHub repositories or create external
pull requests unless separately authorized.

Do not introduce Renovate, Dependabot or additional dependency
automation infrastructure during this execution. Recurring
dependency automation will be handled as a separate task after
the upgraded baseline has been validated.

## Step 17. Deliver the final report

Provide a concise executive summary followed by:

1. Total number of components evaluated.
2. Number of components upgraded.
3. Number of components already current.
4. Number of components held back.
5. Complete before-and-after version matrix.
6. Latest available versions that were not adopted and why.
7. Major version upgrades completed.
8. Breaking changes encountered and resolved.
9. Security-related improvements.
10. Dependency consistency checks added.
11. Files modified.
12. Git commits created.
13. Clean rebuild results.
14. Phase-by-phase test results.
15. Final cluster health.
16. Argo CD application health summary.
17. Golden-path end-to-end validation results.
18. Remaining risks and known limitations.
19. Rollback and recovery instructions.
20. Links to updated documentation and the upgrade report.

Include evidence for important compatibility decisions.

## Final acceptance criteria

The task is complete only when:

- Every component in components.yaml has been individually evaluated.
- Every relevant additional project dependency has been evaluated.
- Every safe and compatible upgrade has been implemented.
- Every deferred upgrade has a documented reason.
- All dependency inventories and lockfiles are synchronized.
- The platform has been rebuilt from scratch.
- The final installation procedure is reproducible.
- The complete applicable phase 0 through 7 validation has passed.
- All applicable cluster-free tests pass.
- All applicable live tests pass.
- Every expected Argo CD Application is Synced and Healthy.
- A newly scaffolded Go service has successfully completed the
  entire golden-path workflow.
- A subsequent deployment has succeeded under policy enforcement.
- Documentation reflects the validated implementation.
- All project changes are committed.
- No unresolved upgrade regressions remain.

Work autonomously through all steps.

Do not stop after research, planning, dependency updates, cluster
destruction or an individual phase completion.

Do not ask for confirmation between steps or for destructive
operations explicitly authorized within this prompt.

Prioritize reproducibility, compatibility, security and a successful
clean installation over preserving existing local cluster state.

Provide periodic progress updates identifying completed stages,
important findings, compatibility decisions and current blockers.

If a concrete external blocker prevents completion, clearly explain
the blocker, attempted recovery steps, current platform state and
remaining work.

Never claim success without verification.

Only when every applicable acceptance criterion has been satisfied,
output the following completion promise:

<promise>FULL_PLATFORM_UPGRADE_COMPLETE</promise>

### Persistent execution tracking

This is particularly important for a task that may span multiple context windows.

## Execution tracking and context recovery

Create and maintain docs/upgrade-progress.md throughout execution.

Record:

- Initial Git commit.
- Upgrade target versions.
- Completed research.
- Completed implementation batches.
- Pending tasks.
- Current installation phase.
- Test results.
- Failed attempts and their causes.
- Decisions and compatibility exceptions.
- Last successful checkpoint.
- Exact next action.

Update this file after each significant milestone.

If context compaction occurs or execution is interrupted, read
this file, inspect Git history and verify the actual cluster state
before continuing.

Resume from the last verified checkpoint.

Do not repeat destructive operations unnecessarily.

Do not rely exclusively on conversation history to track progress.

Remove temporary tracking information or consolidate it into the
final upgrade report when the task is complete.

### Security validation

## Security validation

Review security advisories for all upgraded components.

Where available, use vulnerability scanning tools to inspect
container images and application dependencies.

Prioritize exploitable critical and high-severity vulnerabilities
that affect the deployed configuration.

Verify:

- Container image provenance.
- Image architecture and digest integrity.
- Non-root execution compatibility.
- Kubernetes security contexts.
- RBAC permissions.
- Secret handling.
- TLS configuration.
- Admission policies.
- Deprecated and unsupported dependencies.

Document unresolved vulnerabilities, affected versions,
available fixes and mitigation options.

Do not disable security controls to make upgrades succeed.

### Resource consumption comparison

## Resource consumption validation

Capture baseline resource consumption before destroying the
existing cluster.

Compare the previous and upgraded platform using available
Docker, Kubernetes and Prometheus metrics.

Evaluate:

- CPU consumption.
- Memory consumption.
- Disk consumption.
- Container image storage.
- Pod counts.
- Container restart counts.
- Scheduling failures.
- OOMKilled events.
- Platform startup and reconciliation time.

Identify significant resource regressions.

Preserve the project's ability to run on a reasonably sized
local development machine.

Do not introduce metrics-server solely for this comparison.

Include the resource comparison in the final upgrade report.