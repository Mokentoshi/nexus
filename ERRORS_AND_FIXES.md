# Issues and resolutions

| Symptom | Resolution and evidence |
|---|---|
| npm absent from PATH | Verified registry tarball and ran npm-cli.js in .tools. Repeated npm ci and production build. |
| WSL unavailable | Installed WSL without a distribution after approval. Virtualization remained unavailable. Verified native Windows and standalone Compose config instead. |
| React Flow rejected colorMode | Removed the unsupported prop. Added TS declarations for CSS modules. Production export passed. |
| TypeScript 7 exceeded typescript-eslint peer range | Pinned 6.0.3, reinstalled and rebuilt with strict checking. |
| Benchmark POST to trailing slash reached the static mount | Changed harness to canonical /api/runs. The documented URL has no trailing slash. |
| Workflow locator included icon text | Located the actual accessible label and asserted the URL and title verification result. |
| pg_ctl inherited redirected PowerShell handles | Spawned pg_ctl with separate handles and waited for the launcher. Repeated the full PostgreSQL script successfully. |
| Browser Use rejected redundant local/cloud arguments | Selected chromium once and removed cloud-only flags. Verified the local lifecycle. |
