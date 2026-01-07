"""
Study Assistant Handler - n8n 전용 버전
모든 비즈니스 로직은 n8n 워크플로우에서 처리
"""

import streamlit as st
from typing import Optional, Dict, Any
from services.n8n_client import get_n8n_client


class StudyAssistantHandler:
    """
    학습 도우미 핸들러 - n8n 워크플로우 전용
    모든 AI 처리는 n8n 워크플로우를 통해 실행
    """

    def __init__(self, topic: str, subject_category: str, knowledge_level: str,
                 learning_goal: str, time_available: str, learning_style: str,
                 model_name: str = "gpt-4o"):
        """
        Initialize the study assistant handler.

        Args:
            topic: 학습 주제
            subject_category: 과목 카테고리
            knowledge_level: 학생 수준
            learning_goal: 학습 목표
            time_available: 주당 가용 시간
            learning_style: 학습 스타일
            model_name: 사용할 AI 모델
        """
        self.topic = topic
        self.subject_category = subject_category
        self.knowledge_level = knowledge_level
        self.learning_goal = learning_goal
        self.time_available = time_available
        self.learning_style = learning_style
        self.model_name = model_name
        self.n8n_client = get_n8n_client()

    def analyze_student(self) -> Dict[str, Any]:
        """학생 분석 및 학습 계획 생성"""
        results = {}

        with st.status("학습 분석 중...", expanded=True) as status:
            status.update(label="n8n 워크플로우 실행 중...", state="running")

            response = self.n8n_client.generate_learning_plan(
                topic=self.topic,
                subject_category=self.subject_category,
                knowledge_level=self.knowledge_level,
                learning_goal=self.learning_goal,
                time_available=self.time_available,
                learning_style=self.learning_style,
                model_name=self.model_name
            )

            if response.get("success") or "analysis" in response:
                results["analysis"] = response.get("analysis", "분석 결과 없음")
                st.session_state.student_analysis = results["analysis"]

                if "roadmap" in response:
                    st.session_state.learning_roadmap = response["roadmap"]
                if "resources" in response:
                    st.session_state.learning_resources = response["resources"]

                status.update(label="분석 완료!", state="complete")
            else:
                error_msg = response.get("error", "알 수 없는 오류")
                st.error(f"워크플로우 오류: {error_msg}")
                status.update(label="분석 실패", state="error")
                results["analysis"] = f"오류: {error_msg}"

        return results

    def create_roadmap(self, student_analysis: str) -> Dict[str, Any]:
        """학습 로드맵 생성 (analyze_student에서 이미 생성됨)"""
        if hasattr(st.session_state, 'learning_roadmap') and st.session_state.learning_roadmap:
            return {"roadmap": st.session_state.learning_roadmap}

        # 없으면 다시 요청
        response = self.analyze_student()
        return {"roadmap": st.session_state.get('learning_roadmap', '로드맵 없음')}

    def find_resources(self) -> Dict[str, Any]:
        """학습 자료 검색 (analyze_student에서 이미 생성됨)"""
        if hasattr(st.session_state, 'learning_resources') and st.session_state.learning_resources:
            return {"resources": st.session_state.learning_resources}

        # 없으면 다시 요청
        response = self.analyze_student()
        return {"resources": st.session_state.get('learning_resources', '리소스 없음')}

    def generate_quiz(self, difficulty_level: str = "intermediate",
                     focus_areas: str = "general", num_questions: int = 10) -> Dict[str, Any]:
        """퀴즈 생성"""
        response = self.n8n_client.generate_quiz(
            topic=self.topic,
            difficulty=difficulty_level,
            focus_areas=focus_areas,
            num_questions=num_questions,
            knowledge_level=self.knowledge_level,
            model_name=self.model_name
        )

        if response.get("success") or "quiz" in response:
            return {"quiz": response.get("quiz", "퀴즈 생성 실패")}
        else:
            return {"quiz": f"오류: {response.get('error', '알 수 없는 오류')}"}

    def get_tutoring(self, student_question: str, context: str = "") -> str:
        """튜터링 응답"""
        response = self.n8n_client.get_tutoring(
            question=student_question,
            topic=self.topic,
            context=context,
            knowledge_level=self.knowledge_level,
            model_name=self.model_name
        )

        if response.get("success") or "response" in response:
            return response.get("response", "응답 생성 실패")
        else:
            return f"오류: {response.get('error', '알 수 없는 오류')}"

    def add_document(self, file_content: bytes, file_name: str,
                    file_type: str = "txt", collection_name: str = "study_materials") -> Dict[str, Any]:
        """문서 추가 (n8n document-embed 워크플로우 호출)"""
        return self.n8n_client.embed_document(
            file_content=file_content,
            file_name=file_name,
            file_type=file_type,
            collection_name=collection_name
        )

    def query_documents(self, question: str, k: int = 4,
                       collection_name: str = "study_materials") -> Dict[str, Any]:
        """문서 기반 질문 응답 (RAG)"""
        response = self.n8n_client.search_documents(
            question=question,
            collection_name=collection_name,
            k=k,
            model_name=self.model_name
        )

        if response.get("success") or "response" in response:
            return {
                "response": response.get("response", "검색 결과 없음"),
                "sources": response.get("sources", [])
            }
        else:
            return {
                "response": f"오류: {response.get('error', '알 수 없는 오류')}",
                "sources": []
            }
