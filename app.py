import streamlit as st
import logging

from agent import load_database, llm_agent
from research_tools import list_countries


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Indigenous Governance Atlas",
    page_icon="🌏",
    layout="wide"
)


# ==========================================
# LANGUAGE SELECTION
# ==========================================


if "language" not in st.session_state:
    st.session_state.language = "English"

language = st.sidebar.radio(
    "언어" if st.session_state.language == "한국어" else "Language",
    ["English", "한국어"],
    key="language"
)

is_korean = language == "한국어"


# ==========================================
# TRANSLATION FUNCTION
# ==========================================

def tr(english, korean):
    return korean if is_korean else english


# ==========================================
# COUNTRY TRANSLATIONS
# ==========================================

COUNTRY_NAMES = {
    "australia": "호주",
    "canada": "캐나다",
    "new_zealand": "뉴질랜드",
    "japan": "일본",
    "taiwan": "대만",
    "united_states": "미국",
    "norway": "노르웨이",
    "sweden": "스웨덴",
    "finland": "핀란드",
    "bolivia": "볼리비아",
    "ecuador": "에콰도르",
    "brazil": "브라질",
    "chile": "칠레",
    "colombia": "콜롬비아",
    "philippines": "필리핀",
    "international": "국제"
}


def country_label(country):

    english = country.replace("_", " ").title()

    return tr(
        english,
        COUNTRY_NAMES.get(country, english)
    )


# ==========================================
# RESEARCH MODE TRANSLATIONS
# ==========================================

MODE_NAMES = {
    "Ask": "질문하기",
    "Explore": "알아보기",
    "Compare": "국가별 비교"
}


def mode_label(mode):
    return tr(mode, MODE_NAMES.get(mode, mode))


# ==========================================
# RESEARCH TOPIC TRANSLATIONS
# ==========================================

TOPIC_NAMES = {
    "Historical background": "역사적 배경",
    "Constitutional recognition": "헌법적 인정",
    "Legislation": "관련 법률",
    "Political representation": "정치적 대표성",
    "Self-determination": "자결권",
    "Land and resource rights": "토지 및 자원에 대한 권리",
    "Political challenges": "정치적 과제"
}


def topic_label(topic):
    return tr(topic, TOPIC_NAMES.get(topic, topic))


# ==========================================
# RESEARCH LOG TRANSLATIONS
# ==========================================

def translate_log(message):

    if not is_korean:
        return message

    translations = {
        "Checking missing evidence": "누락된 근거 자료 확인 중",
        "Checking available countries": "연구 가능한 국가 확인 중",
        "Checking research coverage": "근거 자료 확보 현황 확인 중",
        "Research completed": "연구 완료",
        "Research limit reached": "최대 연구 단계에 도달했습니다"
    }

    if message in translations:
        return translations[message]

    if message.startswith("Research step "):
        number = message.replace("Research step ", "")
        return f"연구 단계 {number}"

    if message.startswith("Searching "):

        details = message.replace("Searching ", "", 1)

        country, separator, query = details.partition(":")

        if separator:
            return (
                f"{country_label(country.strip())} "
                f"관련 자료 검색 중: {query.strip()}"
            )

        return "관련 자료 검색 중"

    return message


def show_event(message):
    st.write(translate_log(message))


# ==========================================
# WEBSITE HEADER
# ==========================================

st.title(
    tr(
        "🌏 Indigenous Governance Atlas",
        "🌏 세계 원주민 거버넌스 아틀라스"
    )
)

st.subheader(
    tr(
        "Global Indigenous Constitutional and Legislative Research Agent",
        "세계 원주민 헌법 및 법제도 연구 에이전트"
    )
)

st.write(
    tr(
        "Explore and compare how Indigenous peoples around "
        "the world are recognised, represented and protected "
        "through constitutions, legislation and political institutions.",

        "세계 각국의 헌법, 법률 및 정치 제도를 통해 "
        "원주민의 권리와 정치적 대표성이 어떻게 인정되고 "
        "보호되는지 살펴보고 비교합니다."
    )
)

st.caption(
    tr(
        "Understanding Indigenous rights, representation, "
        "governance and political power.",

        "원주민의 권리, 정치적 대표성, 거버넌스 및 "
        "정치적 권력에 대한 이해."
    )
)

st.caption(
    tr(
        "Educational research tool. Verify findings "
        "against original sources.",

        "교육 및 연구 목적의 도구입니다. "
        "연구 결과는 반드시 원문 자료와 대조하여 확인하시기 바랍니다."
    )
)

st.divider()


# ==========================================
# LOAD RESEARCH DATABASE
# ==========================================

@st.cache_resource
def database():
    return load_database()


try:
    collection = database()

    available = [
        c for c in list_countries(collection)
        if c != "international"
    ]

except Exception as exc:

    logging.exception("Database loading failed")

    st.error(
        tr(
            "Unable to load the research database.",
            "연구 데이터베이스를 불러오지 못했습니다."
        )
    )

    st.stop()


# ==========================================
# RESEARCH MODE
# ==========================================

mode = st.radio(
    tr(
        "What would you like to do?",
        "연구 유형 선택"
    ),
    ["Ask", "Explore", "Compare"],
    format_func=mode_label,
    horizontal=True,
    key="research_mode"
)


# ==========================================
# COUNTRY SELECTION
# ==========================================

countries = st.multiselect(
    tr(
        "Select countries",
        "국가 선택"
    ),
    options=available,
    format_func=country_label,
    key="selected_countries"
)


# ==========================================
# RESEARCH TOPICS
# ==========================================

topics = st.multiselect(
    tr(
        "Research topics (optional)",
        "연구 주제 (선택 사항)"
    ),
    options=list(TOPIC_NAMES.keys()),
    format_func=topic_label,
    key="selected_topics"
)


# ==========================================
# QUESTION BOX
# ==========================================

question = st.text_area(
    tr(
        "Your question",
        "질문 입력"
    ),
    placeholder=tr(
        "How are Indigenous peoples recognised in the constitution?",
        "원주민은 헌법에서 어떻게 인정되고 있나요?"
    ),
    height=120,
    key="research_question"
)


# ==========================================
# START RESEARCH
# ==========================================

if st.button(
    tr(
        "Start research",
        "연구 시작"
    ),
    type="primary"
):

    st.session_state.pop("result", None)
    st.session_state.pop("result_language", None)

    if not countries:

        st.warning(
            tr(
                "Select at least one country.",
                "최소 한 개의 국가를 선택해 주세요."
            )
        )

    elif mode == "Compare" and len(countries) < 2:

        st.warning(
            tr(
                "Select at least two countries.",
                "비교를 위해 최소 두 개의 국가를 선택해 주세요."
            )
        )

    elif mode == "Ask" and not question.strip():

        st.warning(
            tr(
                "Please enter a question.",
                "질문을 입력해 주세요."
            )
        )

    else:

        if mode == "Explore" and not question.strip():

            question = (
                "Provide an accessible overview of Indigenous "
                "constitutional recognition, legislation, "
                "representation and political challenges."
            )

        elif mode == "Compare" and not question.strip():

            question = (
                "Compare Indigenous constitutional recognition, "
                "legislation and political representation."
            )

        response_language = tr("English", "Korean")

        objective = (
            f"Research mode: {mode}\n"
            f"Countries: {countries}\n"
            f"Topics: {topics}\n"
            f"Question: {question}\n"
            f"Required response language: {response_language}\n"
            f"Write the entire research report in {response_language}, "
            "including all headings, explanations, comparisons "
            "and conclusions. Preserve original source names, "
            "URLs and important legal terminology. "
            "Use relevant English search queries when retrieving "
            "English-language research documents."
        )

        try:

            with st.status(
                tr(
                    "Conducting research...",
                    "연구를 진행하고 있습니다..."
                ),
                expanded=True
            ) as status:

                result = llm_agent(
                    collection,
                    objective,
                    countries=countries,
                    on_event=show_event
                )

                st.session_state.result = result
                st.session_state.result_language = language

                status.update(
                    label=tr(
                        "Research run finished",
                        "연구 과정이 종료되었습니다"
                    ),
                    state=(
                        "complete"
                        if result["complete"]
                        else "error"
                    )
                )

        except Exception as exc:

            logging.exception("Research failed")

            st.error(
                tr(
                    f"Research failed: {type(exc).__name__}",
                    f"연구 중 오류가 발생했습니다: {type(exc).__name__}"
                )
            )


# ==========================================
# DISPLAY RESEARCH RESULTS
# ==========================================

if "result" in st.session_state:

    result = st.session_state.result

    st.divider()

    if st.session_state.get("result_language") != language:

        st.info(
            tr(
                "This report was generated in a different language. "
                "Start research again to generate a report in English.",

                "이 보고서는 다른 언어로 작성되었습니다. "
                "한국어 보고서를 생성하려면 연구를 다시 시작해 주세요."
            )
        )

    if not result["complete"]:

        st.warning(
            tr(
                "Research is incomplete. Some evidence may be missing.",
                "연구가 완료되지 않았습니다. 일부 근거 자료가 부족할 수 있습니다."
            )
        )

    st.header(
        tr(
            "Research findings",
            "연구 결과"
        )
    )

    st.markdown(result["answer"])

    st.download_button(
        tr(
            "Download research report",
            "연구 보고서 다운로드"
        ),
        data=result["answer"],
        file_name="research_report.md",
        mime="text/markdown"
    )


    # ======================================
    # EVIDENCE COVERAGE
    # ======================================

    st.header(
        tr(
            "Evidence coverage",
            "근거 자료 확보 현황"
        )
    )

    for country, info in result["coverage"].items():

        count = info["source_count"]

        st.write(
            tr(
                f"{country_label(country)} — {count} source files",
                f"{country_label(country)} — 근거 자료 {count}개"
            )
        )


    # ======================================
    # RETRIEVED EVIDENCE
    # ======================================

    st.header(
        tr(
            "Retrieved evidence",
            "검색된 근거 자료"
        )
    )

    st.caption(
        tr(
            "Original research documents are displayed in their source language.",
            "연구의 정확성을 위해 근거 자료는 원문 언어로 제공됩니다."
        )
    )

    for hit in result["evidence"]:

        source_label = (
            f"{country_label(hit['country'])} | "
            f"{hit['source']}"
        )

        with st.expander(source_label):

            st.write(hit["text"])


    # ======================================
    # AGENT EXECUTION LOG
    # ======================================

    with st.expander(
        tr(
            "Agent execution log",
            "에이전트 실행 기록"
        )
    ):

        for message in result["logs"]:

            st.write(translate_log(message))


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    tr(
        "Indigenous Governance Atlas | "
        "An international Indigenous governance research project.",

        "세계 원주민 거버넌스 아틀라스 | "
        "세계 원주민 거버넌스 비교 연구 프로젝트."
    )
)
