"""
인프라 테스트 스크립트
n8n 및 ChromaDB 서버 연결 상태를 확인합니다.
"""

import os
import sys
import time
from typing import Tuple

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import httpx


def test_n8n_connection(base_url: str = "http://localhost:5678") -> Tuple[bool, str]:
    """n8n 서버 연결 테스트"""
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.get(f"{base_url}/healthz")
            if response.status_code == 200:
                return True, "n8n 서버가 정상 동작 중입니다."
            else:
                return False, f"n8n 응답 코드: {response.status_code}"
    except httpx.ConnectError:
        return False, "n8n 서버에 연결할 수 없습니다. Docker가 실행 중인지 확인하세요."
    except Exception as e:
        return False, f"n8n 연결 오류: {str(e)}"


def test_chromadb_connection(host: str = "localhost", port: int = 8000) -> Tuple[bool, str]:
    """ChromaDB 서버 연결 테스트"""
    try:
        with httpx.Client(timeout=5.0) as client:
            response = client.get(f"http://{host}:{port}/api/v1/heartbeat")
            if response.status_code == 200:
                return True, "ChromaDB 서버가 정상 동작 중입니다."
            else:
                return False, f"ChromaDB 응답 코드: {response.status_code}"
    except httpx.ConnectError:
        return False, "ChromaDB 서버에 연결할 수 없습니다. Docker가 실행 중인지 확인하세요."
    except Exception as e:
        return False, f"ChromaDB 연결 오류: {str(e)}"


def test_n8n_webhook(base_url: str = "http://localhost:5678") -> Tuple[bool, str]:
    """n8n 웹훅 테스트 (워크플로우가 설정되어 있어야 함)"""
    try:
        with httpx.Client(timeout=10.0) as client:
            # 간단한 테스트 요청 (워크플로우가 없으면 404 반환)
            response = client.post(
                f"{base_url}/webhook/test",
                json={"test": True}
            )
            if response.status_code == 404:
                return True, "n8n 웹훅 엔드포인트 접근 가능 (워크플로우 설정 필요)"
            elif response.status_code == 200:
                return True, "n8n 테스트 웹훅 정상 동작"
            else:
                return True, f"n8n 웹훅 응답: {response.status_code}"
    except httpx.ConnectError:
        return False, "n8n 웹훅에 연결할 수 없습니다."
    except Exception as e:
        return False, f"n8n 웹훅 오류: {str(e)}"


def test_chromadb_operations(host: str = "localhost", port: int = 8000) -> Tuple[bool, str]:
    """ChromaDB 기본 작업 테스트"""
    try:
        import chromadb
        from chromadb.config import Settings

        client = chromadb.HttpClient(
            host=host,
            port=port,
            settings=Settings(anonymized_telemetry=False)
        )

        # 테스트 컬렉션 생성
        test_collection = client.get_or_create_collection(
            name="infrastructure_test",
            metadata={"hnsw:space": "cosine"}
        )

        # 테스트 데이터 추가
        test_collection.add(
            ids=["test_1"],
            documents=["This is a test document for infrastructure verification."],
            metadatas=[{"source": "test"}]
        )

        # 검색 테스트
        results = test_collection.query(
            query_texts=["test document"],
            n_results=1
        )

        # 테스트 컬렉션 삭제
        client.delete_collection("infrastructure_test")

        if results and results["documents"]:
            return True, "ChromaDB CRUD 작업이 정상 동작합니다."
        else:
            return False, "ChromaDB 검색 결과가 없습니다."

    except ImportError:
        return False, "chromadb 패키지가 설치되지 않았습니다. pip install chromadb"
    except Exception as e:
        return False, f"ChromaDB 작업 오류: {str(e)}"


def test_openai_api() -> Tuple[bool, str]:
    """OpenAI API 키 유효성 테스트"""
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key or api_key == "your_openai_api_key_here":
        return False, "OPENAI_API_KEY가 설정되지 않았습니다."

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(
                "https://api.openai.com/v1/models",
                headers={"Authorization": f"Bearer {api_key}"}
            )
            if response.status_code == 200:
                return True, "OpenAI API 키가 유효합니다."
            elif response.status_code == 401:
                return False, "OpenAI API 키가 유효하지 않습니다."
            else:
                return False, f"OpenAI API 응답: {response.status_code}"
    except Exception as e:
        return False, f"OpenAI API 테스트 오류: {str(e)}"


def run_all_tests():
    """모든 인프라 테스트 실행"""
    print("=" * 60)
    print("Multi-Agent Study Assistant - Infrastructure Test")
    print("=" * 60)
    print()

    tests = [
        ("n8n Server Connection", lambda: test_n8n_connection()),
        ("n8n Webhook Endpoint", lambda: test_n8n_webhook()),
        ("ChromaDB Server Connection", lambda: test_chromadb_connection()),
        ("ChromaDB CRUD Operations", lambda: test_chromadb_operations()),
        ("OpenAI API Key", lambda: test_openai_api()),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"Testing: {test_name}...", end=" ")
        success, message = test_func()
        status = "PASS" if success else "FAIL"
        results.append((test_name, success, message))
        print(f"[{status}]")
        print(f"  -> {message}")
        print()

    # 요약
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    passed = sum(1 for _, success, _ in results if success)
    total = len(results)
    print(f"Passed: {passed}/{total}")

    if passed < total:
        print("\nFailed tests:")
        for name, success, message in results:
            if not success:
                print(f"  - {name}: {message}")

    return passed == total


if __name__ == "__main__":
    # .env 파일 로드
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        print("Note: python-dotenv not installed, using system environment variables")

    success = run_all_tests()
    sys.exit(0 if success else 1)
