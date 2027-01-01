// Pipeline Jenkins équivalent au workflow GitHub Actions (TP6)
// Déclenché par le webhook GitHub (Settings > Webhooks > http://<jenkins>/github-webhook/)
// Prérequis Jenkins : plugins Git, GitHub, Pipeline, Docker disponible sur l'agent,
// identifiant "ghcr-credentials" (Username with password : compte GitHub + jeton write:packages).
pipeline {
    agent any

    triggers {
        githubPush()
    }

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    environment {
        IMAGE_NAME = 'ghcr.io/salmachalbi/mlops-water-quality'
        IMAGE_TAG  = "${env.GIT_COMMIT ? env.GIT_COMMIT.take(7) : env.BUILD_NUMBER}"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Installation') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements-dev.txt
                '''
            }
        }

        stage('Entraînement') {
            steps {
                sh '. venv/bin/activate && python ci/entrainer_ci.py'
            }
        }

        stage('Tests') {
            steps {
                sh '. venv/bin/activate && python -m pytest tests -v --junitxml=reports/pytest.xml'
            }
            post {
                always {
                    junit 'reports/pytest.xml'
                }
            }
        }

        stage('Image Docker') {
            steps {
                sh 'docker build -f docker/Dockerfile -t $IMAGE_NAME:$IMAGE_TAG -t $IMAGE_NAME:latest .'
            }
        }

        stage('Test du conteneur') {
            steps {
                sh '''
                    docker rm -f api-jenkins || true
                    docker run -d --name api-jenkins -p 8001:8000 $IMAGE_NAME:$IMAGE_TAG
                    for i in $(seq 1 30); do
                        curl -fs http://localhost:8001/health && break
                        sleep 2
                    done
                    curl -fs http://localhost:8001/health
                    curl -fs -X POST http://localhost:8001/predict \
                        -H "Content-Type: application/json" \
                        -d '{"ph":7,"Hardness":196,"Solids":20000,"Chloramines":7,"Sulfate":333,"Conductivity":420,"Organic_carbon":14,"Trihalomethanes":66,"Turbidity":4}'
                '''
            }
            post {
                always {
                    sh 'docker rm -f api-jenkins || true'
                }
            }
        }

        stage('Publication GHCR') {
            when {
                anyOf {
                    branch 'develop'
                    expression { env.GIT_BRANCH == 'origin/develop' }
                }
            }
            steps {
                withCredentials([usernamePassword(credentialsId: 'ghcr-credentials',
                                                  usernameVariable: 'GHCR_USER',
                                                  passwordVariable: 'GHCR_TOKEN')]) {
                    sh '''
                        echo "$GHCR_TOKEN" | docker login ghcr.io -u "$GHCR_USER" --password-stdin
                        docker push $IMAGE_NAME:$IMAGE_TAG
                        docker push $IMAGE_NAME:latest
                    '''
                }
            }
            post {
                always {
                    sh 'docker logout ghcr.io || true'
                }
            }
        }
    }

    post {
        success { echo "Pipeline reussi : $IMAGE_NAME:$IMAGE_TAG" }
        failure { echo 'Pipeline en echec : voir les logs' }
    }
}
