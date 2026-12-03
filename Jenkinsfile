
pipeline {
    agent any

    stages {

       stage('Clonage') {
    steps {
        checkout scm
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
                sh 'PYTHONPATH="$WORKSPACE" venv/bin/python -m pytest tests/'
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
                sh '''
            venv/bin/python src/app.py &
            APP_PID=$!

            sleep 5

            docker run --rm --network host \
                ghcr.io/zaproxy/zaproxy:stable \
                zap-baseline.py -t http://127.0.0.1:5000

            ZAP_STATUS=$?

            kill $APP_PID || true

            exit $ZAP_STATUS
        '''
    }
}


        stage('Clean') {
            steps {
                sh 'rm -rf venv'
            }
        }
    }

    post {
        success {
            echo 'Pipeline DevSecOps réussi'
        }

        failure {
            echo 'Pipeline échoué - faille détectée'
        }
    }
}
