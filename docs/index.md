---
type: Component
title: external-secrets-blueprint
description: Krateo blueprint wrapping the upstream external-secrets Helm chart, pinned as an installer component and published on the operators channel.
resource: external-secrets
tags:
  - krateo
  - blueprint
  - secrets
  - operator
timestamp: 2026-11-17T00:00:00+00:00
---
# external-secrets-blueprint

Wraps the upstream [`external-secrets`](https://github.com/external-secrets/external-secrets) Helm chart as a Krateo blueprint.

| | |
|---|---|
| published | `oci://ghcr.io/krateo-blueprints/charts/external-secrets` |
| channel | operators |
| chart version | `2.14.0`, a literal mirroring upstream |
| generated kind | `ExternalSecrets`, served at `composition.krateo.io/v2-14-0` |

It exists to publish this component from a registry Krateo controls. The upstream chart already ships a root `values.schema.json`, so unlike the `kyverno` blueprint it fixes no defect and changes nothing about the chart.

## Where to go next

- [overview.md](overview.md) — how the wrapper, the subchart and crdgen fit together
- [usage.md](usage.md) — how it is installed and configured
- [configuration.md](configuration.md) — the value surface and why it is shaped this way
- [api.md](api.md) — the generated CRD contract
- [release.md](release.md) — the tag rule
- [log.md](log.md) — what changed and why
