---
type: Architecture
title: external-secrets-blueprint architecture
description: How the wrapper chart, its single upstream dependency and core-provider's crdgen combine into one installer component, and the two constraints that shaped it.
resource: external-secrets
tags:
  - krateo
  - architecture
  - secrets
  - operator
timestamp: 2026-11-17T00:00:00+00:00
---
# Architecture

## Three layers

```
Installer CR  spec.features / spec.components
    |
    v
CompositionDefinition external-secrets        <- core-provider generates a CRD from values.schema.json
    |
    v
composition instance (ExternalSecrets)
    |
    v
helm release external-secrets        <- this wrapper chart
    |
    v
upstream external-secrets 3.0.0          <- the single dependency, unmodified
```

## The two constraints that shaped this chart

**The schema serves two readers with different inputs.** helm validates `values.schema.json`
against *coalesced* values, which always include the upstream subchart's full defaults.
core-provider's crdgen turns the same file into the CRD that validates what a user sets in a
composition spec. One file, two audiences — which is why the root is closed while the subchart
key must be open. See [configuration.md](configuration.md).

**The served apiVersion derives from the chart version.** `composition.krateo.io/v3-0-1` comes from `3.0.1`.
So the chart follows upstream's version rather than carrying a Krateo line, and only a repair of our own raises the patch
version: any other number would move the served apiVersion and turn an installer pin change into a GVK migration of live
composition instances. See [api.md](api.md).

## What this chart does not do

It has no `templates/` directory. It adds no object of its own and renames nothing. It sets no values at all.
