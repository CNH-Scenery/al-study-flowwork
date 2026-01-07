# n8n Workflows for Multi-Agent Study Assistant

n8n 워크플로우 설정 및 사용 가이드입니다.

## Directory Structure

```
n8n/
├── README.md                     # 이 파일
├── credentials/                  # 크레덴셜 백업 (git 제외)
└── workflows/                    # 워크플로우 JSON 파일들
    ├── learning_plan.json        # 학습계획 생성 워크플로우
    ├── quiz_generator.json       # 퀴즈 생성 워크플로우
    ├── tutor.json                # 튜터링 워크플로우
    └── rag_search.json           # RAG 검색 워크플로우
```

---

## Quick Start

### 1. 인프라 시작

```powershell
# Docker Compose로 전체 스택 실행
docker-compose up -d

# 상태 확인
docker-compose ps
```

### 2. n8n 접속

- **URL:** http://localhost:5678
- **Username:** admin (또는 .env의 N8N_USER)
- **Password:** .env의 N8N_PASSWORD

### 3. OpenAI Credential 설정

1. n8n UI 접속
2. 좌측 메뉴 → **Settings** → **Credentials**
3. **Add Credential** 클릭
4. **OpenAI API** 선택
5. API Key 입력 후 저장
6. **중요:** Credential 이름을 `OpenAI API`로 설정 (워크플로우에서 참조)

### 4. 워크플로우 Import

1. n8n UI에서 좌측 상단 **+** 버튼 클릭
2. **Import from File** 선택
3. `n8n/workflows/` 폴더에서 JSON 파일 선택
4. 각 워크플로우 Import 후 **Active** 토글 활성화

---

## Workflows Overview

### 1. Learning Plan Generator

**파일:** `learning_plan.json`
**Webhook:** `POST /webhook/learning-plan`

학생 분석 → 로드맵 생성 → 리소스 검색을 순차적으로 실행하여 종합적인 학습 계획을 생성합니다.

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Webhook    │────▶│ Student     │────▶│ Roadmap     │
│  Trigger    │     │ Analyzer    │     │ Creator     │
└─────────────┘     └─────────────┘     └──────┬──────┘
      │                                        │
      ▼                                        ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Resource   │────▶│ Resource    │────▶│  Combine    │
│  Search     │     │ Finder      │     │  Results    │
└─────────────┘     └─────────────┘     └─────────────┘
```

**Request:**
```json
{
  "topic": "Python 기초",
  "subject_category": "programming",
  "knowledge_level": "beginner",
  "learning_goal": "웹 개발을 위한 Python 학습",
  "time_available": "5-10",
  "learning_style": "visual"
}
```

**Response:**
```json
{
  "success": true,
  "analysis": "학생 분석 결과...",
  "roadmap": "학습 로드맵...",
  "resources": "추천 학습 자료..."
}
```

---

### 2. Quiz Generator

**파일:** `quiz_generator.json`
**Webhook:** `POST /webhook/quiz`

주제와 난이도에 맞는 퀴즈를 생성합니다.

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Webhook    │────▶│  Prepare    │────▶│  Generate   │
│  Trigger    │     │  Prompt     │     │  Quiz       │
└─────────────┘     └─────────────┘     └─────────────┘
```

**Request:**
```json
{
  "topic": "Python 함수",
  "difficulty": "intermediate",
  "focus_areas": "함수 정의, 매개변수, 반환값",
  "num_questions": 10,
  "knowledge_level": "intermediate"
}
```

**Response:**
```json
{
  "success": true,
  "quiz": "퀴즈 내용 (문제 + 정답 + 해설)..."
}
```

---

### 3. AI Tutor

**파일:** `tutor.json`
**Webhook:** `POST /webhook/tutor`

학생 질문에 대한 상세한 튜터링 응답을 생성합니다.

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Webhook    │────▶│  Prepare    │────▶│  Generate   │
│  Trigger    │     │  Context    │     │  Response   │
└─────────────┘     └─────────────┘     └─────────────┘
```

**Request:**
```json
{
  "question": "Python에서 리스트와 튜플의 차이점은?",
  "topic": "Python 자료구조",
  "context": "기초 문법은 이해하고 있음",
  "knowledge_level": "intermediate"
}
```

**Response:**
```json
{
  "success": true,
  "response": "튜터 응답 (개념 설명 + 예제 + 연습 문제)..."
}
```

---

### 4. RAG Document Search

**파일:** `rag_search.json`
**Webhook:** `POST /webhook/rag-search`

업로드된 문서에서 관련 내용을 검색하고 답변을 생성합니다.

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  Webhook    │────▶│  Create     │────▶│  Query      │
│  Trigger    │     │  Embedding  │     │  ChromaDB   │
└─────────────┘     └─────────────┘     └──────┬──────┘
                                               │
                    ┌─────────────┐            ▼
                    │  Response   │◀────┌─────────────┐
                    │             │     │  Generate   │
                    └─────────────┘     │  RAG Answer │
                                        └─────────────┘
```

**Request:**
```json
{
  "question": "문서에서 API 인증 방법은?",
  "collection_name": "study_materials",
  "k": 4
}
```

**Response:**
```json
{
  "success": true,
  "response": "문서 기반 답변...",
  "sources": [
    {
      "source": "api_guide.pdf",
      "relevance": 0.89,
      "preview": "문서 일부..."
    }
  ]
}
```

---

## Testing Workflows

### cURL 테스트 예시

```bash
# Learning Plan
curl -X POST http://localhost:5678/webhook/learning-plan \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Python 기초",
    "subject_category": "programming",
    "knowledge_level": "beginner",
    "learning_goal": "웹 개발",
    "time_available": "5-10",
    "learning_style": "visual"
  }'

# Quiz
curl -X POST http://localhost:5678/webhook/quiz \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "Python 함수",
    "difficulty": "intermediate",
    "num_questions": 5
  }'

# Tutor
curl -X POST http://localhost:5678/webhook/tutor \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Python에서 클래스란?",
    "topic": "Python OOP",
    "knowledge_level": "beginner"
  }'

# RAG Search (문서가 먼저 업로드되어 있어야 함)
curl -X POST http://localhost:5678/webhook/rag-search \
  -H "Content-Type: application/json" \
  -d '{
    "question": "문서에서 설명하는 주요 개념은?",
    "collection_name": "study_materials",
    "k": 4
  }'
```

### PowerShell 테스트

```powershell
# Learning Plan 테스트
$body = @{
    topic = "Python 기초"
    subject_category = "programming"
    knowledge_level = "beginner"
    learning_goal = "웹 개발"
    time_available = "5-10"
    learning_style = "visual"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5678/webhook/learning-plan" `
    -Method POST `
    -ContentType "application/json" `
    -Body $body
```

---

## Credential 설정 가이드

### OpenAI API Credential

1. n8n UI → Settings → Credentials
2. Add Credential → OpenAI API
3. 설정:
   - **Name:** `OpenAI API` (정확히 이 이름 사용)
   - **API Key:** OpenAI API 키 입력

### 워크플로우에서 Credential 연결

워크플로우 Import 후 각 OpenAI 노드에서:
1. 노드 더블클릭
2. Credentials 섹션에서 `OpenAI API` 선택
3. 저장

---

## Troubleshooting

### 워크플로우가 실행되지 않음

1. 워크플로우가 **Active** 상태인지 확인
2. Webhook URL이 올바른지 확인
3. n8n 로그 확인: `docker-compose logs n8n`

### Credential 오류

1. OpenAI API 키가 유효한지 확인
2. Credential 이름이 `OpenAI API`인지 확인
3. 각 노드에서 Credential이 연결되어 있는지 확인

### ChromaDB 연결 실패 (RAG)

1. ChromaDB 컨테이너 실행 확인: `docker-compose ps`
2. 네트워크 연결 확인: 두 컨테이너가 같은 네트워크에 있어야 함
3. ChromaDB URL이 `http://chromadb:8000`인지 확인

### 타임아웃 오류

1. LLM 응답 시간이 길 수 있음 (특히 GPT-4)
2. n8n 노드의 timeout 설정 확인 (기본 120초)
3. 더 빠른 모델 사용 고려 (gpt-4o-mini)

---

## 워크플로우 수정 가이드

### 모델 변경

각 OpenAI 노드에서:
1. 노드 더블클릭
2. Model 파라미터에서 변경:
   - `gpt-4o` (기본값, 고성능)
   - `gpt-4o-mini` (빠르고 저렴)
   - `gpt-4-turbo` (강력한 추론)

### 프롬프트 수정

1. 노드 더블클릭
2. Messages 섹션에서 system/user 프롬프트 수정
3. 변수 사용: `{{ $json.fieldName }}`

### 새 노드 추가

1. 캔버스에서 우클릭 → Add Node
2. 노드 연결
3. 파라미터 설정

---

## 백업 및 복구

### 워크플로우 백업

```bash
# n8n 컨테이너에서 워크플로우 내보내기
docker exec study-assistant-n8n n8n export:workflow --all --output=/home/node/workflows/backup/

# 로컬로 복사
docker cp study-assistant-n8n:/home/node/workflows/backup/ ./n8n/backup/
```

### 워크플로우 복구

1. n8n UI → Import from File
2. 백업 파일 선택
3. 활성화
