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
