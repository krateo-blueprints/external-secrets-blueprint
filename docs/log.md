---
type: Log
title: external-secrets changelog
description: Notable changes to the external-secrets blueprint, with the measurements that settled each decision.
resource: external-secrets
tags:
  - krateo
  - changelog
  - log
  - secrets
timestamp: 2026-11-17T00:00:00+00:00
---
# Log

## 3.0.1

- Still upstream 3.0.0. Text fields are checked before anything is installed: a text that the vendor's chart can't take is refused, and the order's
  status names the check.
- The release accepts a higher patch version than upstream's, for a repair of our own like this one.

## 3.0.0

- Upstream 3.0.0. `external-secrets.io/v1beta1` is gone: `ExternalSecret`, `ClusterExternalSecret`, `SecretStore` and `ClusterSecretStore` exist only as `v1`.
  `PushSecret` and the generators stay at `v1alpha1`.
- The Kubernetes roles `edit` and `admin` no longer allow writing stores and generators.
- Kubernetes 1.30 or newer. The chart now says so itself, because Helm doesn't check the minimum of a dependency.
- The package's README says what to check before the update from version 2.
- The README's commands for deleting now use the full name `externalsecrets.external-secrets.io`. In a cluster with Krateo the short name `externalsecrets`
  means the installation itself, so the command in the README of 2.15.0 deletes the operator instead of the `ExternalSecret`s.

## 2.15.0

- **A second installation is refused**, also in another namespace. Krateo takes over objects that already exist, so deleting a second copy used to delete all 25
  definitions of the first one.
- The package has a README. It says how to delete the operator cleanly: every `ExternalSecret` first, then the operator.
- Upstream 2.15.0. In the chart only descriptions in two store definitions changed.

## 2.14.0 — initial

Created 2026-11-17.

To publish this component from a registry Krateo controls. The upstream chart already ships a
root `values.schema.json`, so unlike the `kyverno` blueprint this fixes no defect: it moves the
source of truth and nothing else.

### Decisions, and what settled them

**The chart mirrors upstream's version.** A composition's served apiVersion derives from the
chart version, so a krateo-specific version line would have moved `ExternalSecrets` from
upstream's number to `0.1.0` and made every installer pin change a GVK migration. Mirroring
keeps the pin change `repo:`-only. Measured on demo on 2026-11-17: `cloudnative-pg` served
`composition.krateo.io/v0-29-1` with one live instance, and `external-secrets` served
`v2-14-0` with one, so the migration would have been real rather than theoretical.

**The root is closed; the subchart key is open.** The first draft declared only `global` and
closed the root around it. That would have failed **every** install: `coalesceDeps` always
creates a key per dependency and merges its defaults in, and helm validates this schema against
the coalesced result. Corrected before publishing, from helm v3.21.3's source
(`chartutil.ToRenderValues` -> `CoalesceValues` -> `ValidateAgainstSchema`).

**Workflows are byte-identical copies** from `krateo-blueprints/ingress-blueprint`, the existing
repository for upstream wrapper charts on this channel, so they stay diffable against their
source rather than drifting independently.
