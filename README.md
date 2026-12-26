# Three-tier DevSecOps · Jenkins to Kubernetes

A delivery lab for a React frontend, Node.js API and MySQL database. Start with the [Jenkins pipeline](Jenkinsfile_CICD) or verify the Kubernetes routing locally.

```mermaid
flowchart LR
  I[NGINX Ingress] -->|/| F[frontend-svc port 80]
  I -->|/api| B[backend-svc port 5000]
  F --> R[React]
  B --> N[Node.js]
  N --> M[MySQL port 3306]
```

## Verify routing without a cluster

Use Python 3.10+ in a virtual environment at the repository root.

```bash
python -m pip install "PyYAML>=6,<7"
python check_routes.py
```

[The checker](check_routes.py) follows four [Ingress paths](k8s-prod/ingress.yaml) to their Service ports. It checks that each of the three Services selects one workload template and that numeric target ports match declared container ports. This checks manifest consistency only. For a live 502 error, also inspect ready endpoints and application logs.

## Run a disposable local stack

Copy .env.example to .env and supply three different random values. Keep the file local. Run `docker compose up --build` and check `curl -fsS http://127.0.0.1:3000/api/health`. The API returns ready only after a database query. Admin seeding is disabled unless ADMIN_PASSWORD is explicitly configured on the API. Use synthetic records only. Stop with `docker compose down`. MySQL initialization variables only take effect on fresh storage.

## Pipeline boundaries

[GitHub Actions](.github/workflows/validate.yml) tests the route map and boots a disposable Compose stack with generated secrets. [Jenkins](Jenkinsfile_CICD) checks out this repository's main branch, runs Gitleaks and Trivy, requires a passing SonarQube gate and checks both commit-tagged images. Findings can block releases. Only RELEASE=true enables GHCR publication and a separate human approval before deployment.

Configure a trusted Jenkins agent with Docker, Gitleaks, Trivy, Python/PyYAML, kubectl, curl and sonar-scanner. Configure the sonar server and webhook, ghcr-publisher credentials and a least-privilege sandbox-kubeconfig file. Create the isolated prod namespace, the EBS CSI storage prerequisites and a mysql-secret with MYSQL_ROOT_PASSWORD, DB_PASSWORD and JWT_SECRET outside Git. Configure GHCR pull access where required. For a remote database mount its CA and set DB_CA_FILE. Local Compose assumes an isolated test network.

The pipeline waits for the MySQL StatefulSet and both Deployments, then tests the frontend and proxied database readiness through a loopback port forward. Optional Ingress and certificate samples use example domains and require customization. Inspect rollout history and redeploy a known good SHA if an application release fails. Recover databases separately from verified backups.

Based on [Aditya Jaiswal's learning project](https://github.com/jaiswaladi246/3-Tier-DevSecOps-Mega-Project) under the [MIT license](LICENSE). Older setup notes are reference material only.
