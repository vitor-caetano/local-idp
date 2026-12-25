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

This is the first build. If `platform/` is already committed, use
[Rebuild from your saved platform](#rebuild-from-your-saved-platform): the `cp` below overwrites it.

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

## Rebuild from your saved platform

Once `platform/` is built and committed, a new cluster needs neither the spec nor `solution/`.
Do not run `cp -a solution/platform/. platform/`, which overwrites your version. The Git source is
already set, so `set-git-source.sh` is not needed either.

| Survives `destroy.sh` | Lost |
|---|---|
| Everything committed in your local clone, `platform/` included | Service repos in Gitea, such as `hello-go` |
| Registry images, with `--keep-registry` only | Metrics, logs, traces and workflow history |
| | The ArgoCD password and the root CA. The next cluster generates new ones |

**1. Back up, then destroy.** Mirror each service repo you want to keep to a directory outside this
one, and push your platform commits to a remote outside the cluster.

```bash
devbox run ./provision/trust-ca.sh           # exports the CA that git needs below
git -c http.sslCAInfo="$PWD/provision/local-idp-ca.crt" clone --mirror \
  https://gitea.localtest.me/services/hello-go.git ../hello-go.git
git push origin main
devbox run ./provision/destroy.sh --keep-registry
```

**2. Put the golden-path policies back in Audit.** After phase 7 the saved tree has them in Deny.
Enforcement comes last, after a service has built and deployed.

```bash
policies=platform/2-self-service/golden-path-policies/manifests/golden-path-policies.yaml
perl -pi -e 's/validationActions: \[Deny\]/validationActions: [Audit]/' "$policies"
git commit -m "Return golden-path policies to Audit for rebuild" -- "$policies"
```

**3. Create the cluster and the foundation.** Skip `build-backstage` if you kept the registry and
the image has not changed.

```bash
devbox run ./provision/create-cluster.sh
devbox run kubectl wait --for=condition=Ready nodes --all --timeout=120s
devbox run ./provision/bootstrap-argocd.sh
devbox run build-backstage
devbox run ./provision/seed-gitea.sh
devbox run ./provision/trust-ca.sh --install   # new cluster, new CA. Restart the browser after
```

**4. Apply the self-service root** when every foundation Application is Synced and Healthy.

```bash
devbox run kubectl get applications -n argocd
devbox run kubectl apply -n argocd -f platform/0-bootstrap/self-service-app.yaml
devbox run test-phase 6 -k webhook_ready       # once the self-service Applications are Healthy
```

**5. Create a service** from the Backstage template and wait for `svc-<name>` to be Healthy. The
phase 6 and 7 tests expect one named `hello-go`.

**6. Enforce the policies again.**

```bash
policies=platform/2-self-service/golden-path-policies/manifests/golden-path-policies.yaml
perl -pi -e 's/validationActions: \[Audit\]/validationActions: [Deny]/' "$policies"
git commit -m "Enforce golden-path policies after rebuild" -- "$policies"
devbox run push
```

Then run `scripts/denial-demo.sh` through Devbox, deploy another service revision, and finish with
`devbox run test-live`.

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
