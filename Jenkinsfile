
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
            echo "Starting Flask application..."

            venv/bin/python src/app.py > app.log 2>&1 &
            APP_PID=$!

            trap 'kill $APP_PID 2>/dev/null || true' EXIT

            echo "Waiting for Flask..."

            for i in $(seq 1 15); do
                if curl -fsS http://127.0.0.1:5000/ >/dev/null; then
                    echo "Flask is running!"
                    break
                fi
                sleep 1
            done

            curl -fsS http://127.0.0.1:5000/

            echo "Preparing ZAP report directory..."

            mkdir -p "$WORKSPACE/zap-output"
            chmod 777 "$WORKSPACE/zap-output"

            echo "Starting OWASP ZAP..."

            docker run --rm --network host \
                -v "$WORKSPACE/zap-output:/zap/wrk:rw" \
                ghcr.io/zaproxy/zaproxy:stable \
                zap-baseline.py \
                -t http://127.0.0.1:5000 \
                -r zap-report.html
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
