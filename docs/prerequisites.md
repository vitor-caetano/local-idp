# Prerequisites

## Docker VM

Rancher Desktop with the **dockerd (moby)** container engine. Kind needs the Docker API; the
containerd/nerdctl engine does not provide it.

Preferences, Virtual Machine: **16 GB memory, 6 CPUs**. `provision/create-cluster.sh` refuses to run
below 14 GiB or 6 CPUs, because the later phases do not fail cleanly on a small VM: pods sit Pending
or are OOMKilled while ArgoCD reports Progressing indefinitely.

The VM's default inotify limits are too low for this many controllers, and pods crash with "too
many open files". `create-cluster.sh` raises them. They reset whenever the VM restarts, so after a
laptop or Rancher Desktop restart run `devbox run resume`, which raises them again and
restarts the pods that crashed in the meantime.

## Tools

| Tool | Why |
|---|---|
| `kind` v0.33.0 | The cluster |
| `kubectl` | Everything |
| `helm` | The ArgoCD bootstrap |
| `git`, `curl`, `perl` | The provision scripts |
| `node` 24 and `yarn` | Building Backstage with Node 24.15 or later on the 24 line and bundled Corepack |
| `uv` | Running the test suite |
| `go` 1.27 (optional) | Lets the cluster-free suite run the golden-path service's own tests |

### Default environment

Install Devbox on the host and start Rancher Desktop. Keep the Docker CLI and VM on the
host. On macOS, install the Xcode Command Line Tools for native Node dependencies.
The first Devbox invocation may install Nix and request administrator access.

From the repository root run `devbox run doctor`. It checks the tools and VM capacity before
cluster creation and verifies the context when the dedicated kubeconfig exists. Use
`devbox shell` for interactive work. Use `devbox run <command>` from a normal terminal.

- `devbox.json` pins the CLI packages. Commit `devbox.lock` with package changes.
- The init hook installs Kind v0.33.0 from its release into `.devbox/bin` and checks the
  download against the SHA-256 in `scripts/install-kind.sh`. It enables Corepack shims there.
- Node 24 runs the Backstage build. Devbox resolved 24.22.3 and the image uses 24.24.0.
  Corepack selects the Yarn 4.13.0 release in the scaffold.
- uv selects Python 3.15.3 from `.python-version` and installs test dependencies from `uv.lock`.
  Use `devbox run uv run python` when you need the project interpreter.
- The project kubeconfig is `$HOME/.kube/local-idp`. Cluster commands require `kind-local-idp`.

| Command | Purpose |
|---|---|
| `devbox run doctor` | Check prerequisites, including Docker capacity |
| `devbox run check-context` | Verify the dedicated context |
| `devbox run status` | Show nodes, ArgoCD applications, Rollouts and KEDA targets |
| `devbox run test` | Run cluster-free checks even if the parent shell exports cluster test variables |
| `devbox run test-phase 3` | Run one phase gate, numbered 0 through 7 |
| `devbox run test-cluster tests/test_phase_7_governance.py` | Run a specific live test file |
| `devbox run test-live` | Validate a completed phase 7 cluster with hello-go |
| `devbox run resume` | Recover the existing cluster after restarting the VM |
| `devbox run push` | Push the committed branch to local Gitea |
| `devbox run build-backstage` | Build and push the image to the local registry |

### Homebrew alternative

For a host-only setup, install the same versions where available. Use Node 24's Corepack
shim for Yarn. Check the Kind version against `components.yaml`.

```bash
brew install kubectl helm node@24 uv go git curl perl
export PATH="$(brew --prefix node@24)/bin:$PWD/.devbox/bin:$PATH"
export KUBECONFIG="$HOME/.kube/local-idp"
./scripts/install-kind.sh
corepack enable --install-directory "$PWD/.devbox/bin" yarn
./scripts/dev.sh doctor
./scripts/dev.sh test
```

The test and status commands accept the same arguments through `./scripts/dev.sh`.
For recovery, Git pushes and image builds use the scripts listed in `provision/README.md`.

## Disk

Allow at least 45 GB free for images, registry data, local-path volumes and build cache.
The upgraded installation measured 11.45 GB in Docker images, 17.44 GB in volumes and
8.33 GB in build cache. Actual usage varies with cached images and service builds.

## Ports

Host ports 80, 443 and 5001 on 127.0.0.1 must be free.
