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
Kubernetes 1.30 or newer. To use the operator, you need a secret store and an access to it.

## Update from version 2
Your `ExternalSecret`s, stores and the Secrets they made stay. Check three things **before** the update:

1. **Files that say `external-secrets.io/v1beta1` stop working.** Change them to `external-secrets.io/v1`. This concerns `ExternalSecret`,
   `ClusterExternalSecret`, `SecretStore` and `ClusterSecretStore`. `PushSecret` and all generators stay at `v1alpha1`. If
   `external-secrets.crds.unsafeServeV1Beta1` is set to `true`, remove it, or the update is refused.
2. **Clusters where External Secrets was first installed before version 0.16.0** may still hold objects in the old version. This command must print only `["v1"]`:

   ```sh
   for d in externalsecrets clusterexternalsecrets secretstores clustersecretstores; do
     kubectl get crd "$d.external-secrets.io" -o jsonpath='{.status.storedVersions}{"\n"}'
   done
   ```

   If it prints `v1beta1`, first follow
   [Migrate the stored objects](https://external-secrets.io/latest/guides/migration-3.0/#migrate-the-stored-objects). Never delete a definition to get past this:
   that deletes every object of its kind.

   If `kubectl apply` then says `metadata.resourceVersion: Invalid value` for one of these objects, remove kubectl's note from it and apply again. For a store:
   `kubectl -n NAMESPACE annotate secretstores.external-secrets.io NAME kubectl.kubernetes.io/last-applied-configuration-`
3. **People with the Kubernetes roles `edit` or `admin` can no longer create, change or delete stores and generators**, only `ExternalSecret` and
   `PushSecret`. A cluster administrator still can. The new role that ends in `-platform-admin` allows it, but give it only to platform administrators.

The upstream [guide](https://external-secrets.io/latest/guides/migration-3.0/) has the rest, such as TLS 1.0 and 1.1, which are no longer accepted.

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
kubectl delete clusterexternalsecrets.external-secrets.io --all
kubectl delete externalsecrets.external-secrets.io --all --all-namespaces
```

**Always write the full name `externalsecrets.external-secrets.io`.** Krateo calls this installation `externalsecrets` too, and the short name means the
installation: `kubectl delete externalsecrets --all` deletes the operator, not your `ExternalSecret`s.

If you deleted the operator first, the definition `externalsecrets.external-secrets.io` stays and waits for it. This releases it:

```sh
kubectl get externalsecrets.external-secrets.io --all-namespaces -o jsonpath='{range .items[*]}{.metadata.namespace} {.metadata.name}{"\n"}{end}' |
while read -r namespace name; do
  kubectl -n "$namespace" patch externalsecrets.external-secrets.io "$name" --type=merge -p '{"metadata":{"finalizers":null}}' </dev/null
done
```

Don't install the operator again before that definition is gone. Otherwise the definition disappears after the installation, and the operator runs without it.
