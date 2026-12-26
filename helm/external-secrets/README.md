# External Secrets

Installs the [External Secrets Operator](https://external-secrets.io/). It reads passwords and other secrets from a store outside the cluster, such as
AWS Secrets Manager, Azure Key Vault, HashiCorp Vault or OpenBao, and keeps them up to date as Kubernetes Secrets.

## Install it only once per cluster
A second installation is refused, also in another namespace. Use the operator that is already there. This command finds it:

```sh
kubectl get deployments --all-namespaces --selector app.kubernetes.io/name=external-secrets
```

Versions up to 2.14.0 don't refuse it, and deleting such a second copy deletes the definitions, with every `ExternalSecret` and store in the cluster.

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
the cluster.

**Delete every `ExternalSecret` first, while the operator still runs.** Then nothing of the operator stays behind:

```sh
kubectl delete externalsecrets --all --all-namespaces
```

If you deleted the operator first, the definition `externalsecrets.external-secrets.io` stays and waits for it. This releases it:

```sh
kubectl get externalsecrets --all-namespaces -o jsonpath='{range .items[*]}{.metadata.namespace} {.metadata.name}{"\n"}{end}' |
while read -r namespace name; do
  kubectl -n "$namespace" patch externalsecret "$name" --type=merge -p '{"metadata":{"finalizers":null}}' </dev/null
done
```

Don't install the operator again before that definition is gone. Otherwise the definition disappears after the installation, and the operator runs without it.
