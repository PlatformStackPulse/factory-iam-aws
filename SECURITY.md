# Security policy

## Report a vulnerability

Report suspected vulnerabilities privately to a repository maintainer. If GitHub offers **Security → Report a vulnerability** for this repository, use that form. Include the affected revision, workflow stage or input type, the access you expected, and the impact you observed. Use a sanitized example when illustrating the issue.

## Handle deployment evidence

The workflow writes binary plans and review text to the configured private S3 bucket. The GitHub summary contains receipt digests and object paths. Share the revision, affected stage and a redacted error when requesting help. Keep credentials, state, saved plans and private review text in access-controlled channels. [Plan handling](scripts/plan.sh) · [Deployment and approval settings](docs/deployment.md)
