# AI-Based Football Player Future Potential Rating Prediction

**Course:** AI Application Development (AIAD, STAI2302), Jagran School of Artificial Intelligence, Jagran Lakecity University, Bhopal\
**Session:** 2026-27, B.Tech. Fifth Semester\
**Author:** Adhipatya Saxena (JLU ID: JLU09533, Roll No: 2024BTAIE001)

| Deliverable | File |
| :--- | :--- |
| Stage 1 report (problem definition) | [`Stage 1/Stage_1_Report_adhipatya_final.pdf`](Stage%201/Stage_1_Report_adhipatya_final.pdf) |
| Stage 2 report (data exploration, PCA, LDA) | [`Stage 2/AI project stage 2 report - final - adhipatya.pdf`](Stage%202/AI%20project%20stage%202%20report%20-%20final%20-%20adhipatya.pdf) |
| Stage 3 report (model comparison) | [`Stage 3/Stage3_Comparison_Football_Final (2).pdf`](Stage%203/Stage3_Comparison_Football_Final%20(2).pdf) |
| Stage 4 report (evaluation and synthesis) | [`Stage 4/Stage4_Evaluation_Report_Adhipatya_final.pdf`](Stage%204/Stage4_Evaluation_Report_Adhipatya_final.pdf) |
| Model notebook | [`Stage 3/stage-3-code.ipynb`](Stage%203/stage-3-code.ipynb) |
| Web application and MLOps system | [`MLOps Integration/`](MLOps%20Integration/) |
| Datasets (raw, processed, clean) | [`datasets/`](datasets/) (source: [Kaggle: Player Scores (Transfermarkt)](https://www.kaggle.com/datasets/davidcariboo/player-scores)) |

## Project Overview

This project uses machine learning to predict a professional football
player's **future potential rating**: `Outperforming`, `Average` or
`Underperforming`. The prediction is made from 14 player attributes such as
market value, matches played, goals, assists, position and league.

The project was built in stages: problem definition, data exploration and
cleaning, model comparison, and evaluation. The final model is served as an
application: a **Django** web app (ScoutIQ) calls a **FastAPI** model
service, and the training pipeline is versioned with **DVC**, tracked with
**MLflow**, orchestrated with **Airflow**, monitored with **Evidently AI**
and packaged with **Docker**.

## Problem Statement

Football clubs invest heavily in recruiting players, but judging a player's
future potential is slow and subjective. The goal is to build an AI system
that estimates a player's future potential from historical statistics, to
support three stakeholders:

-   **Football clubs**: estimate a player's potential before a transfer.
-   **Football scouts**: evaluate newly discovered players objectively.
-   **Player agents**: support transfer and contract negotiations.

**Target variable:** `Player_Future_Potential_Rating`

-   `Outperforming`: future potential score 70–100.
-   `Average`: future potential score 40–69.
-   `Underperforming`: future potential score 0–39.

## Dataset

The project uses the **Player Scores** dataset (Transfermarkt football data)
by David Cariboo on Kaggle:
<https://www.kaggle.com/datasets/davidcariboo/player-scores>.

The Kaggle dataset is a set of separate CSV files. Six of them were merged
into one player-level dataset (one row per player) in Stage 1:

| Kaggle file | What it contributes |
| :--- | :--- |
| `players.csv` | Profile: position, sub-position, foot, height, citizenship, current and highest market value |
| `appearances.csv` | Career totals: matches, minutes, goals, assists, yellow and red cards |
| `player_valuations.csv` | Market value history (value growth) |
| `transfers.csv` | Transfer count and transfer fees |
| `clubs.csv` | Club details: squad size, average age, stadium, foreigners |
| `competitions.csv` | League details: competition code, country, confederation |

| Dataset detail | Value |
| :--- | :--- |
| Total player records | 50,149 |
| Columns after merging | 71 (73 with the 2 target columns) |
| Columns after cleaning (Stage 2) | 44 |
| Input features used by the final model | 14 (9 numeric, 5 categorical) |
| `Average` players | 25,872 (51.6%) |
| `Underperforming` players | 16,508 (32.9%) |
| `Outperforming` players | 7,769 (15.5%) |
| Duplicate rows | 0 |

### Dataset files

The `datasets/` folder holds every version of the data (see
[`datasets/README.md`](datasets/README.md)):

| Folder | File | Rows × columns | Description |
| :--- | :--- | :--- | :--- |
| `datasets/raw/` | `merged_dataset.csv` | 50,149 × 71 | Six Kaggle files merged, one row per player |
| `datasets/processed/` | `merged_dataset_with_target_final.csv` | 50,149 × 73 | Merged data plus the target score and rating |
| `datasets/processed/` | `football_pca_dataset_80_percent.csv` | 50,149 × 11 | Exploratory PCA output (not used by the final model) |
| `datasets/clean/` | `football_players.csv` | 50,149 × 44 | **Final cleaned dataset** used to train the model |

The original Kaggle CSV files are not included because some are very large;
download them from the Kaggle link above.

### How the target was created

The Kaggle data has no "future potential" column, so one was created in
`Stage 1/abcd2.py`. Each player is ranked (as a percentile) on seven
statistics, and the ranks are combined with these weights:

| Statistic | Weight |
| :--- | :--- |
| Market value | 25% |
| Highest market value | 20% |
| Total goals | 15% |
| Total assists | 15% |
| Total minutes | 10% |
| International caps | 10% |
| Value growth | 5% |

The weighted score is scaled to 0–100
(`Player_Future_Potential_Score`) and then grouped into the three rating
classes above.

### Data preparation

-   Identifier, URL, image and metadata columns were removed, along with
    `total_market_value` (100% missing): 73 → 44 columns.
-   The text value `"Missing"` in `position` (586 rows) was converted to a
    real missing value.
-   Missing numeric values are filled with the median, and missing
    categories with the most frequent value, inside the model pipeline.
-   Outliers (for example, very high market values) were kept because they
    are real elite players.
-   Categorical features are one-hot encoded and numeric features are
    standardised, both inside the same scikit-learn pipeline.

## Project Workflow

### Stage 1: Problem Definition and Dataset

-   Defined the problem, objectives and stakeholders.
-   Merged six Kaggle CSV files into one player-level dataset.
-   Created the target score and rating (`abcd2.py`).

### Stage 2: Data Exploration and Cleaning

-   Data profiling and MIDIO checks (missing values, inconsistencies,
    duplicates, irrelevant variables, outliers).
-   Hypothesis test: attackers and defenders have significantly different
    potential scores (t-test, p < 0.05).
-   Exploratory data analysis: distributions, correlation heatmap and scatter
    plots.

### PCA and Scaling (exploratory)

-   21 numeric and 6 categorical features → 103 processed features after
    scaling and one-hot encoding.
-   PCA: 13 principal components keep 80.35% of the variance.
-   First LDA + Logistic Regression model: 77.24% accuracy.
-   PCA was explored only; the final model does not use it.

### Stage 3: Model Development and Comparison

-   Selected the 14 final input features.
-   Stratified 80/20 split: 40,119 training and 10,030 test players.
-   Compared LDA + Logistic Regression, Random Forest and Gradient Boosting,
    each tuned with cross-validated search.
-   Saved the best pipeline (preprocessing + Gradient Boosting) as
    `model.pkl`.

### Stage 4: Model Evaluation and Synthesis

-   Compared the models with two naive baselines.
-   Checked stability with 5-fold cross-validation.
-   Checked fairness across positions, age groups and confederations.
-   Mapped the results to the Stage 1 objectives.

### MLOps Integration and Application

-   Served the same Stage 3 model through FastAPI and the Django web app,
    and automated retraining and monitoring (see below).

## Results

| Model | Accuracy | Weighted F1 | Macro F1 | Balanced Accuracy |
| :--- | ---: | ---: | ---: | ---: |
| Baseline: always predict `Average` | 51.59% | 35.11% | 22.69% | 33.33% |
| Baseline: random guess by class share | 40.16% | 40.05% | 33.21% | 33.22% |
| LDA + Logistic Regression | 73.47% | 73.37% | 72.31% | 70.60% |
| Random Forest | 93.30% | 93.29% | 92.87% | 92.26% |
| **Gradient Boosting (selected)** | **93.59%** | **93.59%** | **93.38%** | **93.07%** |

-   **Stable:** 5-fold cross-validation gives 93.59% ± 0.05%; training
    accuracy 94.09% vs test 93.59%, so there is no overfitting.
-   **No extreme mistakes:** no `Underperforming` player is predicted as
    `Outperforming`, or the other way round.
-   **Most important input:** market value, followed by assists, goals and
    minutes.
-   **Known limitations:**
    -   The target is a formula, and 5 of its 7 statistics are also model
        inputs, so part of the high accuracy comes from the model learning
        that formula.
    -   The rating favours long careers and attacking players.
    -   See the Stage 4 report for the full bias analysis.

## Application and MLOps Integration

The final model is wrapped in a working system in `MLOps Integration/`:

| Tool | Role in the project |
| :--- | :--- |
| **FastAPI** | Model service: `/predict`, `/predict-partial`, `/health`, `/reload-model`, plus PDF and CSV prediction endpoints |
| **Django** (ScoutIQ) | Web app for scouts: login, prediction form, PDF report upload, CSV batch upload, prediction history; it calls FastAPI over HTTP |
| **DVC** | Versions the dataset and model; pipeline `validate_data → train → monitor` in `dvc.yaml` |
| **MLflow** | Logs every training run and registers the model `football-potential-gb` (best version has the alias `champion`) |
| **Evidently AI** | Data quality, data drift and model performance reports, plus drift on live Django inputs |
| **Airflow** | DAG `football_mlops_pipeline`: validate → train → monitor → check drift → reload FastAPI |
| **Docker** | Docker Compose runs MLflow, FastAPI, Django and Airflow as containers |

Users enter 14 player details in ScoutIQ (or upload a PDF report or a CSV
of many players). Django sends the details to FastAPI, which returns the
rating, and Django stores every prediction in its history.

## Project Folder Structure

``` text
AI-project-JLU/
│
├── Stage 1/                       # problem definition, dataset merging, target creation
│   ├── abcd2.py                   # creates the target score and rating
│   ├── merged_dataset.csv
│   ├── merged_dataset_with_target_final.csv
│   └── Stage_1_Report_adhipatya_final.pdf
│
├── Stage 2/                       # exploration, MIDIO, cleaning (73 → 44 columns)
│   ├── code file 1.ipynb … code file 4_new-2.ipynb
│   ├── cleaned_football_dataset_final.csv
│   ├── Stage-2-MIDIO-adhipatya (2).xlsx
│   └── AI project stage 2 report - final - adhipatya.pdf
│
├── PCA and Scaling/               # scaling, encoding and PCA (exploratory)
│
├── Stage 3/                       # model comparison
│   ├── stage-3-code.ipynb
│   ├── football_players.csv       # modelling dataset (50,149 × 44)
│   ├── model.pkl                  # final preprocessing + Gradient Boosting pipeline
│   └── model_comparison_updated.csv
│
├── Stage 4/                       # evaluation report, script and raw results
│   ├── Stage4_Evaluation_Report_Adhipatya_final.pdf
│   ├── stage4_evaluation.py
│   └── evaluation_results.json
│
├── MLOps Integration/
│   ├── fastapi-service/           # model API (app.py) and standalone web page
│   ├── django-scoutiq/            # ScoutIQ web application
│   ├── src/                       # validate_data.py, train.py, monitor.py
│   ├── airflow/                   # Airflow image and DAG
│   ├── docker/                    # MLflow image
│   ├── dvc.yaml, params.yaml      # DVC pipeline and parameters
│   └── docker-compose.yml
│
├── datasets/                      # every version of the data
│   ├── raw/                       # merged_dataset.csv
│   ├── processed/                 # + target columns; exploratory PCA output
│   ├── clean/                     # football_players.csv (final, used by the model)
│   └── README.md
│
└── README.md
```

Local virtual environments (`venv/`), the Django database, MLflow data and
Airflow logs are not included in the repository.

## Requirements

-   Python 3.13.5 (the version used in development)
-   Docker Desktop (for the full MLOps stack)
-   Scikit-learn 1.9.1, Pandas, NumPy, Joblib
-   FastAPI and Uvicorn (`MLOps Integration/fastapi-service/requirements.txt`)
-   Django and Django REST Framework (`MLOps Integration/django-scoutiq/requirements.txt`)
-   DVC 3.67.1, MLflow 3.16.1, Evidently 0.7.23 (`MLOps Integration/requirements-mlops.txt`)

The saved model was created with Scikit-learn 1.9.1. Use the same version
when loading `model.pkl`; a different version can cause warnings or errors.

## Installation and Setup

### 1. Clone the project

``` powershell
git clone https://github.com/adhipatya25/AI-project-JLU.git
cd AI-project-JLU
```

### 2. Restore the DVC-tracked dataset

In `MLOps Integration/`, the dataset and `model.pkl` are tracked by DVC
instead of Git. Copy the dataset from Stage 3 (it is the same file):

``` powershell
Copy-Item "Stage 3\football_players.csv" "MLOps Integration\data\football_players.csv"
```

### 3. Option A: run everything with Docker (recommended)

``` powershell
cd "MLOps Integration"
docker compose --profile pipeline up -d --build
```

| Service | Address |
| :--- | :--- |
| ScoutIQ web app (Django) | <http://localhost:8001> |
| FastAPI docs | <http://localhost:8000/docs> |
| MLflow | <http://localhost:5000> |
| Airflow (trigger `football_mlops_pipeline`) | <http://localhost:8080> |

Stop everything with `docker compose --profile pipeline down`.

### 4. Option B: run the web app without Docker

``` powershell
# Terminal 1: FastAPI model service (port 8000)
cd "MLOps Integration\fastapi-service"
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
.\venv\Scripts\python -m uvicorn app:app --port 8000

# Terminal 2: Django ScoutIQ (port 8001)
cd "MLOps Integration\django-scoutiq"
python -m venv venv
.\venv\Scripts\pip install -r requirements.txt
.\venv\Scripts\python manage.py migrate
.\venv\Scripts\python manage.py runserver 8001
```

FastAPI needs `fastapi-service\model.pkl`. On a fresh clone, copy it from
`Stage 3\model.pkl` or run the DVC pipeline (next section).

### 5. Reproduce the training pipeline (DVC + MLflow + Evidently)

``` powershell
cd "MLOps Integration"
python -m venv venv
.\venv\Scripts\pip install -r requirements-mlops.txt
docker compose up -d mlflow        # MLflow must be running
.\venv\Scripts\dvc repro           # validate_data -> train -> monitor
.\venv\Scripts\dvc metrics show
```

This retrains the same Gradient Boosting model (all random states are fixed
at 42) and writes the Evidently reports to `reports/`.

## Important Notes

-   Keep `Stage 3/football_players.csv` and `Stage 3/model.pkl` in place; the
    MLOps setup restores from them.
-   Run Docker Compose from inside `MLOps Integration/`.
-   The native and Docker versions of Django share the same database file;
    run only one of them at a time.
-   This is a local demonstration setup: Django uses its development server,
    and Airflow runs in standalone mode without a login.
-   Predictions are estimates from historical data. The tool should support,
    not replace, a scout's judgement.

## Future Scope

-   Validate the rating against real future outcomes, for example market
    value two seasons later, instead of a formula-based target.
-   Add age and position-adjusted features to reduce the bias against young
    players and goalkeepers.
-   Set up remote DVC storage and a scheduled Airflow run.
-   Deploy the web app to the cloud with production settings.

## Author

**Adhipatya Saxena**\
JLU ID: JLU09533 | Roll No: 2024BTAIE001\
B.Tech Artificial Intelligence, Jagran Lakecity University, Bhopal

## References

-   D. Cariboo, "Player Scores (Transfermarkt football data)," Kaggle.
    <https://www.kaggle.com/datasets/davidcariboo/player-scores>
-   F. Pedregosa et al., "Scikit-learn: Machine learning in Python,"
    *Journal of Machine Learning Research*, vol. 12, pp. 2825–2830, 2011.
-   M. Zaharia et al., "Accelerating the machine learning lifecycle with
    MLflow," *IEEE Data Engineering Bulletin*, vol. 41, no. 4, 2018.
-   DVC: Data Version Control. <https://dvc.org>
-   Evidently AI. <https://www.evidentlyai.com>
-   Apache Airflow. <https://airflow.apache.org>
-   FastAPI. <https://fastapi.tiangolo.com> and Django. <https://www.djangoproject.com>

**AI tools acknowledgement:** Generative AI coding assistants (Antigravity/Gemini
and Claude Code) were used
as productivity aids for brainstorming, integration code and documentation.
All modelling decisions, experiments, evaluations and final deliverables
were checked and run on the project's own code and data.
