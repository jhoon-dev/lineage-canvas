# Lineage Cnavas 설치 및 배포

[Deployment in English](README.md#installation) · [GitHub 저장소](https://github.com/jhoon-dev/lineage-canvas)

Lineage Cnavas는 작업과 테이블의 계보를 브라우저에서 탐색할 수 있는 단일 HTML 파일로 생성합니다. 작업 계보는 CSV를 읽고, 테이블 계보는 데이터베이스에서 테이블 간 관계를 읽습니다. 생성한 HTML은 브라우저에서 바로 열거나 정적 사이트에 배포할 수 있습니다.

## 설치

Python 3.10 이상이 필요합니다.

```bash
git clone https://github.com/jhoon-dev/lineage-canvas.git
cd lineage-canvas
python -m venv .venv
```

Windows PowerShell에서 가상 환경을 활성화합니다.

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS 또는 Linux에서는 다음 명령을 사용합니다.

```bash
source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

MySQL 드라이버인 PyMySQL은 기본으로 설치됩니다. 테이블 계보에 다른 데이터베이스를 쓰면 해당 드라이버를 설치하세요. SQLite는 Python 내장 드라이버를 사용합니다.

| 데이터베이스 | 드라이버 설치 명령 |
| --- | --- |
| PostgreSQL | `python -m pip install "psycopg[binary]"` |
| SQL Server | `python -m pip install pyodbc` |
| Oracle | `python -m pip install oracledb` |

## 작업 계보 생성

저장소에 포함된 `job_table_mapping.csv`로 실행하면 `job_lineage_canvas.html`이 생성됩니다. 데이터베이스 연결 설정은 테이블 계보에만 필요합니다.

```bash
python lineage_canvas.py --mode job
python lineage_canvas.py --mode job --input job_table_mapping.csv --output job_lineage_canvas.html --initial-job J002
```

CSV는 UTF-8로 저장하고, 작업이 테이블을 읽거나 쓰는 관계를 한 줄에 하나씩 기록합니다.

```csv
job_id,job_name,table_name,relation_type
J001,주문 적재,raw.orders,READ
J001,주문 적재,stg.orders,WRITE
J002,매출 집계,stg.orders,READ
J002,매출 집계,mart.sales_daily,WRITE
```

- 네 컬럼 모두 필수입니다. 작업을 구분하는 `job_id`마다 동일한 `job_name`을 사용하세요.
- `READ`와 `WRITE`는 대소문자를 구분하지 않습니다. 작업 ID와 테이블 이름은 대소문자를 구분합니다.
- 기존 `source_table,target_table,job_name` 형식도 지원합니다. 선택 사항인 `job_id`가 없으면 작업 이름이 식별자가 됩니다. 원본과 대상 테이블 중 하나만 입력해도 됩니다.
- 한 작업이 쓴 테이블을 다른 작업이 읽으면 두 작업을 연결합니다. 연결선의 테이블 개수는 두 작업이 공유하는 고유 테이블 수입니다.

## 테이블 계보 설정 및 생성

데이터베이스의 계보 테이블에 읽기 권한이 있는 계정을 사용합니다. 기본 테이블 이름은 `table_lineage`입니다.

| 컬럼 | 의미 | 예시 |
| --- | --- | --- |
| `source_table` | 선행 테이블 | `raw.orders` |
| `target_table` | 후행 테이블 | `mart.sales_daily` |
| `relation_type` | 참조 또는 트리거 관계 | `reference`, `trigger` |
| `edge_count` | 관계 가중치 | `1` |

```sql
CREATE TABLE table_lineage (
    source_table VARCHAR(255) NOT NULL,
    target_table VARCHAR(255) NOT NULL,
    relation_type VARCHAR(20) DEFAULT 'reference',
    edge_count DOUBLE PRECISION DEFAULT 1
);
```

데이터베이스에 맞춰 컬럼 타입을 조정할 수 있습니다. 스키마를 지정하려면 `metadata.table_lineage`처럼 작성합니다.

Windows PowerShell에서는 `Copy-Item .env.example .env`, macOS와 Linux에서는 `cp .env.example .env`로 설정 파일을 복사합니다. MySQL 연결을 설정하는 예시입니다.

```dotenv
DB_DIALECT=mysql+pymysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=lineage_reader
DB_PASSWORD=change-me
DB_NAME=lineage_db
```

`DATABASE_URL` 하나로 연결 정보를 지정할 수도 있습니다. 비밀번호에 URL 예약 문자가 있으면 퍼센트 인코딩하거나 개별 `DB_*` 항목을 사용합니다.

```dotenv
# PostgreSQL
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/lineage_db
# SQLite (프로젝트 디렉터리 기준)
DATABASE_URL=sqlite+pysqlite:///lineage.db
# SQL Server (ODBC DSN)
DATABASE_URL=mssql+pyodbc://user:password@my_dsn
```

`LINEAGE_TABLE`과 `LINEAGE_*_COLUMN`을 수정해 원본 테이블과 컬럼 이름을 지정할 수 있습니다. HTML 파일 경로는 `OUTPUT_HTML`, 제목은 `PAGE_TITLE`로 설정합니다. `INITIAL_TABLE`에 테이블의 전체 이름을 지정하면 해당 테이블에서 탐색을 시작합니다. 비워 두면 프로그램이 기준 테이블을 선택합니다.

`MAX_NEIGHBORS_PER_CLICK`은 방향과 관계 유형별로 한 번에 추가할 연결 수를 지정합니다. `UPSTREAM_AUTO_DEPTH`는 선행 관계를 자동으로 펼칠 때의 최대 깊이입니다.

```bash
python lineage_canvas.py --mode table
```

기본 출력 파일은 `lineage_canvas.html`입니다. `--mode`를 생략하면 테이블 계보를 생성합니다. 두 모드 모두 `--output`으로 다른 출력 경로를 지정할 수 있습니다.

## 언어 및 브라우저에서 열기

CLI는 OS 또는 터미널 로캘이 한국어이면 한국어를, 그 외에는 영어를 표시합니다. HTML을 열면 브라우저의 기본 언어에 따라 한국어 또는 영어 화면을 표시합니다. 한국어 이외의 브라우저 언어는 영어로 표시합니다. CSV·XLSX의 컬럼, 실제 작업 이름, 테이블 이름은 두 언어에서 동일합니다.

HTML 파일을 직접 열거나 로컬 서버에서 확인할 수 있습니다.

```bash
python -m http.server 8080
```

브라우저에서 `http://localhost:8080/lineage_canvas.html` 또는 `http://localhost:8080/job_lineage_canvas.html`을 엽니다.

## GitHub Pages 배포

GitHub Pages는 생성된 정적 HTML을 제공합니다. Python 실행과 데이터베이스 조회는 파일을 생성하는 환경에서 이루어집니다.

1. 공개하려는 모드에서 출력 경로를 지정합니다.

   ```bash
   python lineage_canvas.py --mode job --output docs/job-lineage.html
   python lineage_canvas.py --mode table --output docs/lineage.html
   ```

2. 생성한 파일에 공개 가능한 작업명, 테이블명, 관계만 포함됐는지 확인하고 배포할 HTML을 커밋합니다. 접속 정보가 담긴 `.env`는 로컬에 보관하세요.
3. GitHub 저장소의 **Settings → Pages**에서 **Deploy from a branch**를 선택하고 `main`과 `/docs`를 지정합니다.
4. 배포가 완료되면 Pages 주소에 `/lineage.html` 또는 `/job-lineage.html`을 붙여 접속합니다.

저장소의 `docs/index.html`과 `docs/privacy.en.html`은 개인정보 및 법적 안내 페이지입니다. 그래프는 별도 파일로 배포합니다.

## 문의 및 라이선스

- 개발자 [jhoon-dev](https://github.com/jhoon-dev)
- 문의 및 오류 제보 [GitHub Issues](https://github.com/jhoon-dev/lineage-canvas/issues)
- 개인정보 및 법적 안내 [한국어](https://jhoon-dev.github.io/lineage-canvas/?lang=ko) · [English](https://jhoon-dev.github.io/lineage-canvas/privacy.en.html)
- 프로젝트 [MIT 라이선스](LICENSE), Table Lineage에 포함된 SheetJS [Apache License 2.0](vendor/sheetjs/LICENSE)
