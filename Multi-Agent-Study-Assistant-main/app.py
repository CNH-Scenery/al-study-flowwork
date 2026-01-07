"""
Multi-Agent AI Study Assistant - Streamlit App
n8n 워크플로우 전용 버전
"""

import streamlit as st
from dotenv import load_dotenv
from agent_handler import StudyAssistantHandler
from config import (
    get_subject_categories, get_subject_display_name,
    get_learning_styles, get_learning_style_display_name,
    get_knowledge_levels, get_knowledge_level_display_name,
    SUBJECT_CATEGORIES, LEARNING_STYLES, KNOWLEDGE_LEVELS
)
import os
from styles import apply_custom_styles

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(page_title="AI Study Assistant", layout="wide", page_icon="📚")
apply_custom_styles()

st.markdown('<h1 class="gradient-text">📚 Multi-Agent AI Study Assistant</h1>', unsafe_allow_html=True)
st.markdown("### n8n 워크플로우 기반 맞춤형 학습 도우미")

# ========================================
# Sidebar configuration
# ========================================
with st.sidebar:
    st.header("⚙️ Configuration")

    st.success("🔄 **n8n 워크플로우 모드**")
    st.caption("모든 AI 처리가 n8n을 통해 실행됩니다")

    # n8n 연결 상태 확인
    try:
        from services.n8n_client import get_n8n_client
        n8n_client = get_n8n_client()
        if n8n_client.check_health():
            st.success("✅ n8n 서버 연결됨")
        else:
            st.warning("⚠️ n8n 서버 응답 없음")
    except Exception as e:
        st.error(f"❌ n8n 연결 실패: {e}")

    # 모델 정보
    selected_model = os.getenv("DEFAULT_MODEL", "gpt-4o")
    st.info(f"모델: {selected_model}")
    st.caption("모델 변경은 n8n Variables에서 설정")

    st.divider()

    st.subheader("📖 About")
    st.markdown("""
    이 AI Study Assistant는 다음 기능을 제공합니다:
    - **분석**: 학습 요구 분석
    - **로드맵**: 맞춤형 학습 경로 생성
    - **퀴즈**: 맞춤 퀴즈 생성
    - **튜터링**: RAG 기반 AI 튜터
    - **자료 검색**: 학습 자료 추천

    모든 처리는 n8n 워크플로우를 통해 실행됩니다.
    """)

# ========================================
# Initialize session state
# ========================================
if "step" not in st.session_state:
    st.session_state.step = 1
if "subject_category" not in st.session_state:
    st.session_state.subject_category = None
if "topic" not in st.session_state:
    st.session_state.topic = None
if "knowledge_level" not in st.session_state:
    st.session_state.knowledge_level = None
if "learning_goal" not in st.session_state:
    st.session_state.learning_goal = None
if "time_available" not in st.session_state:
    st.session_state.time_available = None
if "learning_style" not in st.session_state:
    st.session_state.learning_style = None
if "student_analysis" not in st.session_state:
    st.session_state.student_analysis = None
if "learning_roadmap" not in st.session_state:
    st.session_state.learning_roadmap = None
if "learning_resources" not in st.session_state:
    st.session_state.learning_resources = None
if "handler" not in st.session_state:
    st.session_state.handler = None
if "uploaded_files_count" not in st.session_state:
    st.session_state.uploaded_files_count = 0

# ========================================
# Step 1: Choose Subject Category
# ========================================
if st.session_state.step == 1:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Step 1: 과목 카테고리 선택")
    st.write("학습하고 싶은 분야를 선택해주세요.")
    st.markdown('</div>', unsafe_allow_html=True)

    categories = get_subject_categories()
    category_display = {
        "programming": "💻 프로그래밍",
        "mathematics": "🔢 수학",
        "science": "🔬 과학",
        "language": "🌍 언어",
        "business": "💼 비즈니스",
        "other": "📝 기타"
    }

    cols = st.columns(3)
    for i, category in enumerate(categories):
        with cols[i % 3]:
            display_name = category_display.get(category, get_subject_display_name(category))
            # Wrap buttons in a container for spacing if needed, but default cols work well with new styles
            if st.button(display_name, use_container_width=True, key=f"cat_{category}"):
                st.session_state.subject_category = category
                st.session_state.step = 2
                st.rerun()

# ========================================
# Step 2: Enter Topic and Learning Details
# ========================================
elif st.session_state.step == 2:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Step 2: 학습 목표 설정")
    st.subheader(f"카테고리: {get_subject_display_name(st.session_state.subject_category)}")

    # Show category info
    category_info = SUBJECT_CATEGORIES.get(st.session_state.subject_category, {})
    if category_info:
        with st.expander("ℹ️ 카테고리 정보"):
            topics = category_info.get('topics', [])
            if topics:
                st.write(f"**관련 주제:** {', '.join(topics)}")
            st.write(f"**일반적인 학습 기간:** {category_info.get('typical_duration', '상황에 따라 다름')}")
    st.markdown('</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 📝 기본 정보")
        topic = st.text_input(
            "학습하고 싶은 주제는?",
            placeholder="예: 데이터 분석을 위한 Python, 미적분, 영어 회화"
        )

        knowledge_levels = get_knowledge_levels()
        knowledge_level = st.selectbox(
            "현재 지식 수준은?",
            knowledge_levels,
            format_func=get_knowledge_level_display_name
        )

        # Show knowledge level info
        level_info = KNOWLEDGE_LEVELS.get(knowledge_level, {})
        if level_info:
            st.info(f"**{level_info.get('display_name')}:** {level_info.get('description', '')}")

    with col2:
        st.markdown("### 🎯 목표 및 환경")
        learning_goal = st.text_area(
            "달성하고 싶은 목표는?",
            placeholder="예: 포트폴리오 프로젝트 완성, 시험 합격, 취업 준비",
            height=100
        )

        time_available = st.selectbox(
            "주당 가용 시간은?",
            ["1-2시간", "3-5시간", "6-10시간", "10시간 이상", "풀타임 (30시간 이상)"]
        )

        learning_styles = get_learning_styles()
        learning_style = st.selectbox(
            "선호하는 학습 방식은?",
            learning_styles,
            format_func=get_learning_style_display_name
        )

        # Show learning style info
        style_info = LEARNING_STYLES.get(learning_style, {})
        if style_info:
            st.info(f"**{style_info.get('display_name')}:** {style_info.get('description', '')}")

    col_back, col_next = st.columns([1, 5])
    with col_back:
        if st.button("← 뒤로", type="secondary"):
            st.session_state.step = 1
            st.rerun()
    with col_next:
        if st.button("학습 계획 생성", type="primary",
                    disabled=not (topic and learning_goal)):
            st.session_state.topic = topic
            st.session_state.knowledge_level = knowledge_level
            st.session_state.learning_goal = learning_goal
            st.session_state.time_available = time_available
            st.session_state.learning_style = learning_style
            st.session_state.step = 3
            st.rerun()

# ========================================
# Step 3: Generate Analysis and Roadmap
# ========================================
elif st.session_state.step == 3:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("Step 3: 맞춤형 학습 계획 생성 중")
    st.subheader(f"주제: {st.session_state.topic}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.info("🔄 n8n 워크플로우를 통해 학습 계획을 생성합니다...")

    # Initialize handler
    if not st.session_state.handler:
        st.session_state.handler = StudyAssistantHandler(
            topic=st.session_state.topic,
            subject_category=st.session_state.subject_category,
            knowledge_level=st.session_state.knowledge_level,
            learning_goal=st.session_state.learning_goal,
            time_available=st.session_state.time_available,
            learning_style=st.session_state.learning_style,
            model_name=selected_model
        )

    # Analyze student (n8n에서 한번에 모든 것 생성)
    if not st.session_state.student_analysis:
        analysis_results = st.session_state.handler.analyze_student()

    # Create roadmap (n8n에서 이미 생성됨)
    if st.session_state.student_analysis and not st.session_state.learning_roadmap:
        roadmap_results = st.session_state.handler.create_roadmap(
            st.session_state.student_analysis
        )

    # Find resources (n8n에서 이미 생성됨)
    if st.session_state.learning_roadmap and not st.session_state.learning_resources:
        resource_results = st.session_state.handler.find_resources()

    # Move to dashboard when complete
    if (st.session_state.student_analysis and
        st.session_state.learning_roadmap and
        st.session_state.learning_resources):
        st.session_state.step = 4
        st.rerun()

# ========================================
# Step 4: Learning Dashboard
# ========================================
elif st.session_state.step == 4:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.header("🎯 학습 대시보드")
    st.caption("n8n 워크플로우 모드")
    st.markdown('</div>', unsafe_allow_html=True)

    # Create tabs for different features
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 학습 로드맵",
        "📚 학습 자료",
        "❓ 퀴즈 생성",
        "🤖 AI 튜터",
        "📄 문서 Q&A (RAG)"
    ])

    # Tab 1: Learning Roadmap
    with tab1:
        st.subheader("맞춤형 학습 로드맵")

        col1, col2 = st.columns([3, 1])
        with col1:
            st.info(f"**주제:** {st.session_state.topic} | **수준:** {get_knowledge_level_display_name(st.session_state.knowledge_level)}")
        with col2:
            if st.button("🔄 로드맵 재생성"):
                st.session_state.learning_roadmap = None
                roadmap_results = st.session_state.handler.create_roadmap(
                    st.session_state.student_analysis
                )
                st.rerun()

        st.markdown(st.session_state.learning_roadmap)

        with st.expander("📊 학생 분석 보기"):
            st.markdown(st.session_state.student_analysis)

        st.download_button(
            label="📥 로드맵 다운로드",
            data=f"# 학습 로드맵: {st.session_state.topic}\n\n{st.session_state.learning_roadmap}",
            file_name=f"roadmap_{st.session_state.topic.replace(' ', '_')}.md",
            mime="text/markdown"
        )

    # Tab 2: Resources
    with tab2:
        st.subheader("추천 학습 자료")

        if st.button("🔄 자료 다시 검색"):
            st.session_state.learning_resources = None
            resource_results = st.session_state.handler.find_resources()
            st.rerun()

        st.markdown(st.session_state.learning_resources)

        st.download_button(
            label="📥 자료 목록 다운로드",
            data=f"# 학습 자료: {st.session_state.topic}\n\n{st.session_state.learning_resources}",
            file_name=f"resources_{st.session_state.topic.replace(' ', '_')}.md",
            mime="text/markdown"
        )

    # Tab 3: Quiz Generator
    with tab3:
        st.subheader("연습 퀴즈 생성")

        col1, col2, col3 = st.columns(3)
        with col1:
            difficulty = st.selectbox(
                "난이도",
                ["beginner", "intermediate", "advanced"],
                index=1,
                format_func=lambda x: {"beginner": "쉬움", "intermediate": "보통", "advanced": "어려움"}[x]
            )
        with col2:
            num_questions = st.slider("문제 수", 5, 20, 10)
        with col3:
            focus_areas = st.text_input(
                "집중 영역 (선택)",
                placeholder="예: 반복문, 함수"
            )

        if st.button("🎲 퀴즈 생성", type="primary"):
            with st.spinner("퀴즈 생성 중..."):
                quiz_results = st.session_state.handler.generate_quiz(
                    difficulty_level=difficulty,
                    focus_areas=focus_areas if focus_areas else "general",
                    num_questions=num_questions
                )
                st.session_state.current_quiz = quiz_results["quiz"]

        if "current_quiz" in st.session_state and st.session_state.current_quiz:
            st.markdown(st.session_state.current_quiz)

            st.download_button(
                label="📥 퀴즈 다운로드",
                data=f"# 퀴즈: {st.session_state.topic}\n\n{st.session_state.current_quiz}",
                file_name=f"quiz_{st.session_state.topic.replace(' ', '_')}.md",
                mime="text/markdown"
            )

    # Tab 4: AI Tutor
    with tab4:
        st.subheader("AI 튜터에게 질문하기")
        st.write("맞춤형 설명과 도움을 받아보세요.")

        question = st.text_area(
            "무엇을 도와드릴까요?",
            placeholder="예: 재귀 함수를 예제와 함께 설명해주세요",
            height=100
        )

        context = st.text_input(
            "추가 맥락 (선택)",
            placeholder="예: 특정 문제를 풀고 있어요..."
        )

        if st.button("💬 튜터에게 질문", type="primary", disabled=not question):
            with st.spinner("생각 중..."):
                response = st.session_state.handler.get_tutoring(question, context)
                st.session_state.tutor_response = response

        if "tutor_response" in st.session_state and st.session_state.tutor_response:
            st.markdown("### 🤖 튜터 응답:")
            st.markdown(st.session_state.tutor_response)

    # Tab 5: Document Q&A (RAG)
    with tab5:
        st.subheader("학습 자료 업로드 & 질문")
        st.write("PDF나 텍스트 파일을 업로드하고 RAG 기술로 질문해보세요.")
        st.info("📡 문서가 ChromaDB에 저장되어 검색됩니다")

        # File upload section
        uploaded_files = st.file_uploader(
            "학습 자료 업로드 (PDF 또는 TXT)",
            type=["pdf", "txt"],
            accept_multiple_files=True
        )

        # Process uploaded files
        if uploaded_files:
            for uploaded_file in uploaded_files:
                # 파일 내용을 bytes로 읽기
                file_content = uploaded_file.read()
                file_type = "pdf" if uploaded_file.name.endswith(".pdf") else "txt"

                with st.spinner(f"'{uploaded_file.name}' 처리 중..."):
                    result = st.session_state.handler.add_document(
                        file_content=file_content,
                        file_name=uploaded_file.name,
                        file_type=file_type
                    )

                if result.get("success"):
                    st.success(f"✅ 업로드 완료: {uploaded_file.name} ({result.get('chunks_added', 0)} 청크)")
                    st.session_state.uploaded_files_count += 1
                else:
                    st.error(f"❌ 업로드 실패: {uploaded_file.name} - {result.get('error', '알 수 없는 오류')}")

        st.divider()

        # Question answering section
        if st.session_state.uploaded_files_count > 0:
            st.markdown("### 💡 문서에 대해 질문하기")
            st.caption(f"업로드된 파일: {st.session_state.uploaded_files_count}개")

            doc_question = st.text_area(
                "무엇을 알고 싶으세요?",
                placeholder="예: 3장의 핵심 개념은 무엇인가요?",
                height=100,
                key="doc_question"
            )

            if st.button("🔍 문서 검색", type="primary", disabled=not doc_question):
                with st.spinner("문서 검색 중..."):
                    result = st.session_state.handler.query_documents(doc_question)
                    st.session_state.rag_answer = result.get("response", "검색 결과 없음")
                    st.session_state.rag_sources = result.get("sources", [])

            if "rag_answer" in st.session_state and st.session_state.rag_answer:
                st.markdown("### 📖 문서 기반 답변:")
                st.markdown(st.session_state.rag_answer)

                if st.session_state.get("rag_sources"):
                    with st.expander("📚 참조 소스"):
                        for source in st.session_state.rag_sources:
                            st.write(f"- {source.get('file_name', 'Unknown')} (관련도: {source.get('score', 0):.1%})")
        else:
            st.info("📤 위에 문서를 업로드하면 질문할 수 있습니다!")

    # Bottom navigation
    st.divider()
    if st.button("🏠 새 학습 계획 시작"):
        # Clear session state
        keys_to_clear = [k for k in st.session_state.keys() if k != "step"]
        for key in keys_to_clear:
            del st.session_state[key]
        st.session_state.step = 1
        st.rerun()

if __name__ == "__main__":
    pass
