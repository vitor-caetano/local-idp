# Provision

Scripts that create, bootstrap and destroy the local cluster. Every script sources `lib.sh`, uses
`~/.kube/local-idp` as its kubeconfig, and refuses to act unless the context is `kind-local-idp`.

| Script | What it does |
|---|---|
| `create-cluster.sh` | Checks the Docker VM size, starts `kind-registry`, creates the Kind cluster from `kind-config.yaml`, maps `localhost:5001` on every node, publishes the registry ConfigMap, and raises the VM inotify limits |
| `resume-cluster.sh` | Run after a laptop or VM restart. Raises the inotify limits again, restarts kube-proxy and every pod stuck in CrashLoopBackOff, and refills OpenBao, restoring the Backstage Postgres password from its surviving Secret |
| `set-git-source.sh gitea` | Fills `REPLACE_WITH_*` in `platform/` with the in-cluster Gitea URLs and commits |
| `set-git-source.sh github <url>` | Points `platform/` at a GitHub repo instead, and commits |
| `bootstrap-argocd.sh` | Helm-installs ArgoCD at the pinned version with `platform/0-bootstrap/argocd-values.yaml` |
| `seed-gitea.sh` | Installs Gitea, derives its seed credentials, pushes your tree (Gitea mode), applies the foundation root |
| `push-to-cluster.sh` | Pushes your latest commit to the in-cluster Gitea through a port-forward |
| `trust-ca.sh` | Exports the local root CA. `--install` trusts it in your login keychain (no sudo), `--remove` takes it out. `destroy.sh` removes it too |
| `destroy.sh [--keep-registry]` | Deletes the cluster and the registry. `--keep-registry` keeps built images for the next run |

## Order

Start Rancher Desktop on the host. Run the following from the repository root.
`devbox run push` calls `./provision/push-to-cluster.sh` for subsequent commits.
`devbox run build-backstage` calls `./images/backstage/build-and-push.sh`.
Use `devbox run status` to inspect the platform and `devbox run test-live` after phase 7.

```bash
devbox run doctor
devbox run ./provision/create-cluster.sh
devbox run kubectl wait --for=condition=Ready nodes --all --timeout=120s
devbox run test-phase 0
cp -a solution/platform/. platform/          # or let the agent build it
devbox run ./provision/set-git-source.sh gitea
devbox run ./provision/bootstrap-argocd.sh
devbox run build-backstage         # before seeding: Backstage is wave 5
devbox run ./provision/seed-gitea.sh
```

The reference tree ships all policies in Audit. Seed Gitea only after the upgraded tree
and immutable Backstage build are ready. The foundation root may retry while ExternalSecrets
initialize. Wait for all foundation Applications to converge, then run phase gates 1 through 5.
Apply the self-service root, run the webhook readiness check, scaffold a fresh service and
run phase 6. Commit the golden-path Deny action change, publish it with `devbox run push`,
wait for reconciliation, run `scripts/denial-demo.sh` through Devbox and deploy another service
revision before running phase 7. See [the phase specifications](../spec/BUILD-SPEC.md).

## Recovery and rollback

For a manifest regression, revert the relevant commit and use `devbox run push` in Gitea mode.
A version rollback involving PostgreSQL 19, Gitea 28 or other persisted data requires its own
compatible data migration or a clean installation. Before destroying the disposable cluster,
verify the dedicated context, inspect ownership of its Docker resources, and mirror any service
repositories that exist only inside Gitea. Keep copies outside the cluster. Rebuild using the
reference Audit configuration and phase gates. The old ephemeral data is deleted by destruction.

## After a restart

The Kind nodes come back on their own when the VM starts, but the VM inotify limits reset to 128.
kube-proxy on at least one node then crashes with "too many open files", and every pod on that node
loses its Services: Backstage sits at 0/1 waiting for Postgres, and controllers crash-loop on an API
server timeout. OpenBao also comes back empty, because dev mode keeps it in memory, so every
ExternalSecret fails and `openbao-config` reads Degraded. Run:

```bash
devbox run resume
```

## Cost

None. Everything runs in the Rancher Desktop VM. Stop the VM, or run `destroy.sh`, to get the memory
back.
