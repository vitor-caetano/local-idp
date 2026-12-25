# Backstage image

The Backstage chart's default image is a demo with no plugins. The platform runs its own, built here
and pushed to the local registry.

```bash
devbox run build-backstage
```

It scaffolds a Backstage app with `@backstage/create-app` into a release-specific directory under
`.build/` (gitignored), adds
the plugins below, copies in `overlay/` and `app-config.production.yaml`, builds the backend bundle
on your machine, and builds and pushes `localhost:5001/local-idp/backstage:0.2.0`. The old
`backstage-app/` directory is ignored. Each release gets a fresh scaffold.

The scaffold pins Yarn 4.13.0. The build installs the checked-in `yarn.lock` with
`--immutable`. Use the first command below to check the bundle before creating a registry.
Use the second only after changing dependencies. Review the generated lock before committing it.

```bash
devbox run ./images/backstage/build-and-push.sh --bundle-only
REFRESH_BACKSTAGE_LOCK=1 devbox run ./images/backstage/build-and-push.sh --bundle-only
```

The build pins node-gyp 13.2.0, websocket-driver 0.8.3 and tar 8.1.12 for Yarn core
to address production dependency audit findings. Use Node 24.15 or later on the 24.x line
to match the runtime ABI.

| Plugin | Side | Why |
|---|---|---|
| `@backstage/plugin-scaffolder-backend-module-gitea` | backend | `publish:gitea`, used by the golden path |
| `@backstage/plugin-kubernetes-backend` | backend | Live pods and Rollouts on a service page |
| `@backstage/plugin-kubernetes` | frontend | The Kubernetes tab |
| `@roadiehq/backstage-plugin-argo-cd` | frontend | The ArgoCD tab, over the `/argocd/api` proxy |

The app uses the new frontend system with `app.packages: all`, so both frontend plugins are
discovered and wired with no code: each ships a `./alpha` plugin that adds its own entity tab. Two
things make the tabs show data, and neither needs a rebuild:

- The Kubernetes plugin finds resources by label. The golden-path skeleton's `catalog-info.yaml` sets
  `backstage.io/kubernetes-label-selector: app=<name>`, the label its manifests carry.
- The Roadie ArgoCD tab has no filter, and its cards match every Component. The Backstage
  Application's `appConfig` (in `1-foundation/backstage/application.yaml`) limits all three to
  entities annotated `argocd/app-name`. The chart mounts it as a second `--config`, and the backend
  passes `app.extensions` to the browser at runtime.

The ArgoCD tab reads through the `/argocd/api` proxy with the read-only token the `argocd-token` Job
in `backstage-config` mints.

Bump the tag in both this script (`TAG`) and `1-foundation/backstage/application.yaml` when you
change the image, or ArgoCD keeps running the old one.
