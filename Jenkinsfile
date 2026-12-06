pipeline {
    agent any

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        timeout(time: 35, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        AWS_REGION = 'ap-south-1'
        AWS_PAGER = ''
        ECR_REPOSITORY = 'supplyaxis-ai'
        APP_CONTAINER = 'supplyaxis-production'
        SHIPMENTS_TABLE = 'supplyaxis-shipments'
        PLANS_TABLE = 'supplyaxis-delivery-plans'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm

                script {
                    env.GIT_SHA = sh(
                        script: 'git rev-parse --short=12 HEAD',
                        returnStdout: true
                    ).trim()

                    env.AWS_ACCOUNT = sh(
                        script: 'aws sts get-caller-identity --query Account --output text',
                        returnStdout: true
                    ).trim()

                    env.ECR_REGISTRY = "${env.AWS_ACCOUNT}.dkr.ecr.${env.AWS_REGION}.amazonaws.com"

                    env.IMAGE_TAG = "${env.BUILD_NUMBER}-${env.GIT_SHA}-${System.currentTimeMillis()}"

                    env.IMAGE_URI = "${env.ECR_REGISTRY}/${env.ECR_REPOSITORY}:${env.IMAGE_TAG}"

                    env.TEST_IMAGE = "supplyaxis-test:${env.IMAGE_TAG}"
                }

                echo "Commit: ${env.GIT_SHA}"
                echo "Image: ${env.IMAGE_URI}"
            }
        }

        stage('Automated Tests') {
            steps {
                sh '''
                    docker build --target test -t "$TEST_IMAGE" .

                    docker run --rm \
                        -e APP_ENV=development \
                        -e STORAGE_BACKEND=local \
                        "$TEST_IMAGE" python -m pytest tests/ -q
                '''
            }
        }

        stage('Build Production Image') {
            steps {
                sh '''
                    docker build --target production -t "$IMAGE_URI" .
                '''
            }
        }

        stage('Publish to Amazon ECR') {
            steps {
                sh '''#!/usr/bin/env bash
set +x
set -euo pipefail

trap 'docker logout "$ECR_REGISTRY" >/dev/null 2>&1 || true' EXIT

aws ecr get-login-password --region "$AWS_REGION" |
    docker login --username AWS --password-stdin "$ECR_REGISTRY"

docker push "$IMAGE_URI"
docker pull "$IMAGE_URI"
'''
            }
        }

        stage('Deploy and Verify') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'gemini_api_key',
                        variable: 'GOOGLE_API_KEY'
                    ),
                    usernamePassword(
                        credentialsId: 'supplyaxis_operator',
                        usernameVariable: 'SUPPLYAXIS_OPERATOR_USER',
                        passwordVariable: 'SUPPLYAXIS_OPERATOR_PASSWORD'
                    )
                ]) {
                    sh '''#!/usr/bin/env bash
set +x
set -euo pipefail

if [ "${#SUPPLYAXIS_OPERATOR_PASSWORD}" -lt 16 ]; then
    echo "Operator password must contain at least 16 characters."
    exit 1
fi

if [ -z "$GOOGLE_API_KEY" ]; then
    echo "Gemini credential is missing."
    exit 1
fi

PREVIOUS="${APP_CONTAINER}-previous"
MOVED=0
NEW_ATTEMPT=0

if docker container inspect "$PREVIOUS" >/dev/null 2>&1; then
    echo "Previous rollback container exists. Inspect it before deploying."
    exit 1
fi

rollback() {
    RC=$?
    trap - EXIT

    if [ "$RC" -ne 0 ]; then
        echo "Deployment failed. Starting rollback."

        if [ "$NEW_ATTEMPT" -eq 1 ]; then
            docker rm -f "$APP_CONTAINER" >/dev/null 2>&1 || true
        fi

        if [ "$MOVED" -eq 1 ]; then
            docker rename "$PREVIOUS" "$APP_CONTAINER"
            docker start "$APP_CONTAINER"
            echo "Previous application restored."
        else
            echo "No previous deployment available."
        fi
    fi

    exit "$RC"
}

trap rollback EXIT

if docker container inspect "$APP_CONTAINER" >/dev/null 2>&1; then
    docker rename "$APP_CONTAINER" "$PREVIOUS"
    MOVED=1
    docker stop "$PREVIOUS"
fi

NEW_ATTEMPT=1

docker run -d \
    --name "$APP_CONTAINER" \
    --restart unless-stopped \
    -p 127.0.0.1:8000:8000 \
    -e APP_ENV=production \
    -e STORAGE_BACKEND=dynamodb \
    -e SUPPLYAXIS_PUBLIC_DEMO=true \
    -e GOOGLE_GENAI_USE_VERTEXAI=FALSE \
    -e GOOGLE_API_KEY \
    -e SUPPLYAXIS_OPERATOR_USER \
    -e SUPPLYAXIS_OPERATOR_PASSWORD \
    -e AWS_REGION \
    -e SHIPMENTS_TABLE \
    -e PLANS_TABLE \
    "$IMAGE_URI"

echo "Waiting for application health..."

HEALTHY=0

for attempt in $(seq 1 30); do
    if curl -fsS --max-time 5 http://127.0.0.1:8000/api/health; then
        HEALTHY=1
        break
    fi

    sleep 2
done

if [ "$HEALTHY" -ne 1 ]; then
    echo "Application health check failed."
    exit 1
fi

echo
echo "Running authenticated smoke tests..."

docker exec -i "$APP_CONTAINER" python - <<'PYTHON'
import os
import json
import base64
import urllib.request
import urllib.error

base = "http://127.0.0.1:8000"

user = os.environ["SUPPLYAXIS_OPERATOR_USER"]
password = os.environ["SUPPLYAXIS_OPERATOR_PASSWORD"]

token = base64.b64encode(
    f"{user}:{password}".encode()
).decode()

# Public portfolio pages must work without credentials.
for path in ["/", "/api/dashboard", "/api/shipments", "/api/plans"]:
    with urllib.request.urlopen(base + path, timeout=30) as response:
        assert response.status == 200
        print("PASS: Public access", path)

# Unauthenticated write requests must be rejected.
try:
    urllib.request.urlopen(
        urllib.request.Request(
            base + "/api/shipments",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST"
        ),
        timeout=10
    )
except urllib.error.HTTPError as error:
    assert error.code == 401
    print("PASS: Authentication enforcement")
else:
    raise RuntimeError("Unauthenticated access was allowed")

# Authenticated requests must work.
for path in ["/", "/api/shipments", "/api/plans"]:
    request = urllib.request.Request(
        base + path,
        headers={"Authorization": "Basic " + token}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        assert response.status == 200
        body = response.read()

        if path.startswith("/api/"):
            json.loads(body)

        print("PASS:", path)

assert os.environ["STORAGE_BACKEND"] == "dynamodb"

print("PASS: DynamoDB storage mode")
print("All deployment smoke tests passed.")
PYTHON

trap - EXIT

if [ "$MOVED" -eq 1 ]; then
    docker rm "$PREVIOUS" || echo "Warning: old container cleanup failed."
fi

echo "SupplyAxis deployed successfully."
'''
                }
            }
        }
    }

    post {
        success {
            echo 'SupplyAxis CI/CD pipeline completed successfully.'
            echo "Deployed image: ${env.IMAGE_URI}"
        }

        failure {
            echo 'Pipeline failed. Inspect the failed stage in Console Output.'
        }

        always {
            sh '''
                if [ -n "${TEST_IMAGE:-}" ]; then
                    docker image rm "$TEST_IMAGE" >/dev/null 2>&1 || true
                fi
            '''
        }
    }
}
