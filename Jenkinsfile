
pipeline {
    agent any

    stages {

        stage('Clonage') {
            steps {
                git credentialsId: 'github-token',
                    url: 'https://github.com/MeriemAitChaou/mon_projet.git',
                branch: 'main'
            }
        }

        stage('Setup') {
            steps {
                sh '''
                    python3 -m venv venv
                    venv/bin/pip install --upgrade pip
                    venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Tests unitaires') {
            steps {
                sh 'venv/bin/pytest tests/'
            }
        }

        stage('SAST - Bandit') {
            steps {
                sh 'venv/bin/bandit -r src/ -ll'
            }
        }

        stage('Secrets Scan - Gitleaks') {
            steps {
                sh 'gitleaks detect -s . -v'
            }
        }

        stage('Docker Build + Scan') {
            steps {
                sh '''
                    docker build -t mon_app:latest .
                    /usr/bin/trivy image mon_app:latest
                '''
            }
        }

        stage('DAST - OWASP ZAP') {
            steps {
                script {
                    def zapStatus = sh(
                        returnStatus: true,
                        script: '''
                            set -eu

                            venv/bin/python src/app.py > flask.log 2>&1 &
                            APP_PID=$!

                            trap 'kill $APP_PID 2>/dev/null || true' EXIT

                            READY=0

                            for i in $(seq 1 30); do
                                if curl -fsS http://127.0.0.1:5000/ >/dev/null; then
                                    READY=1
                                    break
                                fi
                                sleep 1
                            done

                            if [ "$READY" -ne 1 ]; then
                                cat flask.log
                                exit 3
                            fi

                            docker run --rm --network host \
                                ghcr.io/zaproxy/zaproxy:stable \
                                zap-baseline.py \
                                -t http://127.0.0.1:5000 -I
                        '''
                    )

                    if (zapStatus == 3) {
                        error('OWASP ZAP execution failed')
                    } else if (zapStatus != 0) {
                        currentBuild.result = 'UNSTABLE'
                        echo "ZAP detected security findings. Exit code: ${zapStatus}"
                    }
                }
            }
        }

        stage('Clean') {
            steps {
                sh 'rm -rf venv'
            }
        }
    }

    post {
        always {
            sh 'rm -rf venv || true'
        }

        success {
            echo 'Pipeline DevSecOps terminé avec succès'
        }

        unstable {
            echo 'Pipeline terminé avec des alertes de sécurité'
        }

        failure {
            echo 'Pipeline échoué - vérifier les logs'
        }
    }
}
