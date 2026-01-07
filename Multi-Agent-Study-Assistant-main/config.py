"""
UI 설정 - Streamlit UI에서 사용하는 옵션들
프롬프트 및 비즈니스 로직은 n8n Variables에서 관리
"""

from typing import Dict, List


# 과목 카테고리
SUBJECT_CATEGORIES: Dict[str, Dict] = {
    "programming": {
        "display_name": "프로그래밍",
        "topics": ["Python", "JavaScript", "Java", "C++", "Go", "Rust"],
        "typical_duration": "3-6개월"
    },
    "mathematics": {
        "display_name": "수학",
        "topics": ["대수학", "미적분", "통계학", "선형대수", "이산수학"],
        "typical_duration": "2-4개월"
    },
    "science": {
        "display_name": "과학",
        "topics": ["물리학", "화학", "생물학", "지구과학", "천문학"],
        "typical_duration": "2-4개월"
    },
    "language": {
        "display_name": "언어",
        "topics": ["영어", "일본어", "중국어", "스페인어", "프랑스어"],
        "typical_duration": "6-12개월"
    },
    "business": {
        "display_name": "비즈니스",
        "topics": ["경영학", "마케팅", "회계", "경제학", "재무관리"],
        "typical_duration": "2-4개월"
    },
    "other": {
        "display_name": "기타",
        "topics": [],
        "typical_duration": "상황에 따라 다름"
    }
}

# 학습 스타일
LEARNING_STYLES: Dict[str, Dict] = {
    "visual": {
        "display_name": "시각적 학습자",
        "description": "다이어그램, 차트, 이미지를 통해 가장 잘 학습합니다",
        "recommendations": ["마인드맵", "인포그래픽", "비디오 강의"]
    },
    "auditory": {
        "display_name": "청각적 학습자",
        "description": "듣기와 토론을 통해 가장 잘 학습합니다",
        "recommendations": ["팟캐스트", "강의 녹음", "스터디 그룹"]
    },
    "reading": {
        "display_name": "읽기/쓰기 학습자",
        "description": "텍스트를 읽고 쓰면서 가장 잘 학습합니다",
        "recommendations": ["교재", "노트 정리", "요약 작성"]
    },
    "kinesthetic": {
        "display_name": "체험적 학습자",
        "description": "직접 해보면서 가장 잘 학습합니다",
        "recommendations": ["실습 프로젝트", "시뮬레이션", "핸즈온 실험"]
    }
}

# 지식 수준
KNOWLEDGE_LEVELS: Dict[str, Dict] = {
    "beginner": {
        "display_name": "입문자",
        "description": "해당 주제에 대한 사전 지식이 거의 없음",
        "approach": "기초 개념부터 차근차근"
    },
    "intermediate": {
        "display_name": "중급자",
        "description": "기본 개념을 이해하고 있으며 심화 학습 필요",
        "approach": "개념 확장 및 응용"
    },
    "advanced": {
        "display_name": "고급자",
        "description": "높은 수준의 이해도를 가지고 있으며 전문 지식 필요",
        "approach": "전문 주제 및 최신 동향"
    }
}

# 퀴즈 난이도
DIFFICULTY_LEVELS: List[str] = ["easy", "medium", "hard"]


def get_subject_categories() -> List[str]:
    """과목 카테고리 목록 반환"""
    return list(SUBJECT_CATEGORIES.keys())


def get_subject_display_name(category: str) -> str:
    """과목 카테고리 표시명 반환"""
    return SUBJECT_CATEGORIES.get(category, {}).get("display_name", category)


def get_learning_styles() -> List[str]:
    """학습 스타일 목록 반환"""
    return list(LEARNING_STYLES.keys())


def get_learning_style_display_name(style: str) -> str:
    """학습 스타일 표시명 반환"""
    return LEARNING_STYLES.get(style, {}).get("display_name", style)


def get_knowledge_levels() -> List[str]:
    """지식 수준 목록 반환"""
    return list(KNOWLEDGE_LEVELS.keys())


def get_knowledge_level_display_name(level: str) -> str:
    """지식 수준 표시명 반환"""
    return KNOWLEDGE_LEVELS.get(level, {}).get("display_name", level)
