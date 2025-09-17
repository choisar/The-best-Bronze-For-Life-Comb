import os
import toml
from supabase import create_client, Client

# .streamlit/secrets.toml 파일에서 인증 정보 불러오기
try:
    secrets = toml.load(os.path.join(".streamlit", "secrets.toml"))
    SUPABASE_URL = secrets["supabase"]["url"]
    SUPABASE_KEY = secrets["supabase"]["key"]
except (FileNotFoundError, KeyError):
    SUPABASE_URL = None
    SUPABASE_KEY = None

# --- 시즌 15 데이터 ---
SEASON_NAME = "Season 15"
UNITS_DATA = {
    "루시안": {"cost": 1, "synergies": ["거대 메크", "마법사"]},
    "아트록스": {"cost": 1, "synergies": ["거대 메크", "전쟁기계", "헤비급"]},
    "갱플랭크": {"cost": 2, "synergies": ["거대 메크", "결투가"]},
    "세나": {"cost": 3, "synergies": ["거대 메크", "처형자"]},
    "자르반 4세": {"cost": 4, "synergies": ["거대 메크", "책략가"]},
    "카르마": {"cost": 4, "synergies": ["거대 메크", "마법사"]},
    "요네": {"cost": 5, "synergies": ["거대 메크", "이단아"]},
    "코부코": {"cost": 2, "synergies": ["멘토", "헤비급"]},
    "야스오": {"cost": 3, "synergies": ["멘토", "이단아"]},
    "우디르": {"cost": 3, "synergies": ["멘토", "결투가", "전쟁기계"]},
    "라이즈": {"cost": 4, "synergies": ["멘토", "책략가", "처형자"]},
    "렐": {"cost": 1, "synergies": ["별 수호자", "요새"]},
    "신드라": {"cost": 1, "synergies": ["별 수호자", "수정 갬빗", "신동"]},
    "자야": {"cost": 2, "synergies": ["별 수호자", "이단아"]},
    "니코": {"cost": 3, "synergies": ["별 수호자", "봉쇄자"]},
    "아리": {"cost": 3, "synergies": ["별 수호자", "마법사"]},
    "뽀삐": {"cost": 4, "synergies": ["별 수호자", "헤비급"]},
    "징크스": {"cost": 4, "synergies": ["별 수호자", "저격수"]},
    "세라핀": {"cost": 5, "synergies": ["별 수호자", "신동"]},
    "나피리": {"cost": 1, "synergies": ["소울 파이터", "전쟁기계"]},
    "칼리스타": {"cost": 1, "synergies": ["소울 파이터", "처형자"]},
    "럭스": {"cost": 2, "synergies": ["소울 파이터", "마법사"]},
    "신 짜오": {"cost": 2, "synergies": ["소울 파이터", "요새"]},
    "비에고": {"cost": 3, "synergies": ["소울 파이터", "결투가"]},
    "사미라": {"cost": 4, "synergies": ["소울 파이터", "이단아"]},
    "세트": {"cost": 4, "synergies": ["소울 파이터", "전쟁기계"]},
    "그웬": {"cost": 5, "synergies": ["소울 파이터", "마법사"]},
    "바이": {"cost": 2, "synergies": ["수정 갬빗", "전쟁기계"]},
    "잔나": {"cost": 2, "synergies": ["수정 갬빗", "봉쇄자", "책략가"]},
    "스웨인": {"cost": 3, "synergies": ["수정 갬빗", "마법사", "요새"]},
    "애쉬": {"cost": 4, "synergies": ["수정 갬빗", "결투가"]},
    "자이라": {"cost": 5, "synergies": ["수정 갬빗"]},
    "케넨": {"cost": 1, "synergies": ["슈프림 셀", "마법사", "봉쇄자"]},
    "카이사": {"cost": 2, "synergies": ["슈프림 셀", "결투가"]},
    "다리우스": {"cost": 3, "synergies": ["슈프림 셀", "헤비급"]},
    "아칼리": {"cost": 4, "synergies": ["슈프림 셀", "처형자"]},
    "자크": {"cost": 1, "synergies": ["악령", "헤비급"]},
    "케일": {"cost": 1, "synergies": ["악령", "결투가"]},
    "진": {"cost": 2, "synergies": ["악령", "저격수"]},
    "말자하": {"cost": 3, "synergies": ["악령", "신동"]},
    "크산테": {"cost": 4, "synergies": ["악령", "봉쇄자"]},
    "바루스": {"cost": 5, "synergies": ["악령", "저격수"]},
    "가렌": {"cost": 1, "synergies": ["전투사관학교", "요새"]},
    "이즈리얼": {"cost": 1, "synergies": ["전투사관학교", "신동"]},
    "라칸": {"cost": 2, "synergies": ["전투사관학교", "봉쇄자"]},
    "카타리나": {"cost": 2, "synergies": ["전투사관학교", "처형자"]},
    "제이스": {"cost": 3, "synergies": ["전투사관학교", "헤비급"]},
    "케이틀린": {"cost": 3, "synergies": ["전투사관학교", "저격수"]},
    "레오나": {"cost": 4, "synergies": ["전투사관학교", "요새"]},
    "유미": {"cost": 4, "synergies": ["전투사관학교", "신동"]},
    "말파이트": {"cost": 1, "synergies": ["크루", "봉쇄자"]},
    "시비르": {"cost": 1, "synergies": ["크루", "저격수"]},
    "쉔": {"cost": 2, "synergies": ["크루", "요새", "이단아"]},
    "직스": {"cost": 3, "synergies": ["크루", "책략가"]},
    "트위스티드 페이트": {"cost": 5, "synergies": ["크루"]},
    "나르": {"cost": 1, "synergies": ["프로레슬러", "저격수"]},
    "문도 박사": {"cost": 2, "synergies": ["프로레슬러", "전쟁기계"]},
    "볼리베어": {"cost": 4, "synergies": ["프로레슬러", "이단아"]},
    "브라움": {"cost": 5, "synergies": ["프로레슬러", "요새"]},
    "리신1": {"cost": 5, "synergies": ["결투가"]},
    "리신2": {"cost": 5, "synergies": ["처형자"]},
    "리신3": {"cost": 5, "synergies": ["전쟁기계"]},
}
SYNERGIES_DATA = {
    "거대 메크": {"thresholds": [3]},
    "멘토": {"thresholds": [1, 4]},
    "별 수호자": {"thresholds": [2]},
    "소울 파이터": {"thresholds": [2]},
    "수정 갬빗": {"thresholds": [3]},
    "슈프림 셀": {"thresholds": [2]},
    "악령": {"thresholds": [2]},
    "전투사관학교": {"thresholds": [3]},
    "크루": {"thresholds": [2]},
    "프로레슬러": {"thresholds": [2]},
    "결투가": {"thresholds": [2]},
    "마법사": {"thresholds": [2]},
    "봉쇄자": {"thresholds": [2]},
    "신동": {"thresholds": [2]},
    "요새": {"thresholds": [3]},
    "이단아": {"thresholds": [3]},
    "저격수": {"thresholds": [2]},
    "전쟁기계": {"thresholds": [2]},
    "책략가": {"thresholds": [2]},
    "처형자": {"thresholds": [2]},
    "헤비급": {"thresholds": [2]},
}


def main():
    if not SUPABASE_URL or not SUPABASE_KEY or "YOUR_SUPABASE" in SUPABASE_URL:
        print("오류: .streamlit/secrets.toml 파일에 Supabase URL과 Key가 올바르게 설정되었는지 확인해주세요.")
        return

    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("Supabase에 연결되었습니다.")

    # 1. 시즌 추가
    print(f"'{SEASON_NAME}' 시즌 정보 확인/추가 중...")
    season = supabase.table("seasons").upsert({"name": SEASON_NAME}).execute().data[0]
    season_id = season["id"]
    print(f"'{SEASON_NAME}' 시즌 ID: {season_id}")

    # 2. 유닛 추가
    print("유닛 정보 추가 중...")
    units_to_insert = [
        {"season_id": season_id, "name": name, "cost": data["cost"]}
        for name, data in UNITS_DATA.items()
    ]
    inserted_units = supabase.table("units").upsert(units_to_insert).execute().data
    unit_name_to_id = {u["name"]: u["id"] for u in inserted_units}
    print(f"{len(inserted_units)}개의 유닛 정보 추가 완료.")

    # 3. 시너지 추가
    print("시너지 정보 추가 중...")
    synergies_to_insert = [
        {"season_id": season_id, "name": name, "thresholds": data["thresholds"]}
        for name, data in SYNERGIES_DATA.items()
    ]
    inserted_synergies = (
        supabase.table("synergies").upsert(synergies_to_insert).execute().data
    )
    synergy_name_to_id = {s["name"]: s["id"] for s in inserted_synergies}
    print(f"{len(inserted_synergies)}개의 시너지 정보 추가 완료.")

    # 4. 유닛-시너지 관계 추가
    print("유닛-시너지 관계 정보 추가 중...")
    relations_to_insert = []
    for unit_name, data in UNITS_DATA.items():
        unit_id = unit_name_to_id.get(unit_name)
        if not unit_id:
            continue
        for synergy_name in data["synergies"]:
            synergy_id = synergy_name_to_id.get(synergy_name)
            if not synergy_id:
                continue
            relations_to_insert.append({"unit_id": unit_id, "synergy_id": synergy_id})

    if relations_to_insert:
        supabase.table("unit_synergies").upsert(relations_to_insert).execute()
    print(f"{len(relations_to_insert)}개의 유닛-시너지 관계 정보 추가 완료.")

    print("\n데이터 주입 완료!")


if __name__ == "__main__":
    main()
