import streamlit as st
from collections import Counter
import os
from supabase import create_client, Client
from dotenv import load_dotenv
from tft_logic import run_genetic_algorithm, Unit, Synergy # 수정된 로직 파일 임포트

# --- 페이지 설정 및 초기화 ---
st.set_page_config(page_title="TFT 시즌별 최적 조합 탐색기", page_icon="🏆", layout="wide")

# .env 파일 로드 및 Supabase 클라이언트 초기화
@st.cache_resource
def init_supabase_client():
    try:
        url = st.secrets.supabase.url
        key = st.secrets.supabase.key
    except (AttributeError, KeyError):
        st.error("오류: .streamlit/secrets.toml 파일에 Supabase 인증 정보를 올바르게 설정해주세요.")
        st.stop()
    return create_client(url, key)

supabase = init_supabase_client()

# DB에서 시즌 목록 가져오기
@st.cache_data(ttl=3600) # 1시간 캐시
def get_seasons():
    return supabase.table("seasons").select("id, name").order("id").execute().data

seasons = get_seasons()
season_names = [s["name"] for s in seasons]

# --- UI 구성 ---
st.title("🏆 TFT 시즌별 최적 조합 탐색기")
st.write("시즌을 선택하고 유전 알고리즘을 실행하여 최고의 시너지 조합을 찾아보세요.")

# --- 입력 값 받기 ---
selected_season_name = st.selectbox("분석할 시즌을 선택하세요", options=season_names, index=len(season_names)-1)
selected_season_id = next((s["id"] for s in seasons if s["name"] == selected_season_name), None)

st.sidebar.header("탐색 설정")
min_synergies_to_find = st.sidebar.number_input("최소 시너지 개수", min_value=5, max_value=15, value=10)
population_size = st.sidebar.slider("인구 수", 100, 1000, 500, 100)
generations = st.sidebar.slider("세대 수", 10, 200, 100, 10)

# --- 메인 로직 실행 ---
tabs = st.tabs(["🚀 조합 탐색 실행", "📚 저장된 조합 조회"])

with tabs[0]:
    st.header(f"{selected_season_name} 조합 탐색")
    if st.button("최적 조합 탐색 시작!", type="primary"):
        if selected_season_id:
            with st.spinner(f"{selected_season_name}의 최적 조합을 탐색 중입니다..."):
                # 1. 알고리즘 실행
                results = run_genetic_algorithm(
                    supabase_client=supabase,
                    season_id=selected_season_id,
                    population_size=population_size,
                    generations=generations,
                    min_synergies=min_synergies_to_find
                )

                # 2. 결과 DB에 저장
                if results:
                    combinations_to_save = []
                    for res in results:
                        combinations_to_save.append({
                            "season_id": selected_season_id,
                            "fitness_score": res["fitness"],
                            "synergy_count": (res["fitness"] - sum(u.cost for u in res["team"])) // 100,
                            "total_cost": sum(u.cost for u in res["team"]),
                            "units": {u.name: u.cost for u in res["team"]},
                            "synergies": {name: count for name, count in Counter(s for u in res["team"] for s in u.synergies).items()}
                        })
                    try:
                        supabase.table("combinations").upsert(combinations_to_save, on_conflict="units, season_id") # 중복 저장 방지 필요 시 설정
                    except Exception as e:
                        st.error(f"DB 저장 중 오류 발생: {e}")

            # 3. 화면에 결과 출력
            st.session_state["last_results"] = results
            st.rerun() # 결과를 즉시 표시하기 위해 새로고침
        else:
            st.error("시즌을 선택해주세요.")

    if "last_results" in st.session_state and st.session_state["last_results"]:
        st.subheader("방금 찾은 새로운 조합")
        results = st.session_state.pop("last_results") # 결과를 표시하고 세션 상태에서 제거
        
        st.success(f"**{len(results)}개**의 최적 조합을 새로 찾았습니다.")
        for i, result in enumerate(results):
            team = result["team"]
            fitness = result["fitness"]
            
            active_synergies_count = (fitness - sum(u.cost for u in team)) // 100
            total_cost = sum(u.cost for u in team)
            
            with st.expander(f"**#{i+1} | 점수: {fitness}** (시너지 {active_synergies_count}개 + 비용 {total_cost})", expanded=i<3):
                synergies = Counter(s for u in team for s in u.synergies)
                col1, col2 = st.columns([1,1])
                with col1:
                    st.subheader("유닛 조합")
                    for unit in sorted(team, key=lambda u: u.name):
                        st.markdown(f"- {unit.name} `(Cost: {unit.cost})`")
                with col2:
                    st.subheader("시너지 현황")
                    for syn, count in sorted(synergies.items()):
                        st.markdown(f"- **{syn}** ({count}명)")
    elif "last_results" in st.session_state:
        st.warning(f"{min_synergies_to_find}개 이상의 시너지를 가진 조합을 찾지 못했습니다.")
        st.session_state.pop("last_results") # 확인 후 제거

with tabs[1]:
    st.header(f"{selected_season_name}에 저장된 조합")
    if selected_season_id:
        # DB에서 조합 불러오기
        @st.cache_data(ttl=300)
        def get_saved_combinations(_season_id):
            return supabase.table("combinations").select("*").eq("season_id", _season_id).order("fitness_score", desc=True).execute().data
        
        saved_combinations = get_saved_combinations(selected_season_id)

        if not saved_combinations:
            st.info("아직 저장된 조합이 없습니다.")
        else:
            st.success(f"총 **{len(saved_combinations)}개**의 조합이 저장되어 있습니다.")
            for i, combo in enumerate(saved_combinations):
                with st.expander(f"**#{i+1} | 점수: {combo["fitness_score"]}** (시너지 {combo["synergy_count"]}개 + 비용 {combo["total_cost"]})"):
                    units_data = combo["units"]
                    synergies_data = combo["synergies"]
                    col1, col2 = st.columns([1,1])
                    with col1:
                        st.subheader("유닛 조합")
                        for name, cost in sorted(units_data.items()):
                            st.markdown(f"- {name} `(Cost: {cost})`")
                    with col2:
                        st.subheader("시너지 현황")
                        for name, count in sorted(synergies_data.items()):
                            st.markdown(f"- **{name}** ({count}명)")