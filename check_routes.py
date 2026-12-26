"""Check the demo's Kubernetes routing offline. Requires PyYAML."""
from pathlib import Path
import sys
import yaml


def check(directory):
    docs = [doc for path in sorted(directory.glob("*.yaml"))
            for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")) if doc]
    services = {d["metadata"]["name"]: d["spec"] for d in docs if d["kind"] == "Service"}
    workloads = [d for d in docs if d["kind"] in {"Deployment", "StatefulSet"}]
    routes = [path for d in docs if d["kind"] == "Ingress"
              for rule in d["spec"]["rules"] for path in rule["http"]["paths"]]
    if not routes or not {"frontend-svc", "backend-svc", "mysql"} <= services.keys():
        raise ValueError("Missing demo routes or services")
    for name, svc in services.items():
        selector = svc["selector"]
        matches = [d for d in workloads if selector and selector.items() <=
                   d["spec"]["template"]["metadata"]["labels"].items()]
        if len(matches) != 1:
            raise ValueError(f"{name} selects {len(matches)} workload templates")
        pod = matches[0]["spec"]["template"]["spec"]
        ports = {p["containerPort"] for c in pod["containers"] for p in c.get("ports", [])}
        for p in svc["ports"]:
            if p.get("targetPort", p["port"]) not in ports:
                raise ValueError(f"{name} targets an undeclared container port")
        print(f"{name} -> {matches[0]['metadata']['name']}")
    for route in routes:
        backend = route["backend"]["service"]
        name = backend["name"]
        if backend["port"]["number"] not in {p["port"] for p in services[name]["ports"]}:
            raise ValueError(f"{route['path']} uses a missing port on {name}")
    print(f"Checked {len(routes)} ingress paths and {len(services)} services")


if __name__ == "__main__":
    try:
        check(Path(__file__).resolve().parent / "k8s-prod")
    except (KeyError, ValueError, yaml.YAMLError) as error:
        sys.exit(f"Routing check failed: {error}")
