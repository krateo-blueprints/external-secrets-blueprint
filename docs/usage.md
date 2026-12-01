---
type: Usage
title: Using the external-secrets blueprint
description: How this component is installed by the Krateo installer, what can be configured today, and what changing that would require.
resource: external-secrets
tags:
  - krateo
  - usage
  - installer
  - secrets
timestamp: 2026-11-17T00:00:00+00:00
---
# Usage

## It is not installed directly

This chart is pinned as a component of the Krateo installer and rendered as a composition by
core-provider. There is no standalone `helm install` path.

```yaml
# the installer's component pin
- name: external-secrets
  version: "2.14.0"
  repo: oci://ghcr.io/krateo-blueprints/charts
```

It is brought in by the feature that requires it; see the installer's component pins.

## What can be configured today

**Nothing.** `componentValues.external-secrets` is not declared in the installer's own
`values.schema.json`, and that object is `additionalProperties: false`, so no value can reach
this chart from an Installer CR. An undeclared key is pruned silently — the write succeeds and
the value vanishes — so this is a hard limit rather than a discouraged path.

## Making it configurable

Two changes, in this order:

1. **Declare `componentValues.external-secrets` in the installer**, and release that first. The CRD
   must offer the key before any CR can carry it.
2. Then set it. The wrapper passes it through to the upstream chart unchanged.

Doing them in the other order writes a value the CRD does not declare, which is pruned without
error.
