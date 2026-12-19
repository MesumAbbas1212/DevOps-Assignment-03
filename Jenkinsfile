pipeline {
    agent { label 'fa23-bse-048-linux' }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                sh 'ls -la'
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job Name: ${JOB_NAME}"
                    echo "Build Number: ${BUILD_NUMBER}"
                    echo "Agent Name: ${NODE_NAME}"
                    echo "Workspace: ${WORKSPACE}"
                    python3 --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/pip install --upgrade pip
                    .venv/bin/pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                script {
                    catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                        sh '''
                            mkdir -p reports
                            .venv/bin/python -m pytest test_app.py -v --junitxml=reports/junit.xml
                        '''
                    }
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '.venv/bin/python generate_report.py'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'reports/junit.xml, test-report.json', allowEmptyArchive: true
                junit testResults: 'reports/junit.xml', allowEmptyResults: true
            }
        }

        stage('Send Report') {
            steps {
                sh 'curl -fsS -X POST -H "Content-Type: application/json" --data-binary @test-report.json http://host.docker.internal:5001/report'
            }
        }
    }
}
