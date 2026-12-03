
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
                sh 'PYTHONPATH="$WORKSPACE" venv/bin/python -m pytest -q tests/'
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
                    trivy image mon_app:latest
                '''
            }
        }

        stage('DAST - OWASP ZAP') {
            steps {
                sh '''
                    python3 -m pip install flask
                    venv/bin/python src/app.py &
                    APP_PID=$!
                    sleep 5
                    zap-baseline.py -t http://localhost:5000
                    kill $APP_PID || true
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
            echo 'Pipeline échoué - vérifier les logs'
        }

        always {
            echo 'Fin du Pipeline DevSecOps'
        }
    }
}
