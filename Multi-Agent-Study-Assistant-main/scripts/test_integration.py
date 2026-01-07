"""
통합 테스트 스크립트
n8n 워크플로우와 Streamlit 연동 테스트
"""

import os
import sys
import time
from typing import Tuple, Dict, Any

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx


def print_header(message: str):
    """헤더 출력"""
    print("\n" + "=" * 60)
    print(f" {message}")
    print("=" * 60)


def print_result(name: str, success: bool, message: str):
    """결과 출력"""
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"\n{status} - {name}")
    print(f"   → {message}")


def test_n8n_health() -> Tuple[bool, str]:
    """n8n 서버 상태 확인"""
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.get("http://localhost:5678/healthz")
            if response.status_code == 200:
                return True, "n8n 서버가 정상 동작 중입니다"
            return False, f"n8n 응답 코드: {response.status_code}"
    except httpx.ConnectError:
        return False, "n8n 서버에 연결할 수 없습니다"
    except Exception as e:
        return False, f"n8n 연결 오류: {e}"


def test_chromadb_health() -> Tuple[bool, str]:
    """ChromaDB 서버 상태 확인"""
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.get("http://localhost:8000/api/v1/heartbeat")
            if response.status_code == 200:
                return True, "ChromaDB 서버가 정상 동작 중입니다"
            return False, f"ChromaDB 응답 코드: {response.status_code}"
    except httpx.ConnectError:
        return False, "ChromaDB 서버에 연결할 수 없습니다"
    except Exception as e:
        return False, f"ChromaDB 연결 오류: {e}"


def test_learning_plan_workflow() -> Tuple[bool, str]:
    """학습 계획 생성 워크플로우 테스트"""
    try:
        payload = {
            "topic": "Python 기초",
            "subject_category": "programming",
            "knowledge_level": "beginner",
            "learning_goal": "웹 개발을 위한 Python 기초 학습",
            "time_available": "5-10",
            "learning_style": "visual"
        }

        with httpx.Client(timeout=120.0) as client:
            print("   → 학습 계획 생성 요청 중 (최대 2분 소요)...")
            response = client.post(
                "http://localhost:5678/webhook/learning-plan",
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("success") or "analysis" in data:
                    has_analysis = "analysis" in data and len(str(data["analysis"])) > 50
                    has_roadmap = "roadmap" in data and len(str(data["roadmap"])) > 50
                    has_resources = "resources" in data and len(str(data["resources"])) > 50

                    if has_analysis and has_roadmap:
                        return True, f"학습 계획 생성 성공 (분석: {has_analysis}, 로드맵: {has_roadmap}, 리소스: {has_resources})"
                    return False, "응답에 필요한 데이터가 부족합니다"
                return False, f"워크플로우 응답 오류: {data.get('error', 'Unknown')}"
            elif response.status_code == 404:
                return False, "워크플로우가 활성화되지 않았습니다. n8n에서 워크플로우를 import하고 활성화하세요."
            return False, f"HTTP 오류: {response.status_code}"
    except httpx.TimeoutException:
        return False, "워크플로우 실행 타임아웃 (2분 초과)"
    except Exception as e:
        return False, f"워크플로우 테스트 오류: {e}"


def test_quiz_workflow() -> Tuple[bool, str]:
    """퀴즈 생성 워크플로우 테스트"""
    try:
        payload = {
            "topic": "Python 변수와 자료형",
            "difficulty": "beginner",
            "focus_areas": "변수 선언, 기본 자료형",
            "num_questions": 3,
            "knowledge_level": "beginner"
        }

        with httpx.Client(timeout=60.0) as client:
            print("   → 퀴즈 생성 요청 중...")
            response = client.post(
                "http://localhost:5678/webhook/quiz",
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("success") or "quiz" in data:
                    quiz_content = str(data.get("quiz", ""))
                    if len(quiz_content) > 100:
                        return True, f"퀴즈 생성 성공 ({len(quiz_content)} 글자)"
                    return False, "퀴즈 내용이 너무 짧습니다"
                return False, f"퀴즈 생성 오류: {data.get('error', 'Unknown')}"
            elif response.status_code == 404:
                return False, "퀴즈 워크플로우가 활성화되지 않았습니다"
            return False, f"HTTP 오류: {response.status_code}"
    except httpx.TimeoutException:
        return False, "퀴즈 생성 타임아웃"
    except Exception as e:
        return False, f"퀴즈 테스트 오류: {e}"


def test_tutor_workflow() -> Tuple[bool, str]:
    """튜터링 워크플로우 테스트"""
    try:
        payload = {
            "question": "Python에서 리스트와 튜플의 차이점은 무엇인가요?",
            "topic": "Python 자료구조",
            "context": "",
            "knowledge_level": "beginner"
        }

        with httpx.Client(timeout=60.0) as client:
            print("   → 튜터링 요청 중...")
            response = client.post(
                "http://localhost:5678/webhook/tutor",
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                if data.get("success") or "response" in data:
                    response_content = str(data.get("response", ""))
                    if len(response_content) > 100:
                        return True, f"튜터링 응답 성공 ({len(response_content)} 글자)"
                    return False, "튜터링 응답이 너무 짧습니다"
                return False, f"튜터링 오류: {data.get('error', 'Unknown')}"
            elif response.status_code == 404:
                return False, "튜터 워크플로우가 활성화되지 않았습니다"
            return False, f"HTTP 오류: {response.status_code}"
    except httpx.TimeoutException:
        return False, "튜터링 타임아웃"
    except Exception as e:
        return False, f"튜터링 테스트 오류: {e}"


def test_n8n_client_module() -> Tuple[bool, str]:
    """n8n 클라이언트 모듈 테스트"""
    try:
        from services.n8n_client import get_n8n_client, N8nConfig

        config = N8nConfig(base_url="http://localhost:5678")
        client = get_n8n_client(config)

        if client.check_health():
            return True, "n8n 클라이언트 모듈 정상 동작"
        return False, "n8n 클라이언트가 서버에 연결할 수 없습니다"
    except ImportError as e:
        return False, f"모듈 import 오류: {e}"
    except Exception as e:
        return False, f"클라이언트 테스트 오류: {e}"


def test_chroma_client_module() -> Tuple[bool, str]:
    """ChromaDB 클라이언트 모듈 테스트"""
    try:
        from services.chroma_client import get_chroma_client

        client = get_chroma_client("test_collection")

        if client.check_health():
            # 테스트 데이터 추가
            # (실제 임베딩은 OpenAI API 필요)
            return True, "ChromaDB 클라이언트 모듈 정상 동작"
        return False, "ChromaDB 클라이언트가 서버에 연결할 수 없습니다"
    except ImportError as e:
        return False, f"모듈 import 오류: {e}"
    except Exception as e:
        return False, f"클라이언트 테스트 오류: {e}"


def test_agent_handler_hybrid() -> Tuple[bool, str]:
    """AgentHandler 하이브리드 모드 테스트"""
    try:
        # 환경변수 설정
        os.environ["EXECUTION_MODE"] = "n8n"

        # 모듈 다시 로드
        import importlib
        import agent_handler
        importlib.reload(agent_handler)

        if agent_handler.EXECUTION_MODE == "n8n":
            return True, "AgentHandler가 n8n 모드로 설정됨"
        return False, f"예상 모드: n8n, 실제 모드: {agent_handler.EXECUTION_MODE}"
    except Exception as e:
        return False, f"AgentHandler 테스트 오류: {e}"
    finally:
        # 원래 상태로 복원
        os.environ["EXECUTION_MODE"] = "local"


def run_all_tests():
    """모든 통합 테스트 실행"""
    print_header("Multi-Agent Study Assistant - Integration Test")
    print(f"테스트 시간: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    results = []

    # 1. 인프라 테스트
    print_header("1. Infrastructure Tests")

    success, msg = test_n8n_health()
    print_result("n8n 서버 연결", success, msg)
    results.append(("n8n 서버", success))

    success, msg = test_chromadb_health()
    print_result("ChromaDB 서버 연결", success, msg)
    results.append(("ChromaDB 서버", success))

    # 인프라가 없으면 워크플로우 테스트 스킵
    if not all(r[1] for r in results):
        print("\n⚠️ 인프라 테스트 실패로 워크플로우 테스트를 건너뜁니다.")
        print("Docker Compose를 실행하세요: docker-compose up -d")
    else:
        # 2. 모듈 테스트
        print_header("2. Module Tests")

        success, msg = test_n8n_client_module()
        print_result("n8n 클라이언트 모듈", success, msg)
        results.append(("n8n 클라이언트", success))

        success, msg = test_chroma_client_module()
        print_result("ChromaDB 클라이언트 모듈", success, msg)
        results.append(("ChromaDB 클라이언트", success))

        success, msg = test_agent_handler_hybrid()
        print_result("AgentHandler 하이브리드 모드", success, msg)
        results.append(("AgentHandler", success))

        # 3. 워크플로우 테스트
        print_header("3. Workflow Tests")
        print("⚠️ 워크플로우 테스트는 n8n에서 워크플로우를 import하고 활성화해야 합니다.")
        print("   워크플로우 파일: n8n/workflows/*.json")

        proceed = input("\n워크플로우 테스트를 실행하시겠습니까? (y/N): ").strip().lower()

        if proceed == 'y':
            success, msg = test_tutor_workflow()
            print_result("튜터링 워크플로우", success, msg)
            results.append(("튜터링 워크플로우", success))

            success, msg = test_quiz_workflow()
            print_result("퀴즈 생성 워크플로우", success, msg)
            results.append(("퀴즈 워크플로우", success))

            success, msg = test_learning_plan_workflow()
            print_result("학습 계획 워크플로우", success, msg)
            results.append(("학습 계획 워크플로우", success))
        else:
            print("\n워크플로우 테스트를 건너뜁니다.")

    # 요약
    print_header("Test Summary")
    passed = sum(1 for _, s in results if s)
    total = len(results)
    print(f"통과: {passed}/{total}")

    if passed < total:
        print("\n실패한 테스트:")
        for name, success in results:
            if not success:
                print(f"  ❌ {name}")

    return passed == total


if __name__ == "__main__":
    # .env 파일 로드
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("Note: python-dotenv not installed")

    success = run_all_tests()
    sys.exit(0 if success else 1)
