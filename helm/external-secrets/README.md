# External Secrets

Installs the [External Secrets Operator](https://external-secrets.io/). It reads passwords and other secrets from a store outside the cluster, such as
AWS Secrets Manager, Azure Key Vault, HashiCorp Vault or OpenBao, and keeps them up to date as Kubernetes Secrets.

## Install it only once per cluster
**Krateo doesn't refuse a second copy yet, and removing one does damage.** The copy takes over the definitions of the first operator. Deleting the copy
then deletes these definitions, and Kubernetes deletes every `ExternalSecret` and every store with them. The Kubernetes Secrets made from them can go too.

To check first: if this command shows anything, the operator is already there and you can use it.

```sh
kubectl get crd externalsecrets.external-secrets.io
```

## What must exist first
Nothing for the operator. To use it, you need a secret store and an access to it.

## What you can set
Everything under `external-secrets` goes to the upstream chart, unchanged. See its
[values](https://github.com/external-secrets/external-secrets/tree/main/deploy/charts/external-secrets). You don't have to set anything.

## Use it
Create a `SecretStore` that says where the secrets are, then an `ExternalSecret` for each Secret you want. The upstream
[guide](https://external-secrets.io/latest/introduction/getting-started/) shows both.

## Delete it
**Deleting it deletes the definitions, and with them every `ExternalSecret` and store in the cluster.** Kubernetes Secrets that were made with the
default setting (`creationPolicy: Owner`) go too, so programs that need them stop working at their next start. Nothing is deleted in the store outside
the cluster. Nothing of the operator stays behind.
