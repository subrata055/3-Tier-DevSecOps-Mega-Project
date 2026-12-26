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

## Read the pipeline

| Stage | What to verify |
| --- | --- |
| Checkout and build | The Jenkinsfile checks out the upstream project. Select the intended repository and revision before running it. |
| Gitleaks, SonarQube and Trivy | Gitleaks sets an error exit code. SonarQube uses `abortPipeline: false` and Trivy writes reports. Decide which findings should block a release. |
| Approval and deployment | Review the target context before approving. The pipeline applies [manifests](k8s-prod/) and lists pods and Ingress. Check rollout status and both HTTP routes before declaring success. |

> [!WARNING]
> This is a training configuration. Replace example credentials, hostnames, registry references and certificate settings before use. Keep real secrets outside Git. Review [storage](k8s-prod/sc.yaml) and backup requirements before deploying MySQL.

Adapted from [Aditya Jaiswal's project](https://github.com/jaiswaladi246/3-Tier-DevSecOps-Mega-Project) under the [MIT license](LICENSE). See also the [Slack pipeline variant](Jenkinsfile-slack_notifications) and [monitoring notes](Monitoring/steps.txt).

## Local application setup

1. Install Node.js (version 18 or later is recommended).
2. Install dependencies for both the API and client:

   ```bash
   cd api && npm install
   cd ../client && npm install
   ```

3. Start the API server:

   ```bash
   cd api
   npm start
   ```

4. In a separate terminal, start the React client:

   ```bash
   cd client
   npm start
   ```

5. Open `http://localhost:3000` in your browser to use the application.

The client now displays an animated banner welcoming you to **Cloud Academy**.
