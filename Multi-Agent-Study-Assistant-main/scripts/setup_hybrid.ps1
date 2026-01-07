# Multi-Agent Study Assistant - Hybrid Mode Setup Script
# PowerShell script for Windows
# 이 스크립트는 n8n 하이브리드 모드를 위한 전체 설정을 수행합니다.

param(
    [switch]$SkipDocker,
    [switch]$LocalMode,
    [string]$OpenAIKey,
    [string]$GroqKey
)

$ErrorActionPreference = "Continue"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)

# 색상 출력 함수
function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Write-Header {
    param([string]$Message)
    Write-Host ""
    Write-Host ("=" * 60) -ForegroundColor Cyan
    Write-Host " $Message" -ForegroundColor Yellow
    Write-Host ("=" * 60) -ForegroundColor Cyan
    Write-Host ""
}

function Write-Step {
    param([string]$Step, [string]$Message)
    Write-Host "[$Step] " -ForegroundColor Green -NoNewline
    Write-Host $Message
}

function Write-Success {
    param([string]$Message)
    Write-Host "  ✓ " -ForegroundColor Green -NoNewline
    Write-Host $Message
}

function Write-Warning {
    param([string]$Message)
    Write-Host "  ⚠ " -ForegroundColor Yellow -NoNewline
    Write-Host $Message -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "  ✗ " -ForegroundColor Red -NoNewline
    Write-Host $Message -ForegroundColor Red
}

# ========================================
# 1. 환경 확인
# ========================================
Write-Header "Multi-Agent Study Assistant - Hybrid Mode Setup"

Write-Step "1" "환경 확인 중..."

# Docker 확인
if (-not $SkipDocker -and -not $LocalMode) {
    try {
        $dockerVersion = docker --version 2>$null
        if ($dockerVersion) {
            Write-Success "Docker 설치됨: $dockerVersion"
        } else {
            Write-Error "Docker가 설치되지 않았습니다."
            Write-Warning "Docker Desktop을 설치하거나 -LocalMode 옵션을 사용하세요."
            exit 1
        }
    }
    catch {
        Write-Error "Docker 확인 실패"
        exit 1
    }

    # Docker 실행 확인
    try {
        docker info 2>$null | Out-Null
        Write-Success "Docker Desktop 실행 중"
    }
    catch {
        Write-Error "Docker Desktop이 실행되지 않았습니다."
        Write-Warning "Docker Desktop을 시작한 후 다시 실행하세요."
        exit 1
    }
}

# Python 확인
try {
    $pythonVersion = python --version 2>$null
    Write-Success "Python 설치됨: $pythonVersion"
}
catch {
    Write-Error "Python이 설치되지 않았습니다."
    exit 1
}

# ========================================
# 2. .env 파일 생성
# ========================================
Write-Header "2. 환경 변수 설정"

$envFile = Join-Path $ProjectRoot ".env"
$envExample = Join-Path $ProjectRoot ".env.example"

if (Test-Path $envFile) {
    Write-Success ".env 파일이 이미 존재합니다."
    $overwrite = Read-Host "  기존 .env 파일을 덮어쓰시겠습니까? (y/N)"
    if ($overwrite -ne 'y') {
        Write-Warning ".env 파일 생성을 건너뜁니다."
    }
    else {
        Remove-Item $envFile
    }
}

if (-not (Test-Path $envFile)) {
    Write-Step "2.1" ".env 파일 생성 중..."

    # API 키 입력
    if (-not $OpenAIKey) {
        Write-Host ""
        Write-Host "OpenAI API 키를 입력하세요 (필수 - RAG 임베딩에 필요):" -ForegroundColor Cyan
        $OpenAIKey = Read-Host "  OPENAI_API_KEY"
    }

    if (-not $GroqKey) {
        Write-Host ""
        Write-Host "Groq API 키를 입력하세요 (선택 - 무료 대안):" -ForegroundColor Cyan
        $GroqKey = Read-Host "  GROQ_API_KEY (Enter로 건너뛰기)"
    }

    # n8n 비밀번호 생성
    $n8nPassword = -join ((65..90) + (97..122) + (48..57) | Get-Random -Count 16 | ForEach-Object {[char]$_})

    # 실행 모드 선택
    if ($LocalMode) {
        $executionMode = "local"
    }
    else {
        $executionMode = "n8n"
    }

    # .env 파일 작성
    $envContent = @"
# ===========================================
# API Keys - LLM Providers
# ===========================================
OPENAI_API_KEY=$OpenAIKey
GROQ_API_KEY=$GroqKey
ANTHROPIC_API_KEY=

# ===========================================
# n8n Workflow Engine Settings
# ===========================================
N8N_USER=admin
N8N_PASSWORD=$n8nPassword

# ===========================================
# Execution Mode
# ===========================================
EXECUTION_MODE=$executionMode
"@

    Set-Content -Path $envFile -Value $envContent -Encoding UTF8
    Write-Success ".env 파일 생성 완료"
    Write-Host ""
    Write-Host "  n8n 로그인 정보:" -ForegroundColor Cyan
    Write-Host "    Username: admin" -ForegroundColor White
    Write-Host "    Password: $n8nPassword" -ForegroundColor White
    Write-Host ""
}

# ========================================
# 3. Python 의존성 설치
# ========================================
Write-Header "3. Python 의존성 설치"

Write-Step "3.1" "pip 업그레이드 중..."
python -m pip install --upgrade pip -q

Write-Step "3.2" "의존성 설치 중 (시간이 소요될 수 있습니다)..."
Push-Location $ProjectRoot
try {
    pip install -r requirements.txt -q
    Write-Success "Python 의존성 설치 완료"
}
catch {
    Write-Warning "일부 의존성 설치에 실패했을 수 있습니다."
}
finally {
    Pop-Location
}

# ========================================
# 4. Docker Compose 실행 (n8n 모드)
# ========================================
if (-not $SkipDocker -and -not $LocalMode) {
    Write-Header "4. Docker 서비스 시작"

    Write-Step "4.1" "기존 컨테이너 정리 중..."
    Push-Location $ProjectRoot
    try {
        docker-compose down 2>$null
    }
    catch {}

    Write-Step "4.2" "Docker 이미지 빌드 및 컨테이너 시작 중..."
    Write-Warning "이 작업은 처음 실행 시 몇 분이 소요될 수 있습니다."

    try {
        # n8n과 ChromaDB만 먼저 시작 (Streamlit은 로컬에서 실행)
        docker-compose up -d n8n chromadb

        Write-Success "Docker 서비스 시작됨"

        # 서비스 시작 대기
        Write-Step "4.3" "서비스 초기화 대기 중 (30초)..."
        Start-Sleep -Seconds 30

        # 상태 확인
        Write-Step "4.4" "서비스 상태 확인 중..."
        docker-compose ps
    }
    catch {
        Write-Error "Docker Compose 실행 실패: $_"
    }
    finally {
        Pop-Location
    }

    # 서비스 연결 테스트
    Write-Header "5. 서비스 연결 테스트"

    Write-Step "5.1" "n8n 서버 확인 중..."
    $maxRetries = 10
    $retryCount = 0
    $n8nReady = $false

    while ($retryCount -lt $maxRetries -and -not $n8nReady) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:5678/healthz" -TimeoutSec 5 -ErrorAction Stop
            if ($response.StatusCode -eq 200) {
                $n8nReady = $true
                Write-Success "n8n 서버 연결 성공"
            }
        }
        catch {
            $retryCount++
            Write-Host "  대기 중... ($retryCount/$maxRetries)" -ForegroundColor Gray
            Start-Sleep -Seconds 5
        }
    }

    if (-not $n8nReady) {
        Write-Warning "n8n 서버 연결 실패 - 나중에 수동으로 확인하세요"
    }

    Write-Step "5.2" "ChromaDB 서버 확인 중..."
    $chromaReady = $false
    $retryCount = 0

    while ($retryCount -lt $maxRetries -and -not $chromaReady) {
        try {
            $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/heartbeat" -TimeoutSec 5 -ErrorAction Stop
            if ($response.StatusCode -eq 200) {
                $chromaReady = $true
                Write-Success "ChromaDB 서버 연결 성공"
            }
        }
        catch {
            $retryCount++
            Write-Host "  대기 중... ($retryCount/$maxRetries)" -ForegroundColor Gray
            Start-Sleep -Seconds 5
        }
    }

    if (-not $chromaReady) {
        Write-Warning "ChromaDB 서버 연결 실패 - 나중에 수동으로 확인하세요"
    }
}

# ========================================
# 완료 메시지
# ========================================
Write-Header "설정 완료!"

if ($LocalMode) {
    Write-Host "로컬 모드로 설정되었습니다." -ForegroundColor Green
    Write-Host ""
    Write-Host "Streamlit 앱 실행:" -ForegroundColor Cyan
    Write-Host "  cd $ProjectRoot" -ForegroundColor White
    Write-Host "  python -m streamlit run app.py" -ForegroundColor White
}
else {
    Write-Host "n8n 하이브리드 모드로 설정되었습니다." -ForegroundColor Green
    Write-Host ""
    Write-Host "다음 단계:" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. n8n 워크플로우 설정:" -ForegroundColor Yellow
    Write-Host "   - 브라우저에서 http://localhost:5678 접속" -ForegroundColor White
    Write-Host "   - admin / (위에 표시된 비밀번호) 로 로그인" -ForegroundColor White
    Write-Host "   - Settings > Credentials > Add > OpenAI API" -ForegroundColor White
    Write-Host "   - Workflows > Import > n8n/workflows/*.json 파일들 import" -ForegroundColor White
    Write-Host "   - 각 워크플로우 Active 토글 활성화" -ForegroundColor White
    Write-Host ""
    Write-Host "2. Streamlit 앱 실행:" -ForegroundColor Yellow
    Write-Host "   cd $ProjectRoot" -ForegroundColor White
    Write-Host "   python -m streamlit run app.py" -ForegroundColor White
    Write-Host ""
    Write-Host "서비스 URL:" -ForegroundColor Cyan
    Write-Host "   - Streamlit: http://localhost:8501" -ForegroundColor White
    Write-Host "   - n8n:       http://localhost:5678" -ForegroundColor White
    Write-Host "   - ChromaDB:  http://localhost:8000" -ForegroundColor White
}

Write-Host ""
Write-Host "문제가 있으면 다음 명령으로 로그를 확인하세요:" -ForegroundColor Gray
Write-Host "  docker-compose logs -f" -ForegroundColor White
