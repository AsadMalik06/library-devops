pipeline {
    agent any
    triggers { githubPush() }
    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
    }
    parameters {
        booleanParam(name: 'SKIP_CLEANUP', defaultValue: false, description: 'Keep the app running for experiments')
        string(name: 'CLEANUP_DELAY_MINUTES', defaultValue: '10', description: 'Wait before cleanup')
    }
    environment {
        SERVICES = 'web catalog loans'
    }
    stages {
        stage('Code Fetch') {
            steps {
                script {
                    def info = checkout scm
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${info.GIT_COMMIT.take(7)}"
                    echo "Repository: ${info.GIT_URL}"
                    echo "Branch: ${info.GIT_BRANCH}"
                    echo "Checkout successful, commit ${info.GIT_COMMIT}"
                }
                sh 'rm -rf reports && mkdir -p reports'
            }
        }
        stage('Code Build') {
            agent { docker { image 'python:3.12-slim'; reuseNode true } }
            steps {
                sh '''
                    export HOME="$WORKSPACE/.home"
                    for s in $SERVICES; do
                        echo "=== Building $s ==="
                        python -m venv ".venv/$s"
                        ".venv/$s/bin/pip" install -q -r "services/$s/requirements.txt" -r requirements-test.txt
                        ".venv/$s/bin/python" -m compileall -q "services/$s"
                    done
                '''
            }
        }
        stage('Unit Tests') {
            agent { docker { image 'python:3.12-slim'; reuseNode true } }
            steps {
                sh '''
                    failed=0
                    for s in $SERVICES; do
                        ".venv/$s/bin/python" -m pytest "services/$s/tests" -p no:cacheprovider \
                            --junitxml="reports/unit-$s.xml" || failed=1
                    done
                    exit $failed
                '''
            }
            post { always { junit 'reports/unit-*.xml' } }
        }
        stage('Docker Images') {
            environment { DOCKERHUB = credentials('dockerhub-creds') }
            steps {
                sh '''
                    echo "$DOCKERHUB_PSW" | docker login -u "$DOCKERHUB_USR" --password-stdin
                    for s in $SERVICES; do
                        image="$DOCKERHUB_USR/library-$s"
                        docker build --build-arg APP_VERSION="$IMAGE_TAG" -t "$image:$IMAGE_TAG" -t "$image:latest" "services/$s"
                        docker push "$image:$IMAGE_TAG"
                        docker push "$image:latest"
                    done
                    docker logout
                '''
            }
        }
        stage('Functional Tests') {
            environment { DOCKERHUB = credentials('dockerhub-creds') }
            steps {
                sh '''
                    export DOCKERHUB_USER="$DOCKERHUB_USR" HOST_UID=$(id -u) HOST_GID=$(id -g)
                    docker compose -f docker-compose.test.yml up -d --no-build --wait web selenium
                    docker compose -f docker-compose.test.yml run --rm tests
                '''
            }
            post {
                always {
                    sh 'docker compose -f docker-compose.test.yml --profile test down -v || true'
                    junit allowEmptyResults: true, testResults: 'reports/functional.xml'
                    archiveArtifacts allowEmptyArchive: true, artifacts: 'reports/**'
                }
            }
        }
        stage('Kubernetes Deployment') {
            environment { DOCKERHUB = credentials('dockerhub-creds') }
            steps {
                withCredentials([string(credentialsId: 'db-password', variable: 'DB_PASSWORD')]) {
                    sh 'bash scripts/deploy.sh "$DOCKERHUB_USR" "$IMAGE_TAG"'
                }
            }
        }
        stage('Monitoring') {
            steps {
                withCredentials([string(credentialsId: 'grafana-password', variable: 'GRAFANA_PASSWORD')]) {
                    sh 'bash scripts/monitoring.sh'
                }
            }
        }
        stage('Cleanup') {
            when { expression { !params.SKIP_CLEANUP } }
            environment { DOCKERHUB = credentials('dockerhub-creds') }
            steps {
                sleep time: params.CLEANUP_DELAY_MINUTES.toInteger(), unit: 'MINUTES'
                sh 'bash scripts/cleanup.sh "$DOCKERHUB_USR"'
            }
        }
    }
}
