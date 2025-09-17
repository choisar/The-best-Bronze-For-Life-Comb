from dataclasses import dataclass, field, astuple
from typing import List, Tuple, Dict
import random
from collections import Counter
import streamlit as st

# --- 데이터 구조 정의 ---
# DB에서 가져온 데이터를 담기 위한 클래스. hashable해야 하므로 frozen=True 사용
@dataclass(frozen=True)
class Unit:
    id: int
    season_id: int
    name: str
    cost: int
    synergies: Tuple[str, ...] = field(default_factory=tuple)

@dataclass(frozen=True)
class Synergy:
    id: int
    season_id: int
    name: str
    thresholds: Tuple[int, ...] = field(default_factory=tuple)

# --- 메인 알고리즘 함수 ---
def run_genetic_algorithm(supabase_client, season_id, population_size, generations, min_synergies):
    """유전 알고리즘을 실행하여 최적의 조합을 찾습니다."""

    # 1. DB에서 해당 시즌의 데이터 불러오기
    @st.cache_data(ttl=600) # 10분 동안 캐시
    def get_season_data(_season_id):
        print(f"DB에서 시즌 {_season_id} 데이터 로딩...")
        units_raw = supabase_client.table("units").select("id, season_id, name, cost").eq("season_id", _season_id).execute().data
        synergies_raw = supabase_client.table("synergies").select("id, season_id, name, thresholds").eq("season_id", _season_id).execute().data
        unit_synergies_raw = supabase_client.table("unit_synergies").select("unit_id, synergy_id").execute().data
        return units_raw, synergies_raw, unit_synergies_raw

    units_raw, synergies_raw, unit_synergies_raw = get_season_data(season_id)

    # 2. 데이터 가공 (알고리즘에 사용하기 쉬운 형태로)
    synergy_id_to_name = {s["id"]: s["name"] for s in synergies_raw}
    unit_id_to_synergies = {u["id"]: [] for u in units_raw}
    for link in unit_synergies_raw:
        if link["unit_id"] in unit_id_to_synergies:
            synergy_name = synergy_id_to_name.get(link["synergy_id"])
            if synergy_name:
                unit_id_to_synergies[link["unit_id"]].append(synergy_name)

    all_units_list = [
        Unit(
            id=u["id"], 
            season_id=u["season_id"], 
            name=u["name"], 
            cost=u["cost"], 
            synergies=tuple(unit_id_to_synergies[u["id"]])
        ) for u in units_raw
    ]
    units_db = {u.name: u for u in all_units_list}
    synergies_db = {s["name"]: Synergy(id=s["id"], season_id=s["season_id"], name=s["name"], thresholds=tuple(s["thresholds"])) for s in synergies_raw}

    # --- 내부 헬퍼 함수들 (기존 로직과 거의 동일) ---
    def calculate_fitness(team: List[Unit]) -> int:
        if not team or len(team) != 9: return 0
        lee_sin_count = sum(1 for unit in team if unit.name.startswith("리신"))
        if lee_sin_count > 1: return 0
        synergy_counts = Counter(synergy for unit in team for synergy in unit.synergies)
        active_synergies_score = 0
        for name, count in synergy_counts.items():
            synergy_info = synergies_db.get(name)
            if not synergy_info: continue
            if name == "멘토":
                if count in synergy_info.thresholds: active_synergies_score += 1
            elif count >= synergy_info.thresholds[0]: active_synergies_score += 1
        total_cost = sum(unit.cost for unit in team)
        return (active_synergies_score * 100) + total_cost

    def selection(population_with_fitness: list, tournament_size: int) -> List[Unit]:
        tournament = random.sample(population_with_fitness, tournament_size)
        tournament.sort(key=lambda x: x[1], reverse=True)
        return tournament[0][0]

    def crossover(parent1: List[Unit], parent2: List[Unit]) -> List[Unit]:
        child_units = set(parent1) | set(parent2)
        while len(child_units) < 9:
            child_units.add(random.choice(all_units_list))
        return random.sample(list(child_units), 9)

    def mutation(team: List[Unit], mutation_rate: float) -> List[Unit]:
        if random.random() < mutation_rate:
            mutated_team = list(team)
            idx_to_mutate = random.randint(0, 8)
            current_unit_names = {unit.name for unit in mutated_team}
            available_pool = [unit for unit in all_units_list if unit.name not in current_unit_names]
            if available_pool:
                mutated_team[idx_to_mutate] = random.choice(available_pool)
            return tuple(mutated_team)
        return team

    # --- 알고리즘 실행 ---
    best_combinations_set = set()
    current_population = [tuple(random.sample(all_units_list, 9)) for _ in range(population_size)]
    progress_bar = st.progress(0, text="탐색 진행 중...")

    for gen in range(generations):
        population_with_fitness = [(team, calculate_fitness(list(team))) for team in current_population]
        population_with_fitness.sort(key=lambda x: x[1], reverse=True)
        
        for team, fitness in population_with_fitness:
            if fitness >= min_synergies * 100:
                best_combinations_set.add(team)
        
        next_population = []
        next_population.append(population_with_fitness[0][0]) # Elitism

        while len(next_population) < population_size:
            parent1 = selection(population_with_fitness, 5)
            parent2 = selection(population_with_fitness, 5)
            child = crossover(list(parent1), list(parent2))
            mutated_child = mutation(tuple(child), 0.1)
            next_population.append(mutated_child)
        
        current_population = next_population
        progress_bar.progress((gen + 1) / generations, text=f"탐색 진행 중... (세대 {gen+1}/{generations})")

    # --- 최종 결과 가공 ---
    final_results = []
    for team_tuple in best_combinations_set:
        team_list = list(team_tuple)
        fitness = calculate_fitness(team_list)
        final_results.append({"team": team_list, "fitness": fitness})

    final_results.sort(key=lambda x: x["fitness"], reverse=True)
    progress_bar.empty()
    return final_results
