#!/usr/bin/env bash
# ABOUTME: Scaffolds the Backstage app, overlays this platform's config and plugins, builds the
# ABOUTME: backend bundle, and pushes the image to the local registry at localhost:5001.
set -euo pipefail

# The scaffold pins yarn 4 via Corepack; let it download non-interactively.
export COREPACK_ENABLE_DOWNLOAD_PROMPT=0

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
readonly SCRIPT_DIR
readonly REGISTRY="localhost:5001"
readonly IMAGE_REPO="local-idp/backstage"

# Must match backstage.image.tag in solution/platform/1-foundation/backstage/application.yaml.
TAG="${TAG:-0.2.0}"
# The pinned Backstage release (components.yaml: backstage app_version), the create-app version that
# ships it, and the plugin versions from the same release manifest.
readonly BACKSTAGE_RELEASE="1.58.0"
readonly APP_DIR="${SCRIPT_DIR}/.build/${BACKSTAGE_RELEASE}/backstage-app"
readonly BACKSTAGE_MANIFEST_URL="https://versions.backstage.io/v1/releases/${BACKSTAGE_RELEASE}/manifest.json"
CREATE_APP_VERSION="${CREATE_APP_VERSION:-0.9.5}"
readonly SCAFFOLDER_GITEA_VERSION="0.2.28"
readonly KUBERNETES_BACKEND_VERSION="0.22.0"
readonly KUBERNETES_VERSION="0.12.26"
# Outside the Backstage release manifest. The scaffold's npmMinimalAgeGate (3d) refuses anything
# fresher, so pin a release that has aged past it.
readonly ROADIE_ARGO_CD_VERSION="2.14.0"
readonly PG_VERSION="8.23.1"
# Transitive, avoid 4.9.2. See pin_release().
readonly YARNPKG_CORE_VERSION="4.9.3"

log() { printf '%s\n' "$*" >&2; }

# Corepack picks the yarn version from the directory yarn starts in, not from --cwd. Started from the
# repo root it runs yarn 1, which rewrites the scaffold's yarn 4 lockfile in the v1 format. Start it
# inside the app so the scaffold's packageManager pin applies.
app_yarn() { (cd "${APP_DIR}" && yarn "$@"); }

require_tools() {
    local t missing=0
    for t in node yarn npx docker curl; do
        command -v "${t}" >/dev/null 2>&1 || { log "missing tool: ${t}"; missing=1; }
    done
    [[ "${missing}" -eq 0 ]] || exit 1

    # Match the Node ABI in the production image and the create-app engine range.
    if ! node -e 'const [major, minor] = process.versions.node.split(".").map(Number);
        process.exit(major === 24 && minor >= 15 ? 0 : 1)'; then
        log "use Node 24.15 or a later Node 24 patch via Devbox"
        exit 1
    fi

    [[ "${1:-}" == --bundle-only ]] && return 0
    curl -fsS "http://${REGISTRY}/v2/" >/dev/null \
        || { log "the registry at ${REGISTRY} is not answering. Run ./provision/create-cluster.sh first."; exit 1; }
}

scaffold() {
    if [[ -d "${APP_DIR}" ]]; then
        log "reusing existing scaffold at ${APP_DIR}"
        return
    fi
    mkdir -p "$(dirname "${APP_DIR}")"
    log "scaffolding Backstage app (create-app ${CREATE_APP_VERSION})"
    # create-app takes the app name only from a prompt, so feed it on stdin.
    printf 'backstage\n' | npx --yes "@backstage/create-app@${CREATE_APP_VERSION}" \
        --path "${APP_DIR}" --skip-install
}

# The scaffold's package.json uses caret ranges, and its lockfile does not cover them, so yarn
# resolves every ^1.x @backstage package to the newest 1.x. That mixes releases: one tsc run found
# frontend-plugin-api 0.13, 0.17 and 0.18 in the same tree (TS2742). Pinning every @backstage
# package to the release manifest through resolutions is what makes the build that release.
#
# @yarnpkg/core rides along: 4.9.2 (2026-09-24) was published with a dependency on
# patch:got@...#~/.yarn/patches/got-npm-11.8.2-*.patch, a file that exists only in Yarn's own repo,
# so every install that resolves it fails with ENOENT. 4.9.3 depends on plain got.
pin_release() {
    log "pinning @backstage packages to release ${BACKSTAGE_RELEASE}"
    node -e '
        const fs = require("fs");
        const [appDir, manifestUrl, yarnpkgCore] = process.argv.slice(1);
        fetch(manifestUrl)
            .then((r) => { if (!r.ok) throw new Error(manifestUrl + ": " + r.status); return r.json(); })
            .then((manifest) => {
                const path = appDir + "/package.json";
                const pkg = JSON.parse(fs.readFileSync(path, "utf8"));
                // Avoid node-gyp 10 pulling tar 6 and sockjs pulling websocket-driver 0.7.
                const resolutions = {
                    ...pkg.resolutions,
                    "@yarnpkg/core": yarnpkgCore,
                    "node-gyp": "13.2.0",
                    "websocket-driver": "0.8.3",
                    "@yarnpkg/core/tar": "8.1.12",
                };
                for (const { name, version } of manifest.packages) resolutions[name] = version;
                pkg.resolutions = resolutions;
                fs.writeFileSync(path, JSON.stringify(pkg, null, 2) + "\n");
            })
            .catch((e) => { console.error(e.message); process.exit(1); });
    ' "${APP_DIR}" "${BACKSTAGE_MANIFEST_URL}" "${YARNPKG_CORE_VERSION}"
}

add_plugins() {
    log "adding plugins"
    node -e '
        const fs = require("fs");
        const [appDir, gitea, kubeBackend, pg, roadie, kube] = process.argv.slice(1);
        function add(workspace, deps) {
            const path = appDir + "/packages/" + workspace + "/package.json";
            const pkg = JSON.parse(fs.readFileSync(path, "utf8"));
            Object.assign(pkg.dependencies, deps);
            fs.writeFileSync(path, JSON.stringify(pkg, null, 2) + "\n");
        }
        add("backend", {
            "@backstage/plugin-scaffolder-backend-module-gitea": gitea,
            "@backstage/plugin-kubernetes-backend": kubeBackend,
            pg,
        });
        add("app", {
            "@roadiehq/backstage-plugin-argo-cd": roadie,
            "@backstage/plugin-kubernetes": kube,
        });
    ' "${APP_DIR}" "${SCAFFOLDER_GITEA_VERSION}" "${KUBERNETES_BACKEND_VERSION}" \
      "${PG_VERSION}" "${ROADIE_ARGO_CD_VERSION}" "${KUBERNETES_VERSION}"
}

overlay() {
    log "applying overlay (backend index + config)"
    cp -f "${SCRIPT_DIR}/overlay/packages/backend/src/index.ts" \
          "${APP_DIR}/packages/backend/src/index.ts"
    cp -f "${SCRIPT_DIR}/app-config.production.yaml" "${APP_DIR}/app-config.production.yaml"
}

build_bundle() {
    log "installing and building the backend bundle"
    if [[ "${REFRESH_BACKSTAGE_LOCK:-0}" == 1 ]]; then
        app_yarn install
        cp "${APP_DIR}/yarn.lock" "${SCRIPT_DIR}/yarn.lock"
    else
        cp "${SCRIPT_DIR}/yarn.lock" "${APP_DIR}/yarn.lock"
        app_yarn install --immutable
    fi
    app_yarn tsc
    app_yarn build:backend
}

build_image() {
    local image="${REGISTRY}/${IMAGE_REPO}:${TAG}"
    log "building ${image}"
    # Kind nodes run the host architecture (arm64 on Apple silicon), so a native build is right.
    docker build -t "${image}" -f "${SCRIPT_DIR}/Dockerfile" "${APP_DIR}"
    log "pushing ${image}"
    docker push "${image}"
    log "done: ${image}"
}

main() {
    require_tools "$@"
    scaffold
    pin_release
    add_plugins
    overlay
    build_bundle
    [[ "${1:-}" == --bundle-only ]] && return 0
    build_image
}

main "$@"
