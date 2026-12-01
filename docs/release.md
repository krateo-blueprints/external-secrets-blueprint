---
type: Runbook
title: Releasing the external-secrets blueprint
description: The tag rule (the tag is the published chart version and must equal the wrapped upstream version) and what release-oci.yaml does and refuses.
resource: external-secrets
tags:
  - krateo
  - release
  - runbook
  - oci
  - secrets
timestamp: 2026-11-17T00:00:00+00:00
---
# Release

## The tag rule

**Tag exactly `2.14.0`: a release tag must equal the wrapped upstream dependency version.**

The tag is the published chart version. `helm/external-secrets/Chart.yaml` carries the `CHART_VERSION`
placeholder, which `release-oci.yaml` stamps from the tag; nothing is rewritten and nothing is
suffixed. This chart mirrors the upstream `external-secrets` chart (the pinned dependency in `Chart.yaml`),
so the tag has to equal that dependency's version. A composition's served apiVersion is derived from
the chart version, so mirroring upstream keeps an installer pin change from moving it. The `preflight`
job in `release-oci.yaml` reads the dependency version from `Chart.yaml` and refuses any other tag.

## What a release does

`release-oci.yaml` calls the organisation's shared `release-oci` workflow:

1. `lint.yaml` must already have **succeeded** on the commit; a commit no lint run ever passed on is
   refused. The tag must also equal the dependency version (above).
2. Before anything is pushed: the version is checked to be a plain `X.Y.Z`, the `PACKAGES_TOKEN`
   secret must be present (value never printed), the chart's images are gated, and the index's own
   content checks run on the package.
3. The chart is pushed to `oci://ghcr.io/krateo-blueprints/charts/external-secrets:<tag>` and then to the
   Marketplace index, **operators** channel, from the bytes GHCR holds. A published version is
   immutable: an identical re-release is skipped, a different one is refused.
4. A final job asserts the package is exactly `external-secrets-<tag>.tgz`.

A manual run (`workflow_dispatch`) is a dry run by default and needs `chart_version`.

## Bumping the upstream version

Change the dependency version and `appVersion` together, then tag the new dependency version (the tag must equal it). Changing the version moves the served apiVersion
(`composition.krateo.io/v2-14-0`), so on any cluster with live instances of `ExternalSecrets` that is a migration and
needs planning, not just a tag.
