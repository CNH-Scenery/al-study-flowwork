"""
n8n 워크플로우 자동 설정 스크립트
워크플로우 import 및 OpenAI Credential 설정을 자동화합니다.
"""

import os
import sys
import json
import time
from pathlib import Path

# 프로젝트 루트
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import httpx
from dotenv import load_dotenv

load_dotenv(PROJECT_ROOT / ".env")

# n8n 설정
N8N_BASE_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678")
N8N_USER = os.getenv("N8N_USER", "admin")
N8N_PASSWORD = os.getenv("N8N_PASSWORD", "changeme")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# 워크플로우 파일들
WORKFLOW_DIR = PROJECT_ROOT / "n8n" / "workflows"
WORKFLOW_FILES = [
    "learning_plan.json",
    "quiz_generator.json",
    "tutor.json",
    "rag_search.json"
]


def print_header(message: str):
    print("\n" + "=" * 60)
    print(f" {message}")
    print("=" * 60 + "\n")


def print_step(step: str, message: str):
    print(f"[{step}] {message}")


def print_success(message: str):
    print(f"  ✓ {message}")


def print_error(message: str):
    print(f"  ✗ {message}")


def print_warning(message: str):
    print(f"  ⚠ {message}")


def wait_for_n8n(max_retries: int = 30) -> bool:
    """n8n 서버가 준비될 때까지 대기"""
    print_step("1", "n8n 서버 연결 대기 중...")

    for i in range(max_retries):
        try:
            with httpx.Client(timeout=5.0) as client:
                response = client.get(f"{N8N_BASE_URL}/healthz")
                if response.status_code == 200:
                    print_success("n8n 서버 연결 성공")
                    return True
        except Exception:
            pass

        print(f"    대기 중... ({i + 1}/{max_retries})")
        time.sleep(2)

    print_error("n8n 서버 연결 실패")
    return False


def get_n8n_session() -> httpx.Client:
    """n8n 인증된 세션 생성"""
    client = httpx.Client(
        base_url=N8N_BASE_URL,
        timeout=30.0,
        auth=(N8N_USER, N8N_PASSWORD)
    )
    return client


def check_existing_workflows(client: httpx.Client) -> dict:
    """기존 워크플로우 확인"""
    try:
        response = client.get("/api/v1/workflows")
        if response.status_code == 200:
            workflows = response.json().get("data", [])
            return {w.get("name"): w.get("id") for w in workflows}
        return {}
    except Exception as e:
        print_warning(f"워크플로우 목록 조회 실패: {e}")
        return {}


def import_workflow(client: httpx.Client, workflow_file: Path, existing: dict) -> bool:
    """워크플로우 import"""
    try:
        with open(workflow_file, "r", encoding="utf-8") as f:
            workflow_data = json.load(f)

        workflow_name = workflow_data.get("name", workflow_file.stem)

        # 이미 존재하는 워크플로우인지 확인
        if workflow_name in existing:
            print_warning(f"{workflow_name} - 이미 존재함 (건너뜀)")
            return True

        # 워크플로우 생성
        response = client.post(
            "/api/v1/workflows",
            json=workflow_data
        )

        if response.status_code in [200, 201]:
            workflow_id = response.json().get("id")
            print_success(f"{workflow_name} - Import 성공 (ID: {workflow_id})")

            # 워크플로우 활성화
            activate_response = client.patch(
                f"/api/v1/workflows/{workflow_id}",
                json={"active": True}
            )

            if activate_response.status_code == 200:
                print_success(f"  → 활성화 완료")
            else:
                print_warning(f"  → 활성화 실패 (수동으로 활성화하세요)")

            return True
        else:
            print_error(f"{workflow_name} - Import 실패: {response.status_code}")
            print_error(f"  응답: {response.text[:200]}")
            return False

    except Exception as e:
        print_error(f"워크플로우 import 오류: {e}")
        return False


def setup_openai_credential(client: httpx.Client) -> bool:
    """OpenAI Credential 설정"""
    if not OPENAI_API_KEY or OPENAI_API_KEY == "your_openai_api_key_here":
        print_warning("OPENAI_API_KEY가 설정되지 않았습니다.")
        print_warning("n8n UI에서 수동으로 Credential을 설정하세요.")
        return False

    try:
        # 기존 Credential 확인
        response = client.get("/api/v1/credentials")
        if response.status_code == 200:
            credentials = response.json().get("data", [])
            for cred in credentials:
                if cred.get("name") == "OpenAI API":
                    print_warning("OpenAI API Credential이 이미 존재합니다.")
                    return True

        # Credential 생성
        credential_data = {
            "name": "OpenAI API",
            "type": "openAiApi",
            "data": {
                "apiKey": OPENAI_API_KEY
            }
        }

        response = client.post(
            "/api/v1/credentials",
            json=credential_data
        )

        if response.status_code in [200, 201]:
            print_success("OpenAI API Credential 생성 완료")
            return True
        else:
            print_error(f"Credential 생성 실패: {response.status_code}")
            print_warning("n8n UI에서 수동으로 Credential을 설정하세요.")
            return False

    except Exception as e:
        print_error(f"Credential 설정 오류: {e}")
        return False


def main():
    print_header("n8n 워크플로우 자동 설정")

    # n8n 서버 대기
    if not wait_for_n8n():
        print("\nn8n 서버가 실행 중인지 확인하세요.")
        print("Docker Compose 실행: docker-compose up -d n8n")
        sys.exit(1)

    # 세션 생성
    print_step("2", "n8n 인증 중...")
    try:
        client = get_n8n_session()
        # 인증 테스트
        test_response = client.get("/api/v1/workflows")
        if test_response.status_code == 401:
            print_error("n8n 인증 실패 - 사용자명/비밀번호를 확인하세요")
            print_warning(f"현재 설정: {N8N_USER} / {N8N_PASSWORD}")
            sys.exit(1)
        print_success("인증 성공")
    except Exception as e:
        print_error(f"인증 오류: {e}")
        sys.exit(1)

    # OpenAI Credential 설정
    print_step("3", "OpenAI Credential 설정 중...")
    setup_openai_credential(client)

    # 기존 워크플로우 확인
    print_step("4", "워크플로우 Import 중...")
    existing_workflows = check_existing_workflows(client)

    # 워크플로우 Import
    success_count = 0
    for workflow_file in WORKFLOW_FILES:
        file_path = WORKFLOW_DIR / workflow_file
        if file_path.exists():
            if import_workflow(client, file_path, existing_workflows):
                success_count += 1
        else:
            print_warning(f"{workflow_file} - 파일 없음")

    # 결과 요약
    print_header("설정 완료")
    print(f"Import된 워크플로우: {success_count}/{len(WORKFLOW_FILES)}")
    print("")
    print("다음 단계:")
    print("1. n8n UI 접속: http://localhost:5678")
    print("2. 각 워크플로우가 Active 상태인지 확인")
    print("3. OpenAI Credential이 각 노드에 연결되어 있는지 확인")
    print("")
    print("Streamlit 앱 실행:")
    print("  python -m streamlit run app.py")

    client.close()


if __name__ == "__main__":
    main()
