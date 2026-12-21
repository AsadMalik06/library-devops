# Campus Library: DevOps lab project

Three Flask microservices and PostgreSQL, deployed by Jenkins to Kubernetes (Minikube) and monitored with Prometheus and Grafana.

    web (5000) -> catalog (5001) -> PostgreSQL
    web (5000) -> loans (5002)   -> catalog, PostgreSQL

Pipeline: Code Fetch, Build, Unit Tests, Docker Images, Selenium Tests, Kubernetes Deployment, Monitoring, Cleanup.

## Jenkins credentials
| ID | Kind |
|---|---|
| dockerhub-creds | Username with password (DockerHub access token) |
| db-password | Secret text |
| grafana-password | Secret text |

## Addresses
App :30080, Grafana :30030 (user admin), Prometheus :30090, Jenkins :8080

## Experiments
First run a Jenkins build with SKIP_CLEANUP ticked. Then, on the server:

    sudo -u jenkins -H bash
    cd ~ && git clone https://github.com/YOUR-USERNAME/library-devops && cd library-devops

    bash experiments/scaling.sh              # without HPA, then with HPA (about 20 minutes)
    bash experiments/scaling.sh optimized    # same load after the fix (about 10 minutes)
    bash experiments/fault.sh                # kill a pod and watch it recover
    bash experiments/probe.sh                # leave running while you push a change (rolling update)

To read the reports in your browser:

    python3 -m http.server 30099 -d results  # open http://SERVER-IP:30099, Ctrl+C when done

For the rolling update, change the heading in services/web/templates/index.html on GitHub.
The push starts a new build. Stop probe.sh as soon as the version changes, because a
push-triggered build cleans everything up after 10 minutes.
