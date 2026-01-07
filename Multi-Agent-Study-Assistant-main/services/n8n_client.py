"""
n8n 워크플로우 연동 클라이언트
Streamlit과 n8n 워크플로우 간 통신을 담당
"""

import os
import asyncio
from typing import Optional, Dict, Any, Callable
from dataclasses import dataclass
import httpx


@dataclass
class N8nConfig:
    """n8n 연결 설정"""
    base_url: str = None
    timeout: float = 120.0  # LLM 응답 대기를 위한 긴 타임아웃

    def __post_init__(self):
        if self.base_url is None:
            self.base_url = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678")


class N8nClient:
    """n8n 워크플로우 호출 클라이언트"""

    def __init__(self, config: Optional[N8nConfig] = None):
        self.config = config or N8nConfig()
        self._async_client = None

    def _get_async_client(self) -> httpx.AsyncClient:
        """비동기 HTTP 클라이언트 (lazy initialization)"""
        if self._async_client is None:
            self._async_client = httpx.AsyncClient(timeout=self.config.timeout)
        return self._async_client

    async def call_workflow_async(
        self,
        workflow_path: str,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        n8n 워크플로우 웹훅 비동기 호출

        Args:
            workflow_path: 워크플로우 웹훅 경로 (예: 'learning-plan')
            payload: 워크플로우에 전달할 데이터

        Returns:
            워크플로우 실행 결과
        """
        url = f"{self.config.base_url}/webhook/{workflow_path}"
        client = self._get_async_client()

        try:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException:
            return {
                "error": "워크플로우 실행 시간 초과",
                "status": "timeout",
                "workflow": workflow_path
            }
        except httpx.HTTPStatusError as e:
            return {
                "error": f"HTTP 오류: {e.response.status_code}",
                "status": "error",
                "workflow": workflow_path,
                "details": str(e)
            }
        except httpx.ConnectError:
            return {
                "error": "n8n 서버에 연결할 수 없습니다",
                "status": "connection_error",
                "workflow": workflow_path
            }
        except Exception as e:
            return {
                "error": str(e),
                "status": "error",
                "workflow": workflow_path
            }

    def call_workflow(
        self,
        workflow_path: str,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        n8n 워크플로우 웹훅 동기 호출 (Streamlit 호환)

        Args:
            workflow_path: 워크플로우 웹훅 경로
            payload: 워크플로우에 전달할 데이터

        Returns:
            워크플로우 실행 결과
        """
        # 이미 실행 중인 이벤트 루프가 있는지 확인 (Streamlit 환경)
        try:
            loop = asyncio.get_running_loop()
            # 이벤트 루프가 실행 중이면 동기 HTTP 클라이언트 사용
            return self._sync_call_workflow(workflow_path, payload)
        except RuntimeError:
            # 이벤트 루프가 없으면 새로 생성
            return asyncio.run(self.call_workflow_async(workflow_path, payload))

    def _sync_call_workflow(
        self,
        workflow_path: str,
        payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """동기 HTTP 호출 (이벤트 루프가 이미 실행 중일 때)"""
        url = f"{self.config.base_url}/webhook/{workflow_path}"

        try:
            with httpx.Client(timeout=self.config.timeout) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException:
            return {
                "error": "워크플로우 실행 시간 초과",
                "status": "timeout",
                "workflow": workflow_path
            }
        except httpx.HTTPStatusError as e:
            return {
                "error": f"HTTP 오류: {e.response.status_code}",
                "status": "error",
                "workflow": workflow_path
            }
        except httpx.ConnectError:
            return {
                "error": "n8n 서버에 연결할 수 없습니다",
                "status": "connection_error",
                "workflow": workflow_path
            }
        except Exception as e:
            return {"error": str(e), "status": "error", "workflow": workflow_path}

    # ========================================
    # 학습 도우미 전용 메서드들
    # ========================================

    def generate_learning_plan(
        self,
        topic: str,
        subject_category: str,
        knowledge_level: str,
        learning_goal: str,
        time_available: str,
        learning_style: str,
        model_name: str = "gpt-4o",
        provider: str = "openai"
    ) -> Dict[str, Any]:
        """
        학습 계획 생성 워크플로우 호출

        Returns:
            {
                "analysis": "학생 분석 결과",
                "roadmap": "학습 로드맵",
                "resources": "추천 학습 자료"
            }
        """
        payload = {
            "topic": topic,
            "subject_category": subject_category,
            "knowledge_level": knowledge_level,
            "learning_goal": learning_goal,
            "time_available": time_available,
            "learning_style": learning_style,
            "model": model_name,
            "provider": provider
        }
        return self.call_workflow("learning-plan", payload)

    def generate_quiz(
        self,
        topic: str,
        difficulty: str,
        focus_areas: str,
        num_questions: int,
        knowledge_level: str,
        model_name: str = "gpt-4o"
    ) -> Dict[str, Any]:
        """
        퀴즈 생성 워크플로우 호출

        Returns:
            {
                "quiz": "생성된 퀴즈 내용"
            }
        """
        payload = {
            "topic": topic,
            "difficulty": difficulty,
            "focus_areas": focus_areas,
            "num_questions": num_questions,
            "knowledge_level": knowledge_level,
            "model": model_name
        }
        return self.call_workflow("quiz", payload)

    def get_tutoring(
        self,
        question: str,
        topic: str,
        context: Optional[str] = None,
        knowledge_level: str = "intermediate",
        model_name: str = "gpt-4o"
    ) -> Dict[str, Any]:
        """
        튜터링 응답 워크플로우 호출

        Returns:
            {
                "response": "튜터 응답"
            }
        """
        payload = {
            "question": question,
            "topic": topic,
            "context": context or "",
            "knowledge_level": knowledge_level,
            "model": model_name
        }
        return self.call_workflow("tutor", payload)

    def search_documents(
        self,
        question: str,
        collection_name: str = "study_materials",
        k: int = 4,
        model_name: str = "gpt-4o"
    ) -> Dict[str, Any]:
        """
        RAG 문서 검색 워크플로우 호출

        Returns:
            {
                "response": "문서 기반 답변",
                "sources": [관련 문서 청크들]
            }
        """
        payload = {
            "question": question,
            "collection_name": collection_name,
            "k": k,
            "model": model_name
        }
        return self.call_workflow("rag-search", payload)

    def embed_document(
        self,
        file_content: bytes,
        file_name: str,
        file_type: str = "txt",
        collection_name: str = "study_materials",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> Dict[str, Any]:
        """
        문서 임베딩 워크플로우 호출

        Args:
            file_content: 파일 내용 (bytes)
            file_name: 파일명
            file_type: 파일 타입 ('pdf' 또는 'txt')
            collection_name: ChromaDB 컬렉션 이름
            chunk_size: 청크 크기
            chunk_overlap: 청크 오버랩

        Returns:
            {
                "success": True,
                "file_name": "문서명",
                "chunks_added": 청크 수
            }
        """
        import base64

        # bytes를 base64로 인코딩
        file_content_b64 = base64.b64encode(file_content).decode('utf-8')

        payload = {
            "file_content": file_content_b64,
            "file_name": file_name,
            "file_type": file_type,
            "collection_name": collection_name,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap
        }
        return self.call_workflow("document-embed", payload)

    def check_health(self) -> bool:
        """n8n 서버 상태 확인"""
        try:
            with httpx.Client(timeout=5.0) as client:
                response = client.get(f"{self.config.base_url}/healthz")
                return response.status_code == 200
        except Exception:
            return False

    async def close(self):
        """클라이언트 연결 종료"""
        if self._async_client is not None:
            await self._async_client.aclose()
            self._async_client = None


# ========================================
# 싱글톤 인스턴스 관리
# ========================================
_client_instance: Optional[N8nClient] = None


def get_n8n_client(config: Optional[N8nConfig] = None) -> N8nClient:
    """
    n8n 클라이언트 싱글톤 반환

    Args:
        config: 선택적 설정 (첫 호출 시에만 적용)

    Returns:
        N8nClient 인스턴스
    """
    global _client_instance
    if _client_instance is None:
        _client_instance = N8nClient(config)
    return _client_instance


def reset_n8n_client():
    """n8n 클라이언트 인스턴스 초기화 (테스트용)"""
    global _client_instance
    _client_instance = None
