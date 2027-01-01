#!/usr/bin/env python3
"""Order the chart with text the upstream chart can't take, and with text it can. Only the first must be refused, and for its text.

    python3 -I .github/scripts/check_text_fields.py helm/external-secrets     (after helm dependency update)
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

LINES = ["a\nb", "a\rb", "a\u0085b", "a\u2028b", "a\u2029b", "a\u007fb"]
REASONS = ("does not match pattern", "a text field ", "the name of a label ")
KEY = "external-secrets/"
BASE = {"external-secrets": {"installCRDs": False, "bitwarden-sdk-server": {"enabled": True}, "grafanaDashboard": {"enabled": True}, "livenessProbe": {"enabled": True},
                             "serviceMonitor": {"enabled": True, "renderMode": "alwaysRender"}}}
B = "bitwarden-sdk-server/"
# Texts of the operator, its webhook, its certificate part and the Bitwarden server, inside a list, and as a name.
FIELDS = [
    B + "fullnameOverride", B + "namespaceOverride", B + "image/repository", B + "image/tag", B + "image/pullPolicy", B + "image/tls/secretName", B + "service/type",
    B + "podDnsPolicy", "image/repository", "image/tag", "image/pullPolicy", "image/flavour", "nameOverride", "fullnameOverride", "namespaceOverride", "controllerClass",
    "extraArgs/a", "extraArgs{}", "tls/ciphers", "tls/curvePreferences[]", "log/level", "dnsPolicy", "priorityClassName", "serviceAccount/name", "serviceMonitor/interval",
    "livenessProbe/spec/address", "grafanaDashboard/sidecarLabel", "webhook/certDir", "webhook/failurePolicy", "webhook/image/tag", "webhook/service/type",
    "webhook/service/loadBalancerIP", "certController/requeueInterval", "certController/log/level", "global/repository", "podAnnotations{}", "extraObjects[]",
]
REFUSED = [
    ("extraObjects", [{"kind": "ConfigMap", "data": {"a": '{{ fail "x" }}'}}]), ("extraInitContainers", [{"name": "{{ .Values.log.level }}"}]),
    ("webhook/extraInitContainers", [{"name": "{{- .Release.Name }}"}]), ("certController/extraInitContainers", [{"{{ .Release.Time }}": "a"}]),
    ("controllerClass", "a: b"), ("extraArgs{}", "a: b"), ("dnsPolicy", "{a: b}"), ("dnsPolicy", "'a"), ("priorityClassName", "&a"), ("fullnameOverride", '"a"'),
    ("grafanaDashboard/sidecarLabel", "a: b #"), (B + "image/tag", 'a" #'),
]
ACCEPTED = [
    ("extraObjects", [{"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "{{ .Release.Name }}-a"}, "data": {"a": "two\nlines", "b": "x={{ `{{ .password }}` }}"}}]),
    ("extraInitContainers", [{"name": "a", "image": "a:1", "command": ["sh", "-c", "a\nb"]}]), ("extraArgs", {"loglevel": "debug", "a": '{"b":1}', "c": "", "d": 2}),
    ("livenessProbe/spec/address", "[::]"), ("webhook/readinessProbe/address", "[::]"), ("livenessProbe/spec/exec", {"command": ["a\nb"]}),
    ("extraEnv", [{"name": "A", "value": "two\nlines: {{ x }}"}]), ("podAnnotations", {"note": "two\nlines"}), ("webhook/annotations", {"a": "b\nc"}),
    ("global", {"podLabels": {"a": "b"}, "note": "two\nlines"}), ("tolerations", [{"key": "a", "operator": "Exists"}]), ("tls/curvePreferences", ["X25519", "P-256"]),
    ("image/tag", ""), ("image/repository", "registry.example.com:5000/external-secrets"), ("replicaCount", 2), ("scopedNamespace", "team-a"), ("runtimeClassName", "gvisor"),
    ("certController/podDisruptionBudget/minAvailable", "50%"), (B + "podAnnotations", {"a": "b\nc"}), (B + "image/tag", "v0.6.0"), (B + "commonLabels", {"a": "b"}),
]


def order(chart, path, value):
    if path.endswith("[]"):
        path, value = path[:-2], [value]
    elif path.endswith("{}"):
        path, value = path[:-2], {value: "1"}
    values = json.loads(json.dumps(BASE))
    at = values
    *parents, last = (KEY + path).split("/")
    for key in parents:
        at = at.setdefault(key, {})
    at[last] = value
    return subprocess.run(["helm", "template", "demo", chart, "-n", "demo", "-f", "-"], input=json.dumps(values), capture_output=True, text=True)


def main(chart):
    refused = [(path, text) for path in FIELDS for text in LINES] + REFUSED
    with ThreadPoolExecutor(4) as pool:
        bad = list(pool.map(lambda x: order(chart, *x), refused))
        good = list(pool.map(lambda x: order(chart, *x), ACCEPTED))
    wrong = [f"{path} = {ascii(value)} must be refused for its text: {got.stderr[:300]}" for (path, value), got in zip(refused, bad)
             if not got.returncode or not any(reason in got.stderr for reason in REASONS)]
    wrong += [f"{path} = {ascii(value)} must work: {got.stderr[:300]}" for (path, value), got in zip(ACCEPTED, good) if got.returncode]
    print("\n".join(wrong + [f"{chart}: {len(refused)} refused and {len(ACCEPTED)} accepted orders, {len(wrong)} wrong"]))
    return bool(wrong)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
