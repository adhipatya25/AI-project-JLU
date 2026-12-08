# Datasets

All files come from the Kaggle **Player Scores** dataset (Transfermarkt football
data): <https://www.kaggle.com/datasets/davidcariboo/player-scores>. Kaggle
provides it as several separate CSV files; they are not stored here because
some are very large (for example `appearances.csv`). Download them from Kaggle
if you need the originals.

| Folder | File | Rows × columns | What it is |
| :--- | :--- | :--- | :--- |
| `raw/` | `merged_dataset.csv` | 50,149 × 71 | Six Kaggle files (`players`, `appearances`, `player_valuations`, `transfers`, `clubs`, `competitions`) merged into one row per player (Stage 1). No target yet. |
| `processed/` | `merged_dataset_with_target_final.csv` | 50,149 × 73 | Raw data plus the two target columns `Player_Future_Potential_Score` (0–100) and `Player_Future_Potential_Rating`, created by `Stage 1/abcd2.py`. |
| `processed/` | `football_pca_dataset_80_percent.csv` | 50,149 × 11 | Output of the exploratory "PCA and Scaling" step: 9 principal components (`PC1`–`PC9`, about 80% of the variance) plus the two target columns. Not used by the final model. |
| `clean/` | `football_players.csv` | 50,149 × 44 | **Final dataset.** Cleaned in Stage 2 (ID, URL, metadata and empty columns removed). Used to train and evaluate the final Gradient Boosting model. |

Flow: `raw` → add target → `processed` → clean (73 → 44 columns) → `clean`.

These are copies for easy access. The stage folders keep their own copies
because the notebooks and the MLOps pipeline read them from there:
`clean/football_players.csv` is identical to `Stage 2/cleaned_football_dataset_final.csv`,
`Stage 3/football_players.csv` and `MLOps Integration/data/football_players.csv`.
