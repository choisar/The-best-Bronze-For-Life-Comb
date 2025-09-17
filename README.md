# TFT 최적 조합 탐색기 웹 애플리케이션

## 1. 프로젝트 개요

TFT(전략적 팀 전투)의 특정 시즌에서, 유전 알고리즘을 이용해 최적의 시너지 조합을 찾아주는 웹 애플리케이션입니다. 사용자는 웹 UI를 통해 간편하게 조합 탐색을 실행하고, 그 결과는 Supabase 데이터베이스에 영구적으로 저장 및 관리됩니다. 

시즌별로 모든 유닛과 시너지 데이터가 분리되어 관리되므로, 향후 새로운 시즌이 추가되어도 유연하게 확장할 수 있는 구조를 가지고 있습니다.

## 2. 주요 기능

- **시즌 기반 데이터 관리**: 모든 유닛, 시너지, 조합 데이터를 시즌별로 구분하여 DB에 저장합니다.
- **웹 기반 GUI**: Streamlit을 사용하여 직관적인 사용자 인터페이스를 제공합니다.
  - 드롭다운 메뉴를 통한 시즌 선택 기능
  - 알고리즘 파라미터(인구 수, 세대 수 등) 조절 기능
- **유전 알고리즘을 통한 조합 탐색**: 핵심 로직은 유전 알고리즘을 기반으로 최적의 조합을 탐색합니다.
- **Supabase DB 연동**: 탐색 결과는 Supabase 데이터베이스에 영구적으로 저장되며, 웹 앱에서 과거 기록을 언제든지 다시 조회할 수 있습니다.

## 3. 기술 스택

- **언어**: Python 3
- **웹 프레임워크**: Streamlit
- **데이터베이스**: Supabase (PostgreSQL)
- **주요 Python 라이브러리**:
  - `streamlit`: 웹 GUI 구성
  - `supabase`: Supabase DB 통신
  - `toml`: 설정 파일 파싱
  - `python-dotenv`: (초기 개발에 사용)

## 4. 프로젝트 구조

```
/tft_best_comb/
|-- .streamlit/
|   |-- secrets.toml      # Supabase 인증 정보 관리
|-- app.py              # 메인 Streamlit 애플리케이션 실행 파일
|-- tft_logic.py        # 유전 알고리즘 및 DB 연동 핵심 로직
|-- seed_database.py    # DB에 특정 시즌의 데이터를 주입하는 유틸리티 스크립트
|-- requirements.txt    # 프로젝트 의존성 라이브러리 목록
|-- README.md           # 프로젝트 설명서 (현재 파일)
```

## 5. 설치 및 실행 방법

1. **의존성 설치**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Supabase 설정**:
   - Supabase 프로젝트를 생성하고, 안내에 따라 5개의 테이블(`seasons`, `units`, `synergies`, `unit_synergies`, `combinations`)을 생성합니다.

3. **인증 정보 입력**:
   - `.streamlit/secrets.toml` 파일을 열어 본인의 Supabase Project URL과 anon key를 입력합니다.
   ```toml
   [supabase]
   url = "YOUR_SUPABASE_URL"
   key = "YOUR_SUPABASE_ANON_KEY"
   ```

4. **초기 데이터 주입**:
   - `seed_database.py`를 실행하여 DB에 분석할 시즌의 기본 데이터를 저장합니다.
   ```bash
   python seed_database.py
   ```

5. **애플리케이션 실행**:
   ```bash
   streamlit run app.py
   ```
   이후 터미널에 나타나는 URL을 웹 브라우저에서 열어 애플리케이션을 사용합니다.
