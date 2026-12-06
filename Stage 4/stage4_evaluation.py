"""Stage 4 evaluation evidence for the report (Stage 3 venv, Stage 3 model and data)."""
import json, sys, warnings
import joblib, numpy as np, pandas as pd
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.metrics import (accuracy_score, f1_score, balanced_accuracy_score,
                             classification_report, confusion_matrix)
from sklearn.dummy import DummyClassifier
warnings.filterwarnings("ignore")

# usage: python stage4_evaluation.py "<path to Stage 3 folder>"
S3 = sys.argv[1]
m = joblib.load(S3 + r"\model.pkl")
df = pd.read_csv(S3 + r"\football_players.csv")
df["position"] = df["position"].replace("Missing", np.nan)
feats = list(m.feature_names_in_)
y = df["Player_Future_Potential_Rating"]
idx_tr, idx_te = train_test_split(df.index, test_size=0.2, random_state=42, stratify=y)
Xtr, Xte, ytr, yte = df.loc[idx_tr, feats], df.loc[idx_te, feats], y[idx_tr], y[idx_te]
pred = pd.Series(m.predict(Xte), index=idx_te)
out = {}

# baselines
for strat in ("most_frequent", "stratified"):
    d = DummyClassifier(strategy=strat, random_state=42).fit(Xtr, ytr); p = d.predict(Xte)
    out[f"baseline_{strat}"] = dict(acc=accuracy_score(yte, p), f1w=f1_score(yte, p, average="weighted"),
                                     f1m=f1_score(yte, p, average="macro"), bal=balanced_accuracy_score(yte, p))
out["gb_test"] = dict(acc=accuracy_score(yte, pred), f1w=f1_score(yte, pred, average="weighted"),
                      f1m=f1_score(yte, pred, average="macro"), bal=balanced_accuracy_score(yte, pred))
out["gb_train_acc"] = accuracy_score(ytr, m.predict(Xtr))
out["per_class"] = classification_report(yte, pred, output_dict=True)
labels = ["Underperforming", "Average", "Outperforming"]
out["cm"] = confusion_matrix(yte, pred, labels=labels).tolist()

# 5-fold CV stability on the training split (same pipeline, refit per fold)
from sklearn.base import clone
cv = cross_val_score(clone(m), Xtr, ytr, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring="accuracy", n_jobs=-1)
out["cv5"] = dict(mean=cv.mean(), std=cv.std(), folds=cv.round(4).tolist())

# subgroup (fairness) analysis on test set
te = df.loc[idx_te].copy(); te["pred"] = pred; te["ok"] = te["pred"] == te["Player_Future_Potential_Rating"]
dob = pd.to_datetime(te["date_of_birth"], errors="coerce")
te["age"] = ((pd.Timestamp("2026-01-01") - dob).dt.days / 365.25)
te["age_group"] = pd.cut(te["age"], [0, 21, 25, 30, 100], labels=["<=21", "22-25", "26-30", "31+"])
def grp(col):
    g = te.groupby(col, observed=True)
    return pd.DataFrame({"n": g.size(), "acc": g["ok"].mean().round(4),
                         "pred_out_%": g["pred"].apply(lambda s: (s == "Outperforming").mean()).round(4),
                         "true_under_%": g["Player_Future_Potential_Rating"].apply(lambda s: (s == "Underperforming").mean()).round(4)})
for c in ("position", "confederation", "age_group", "foot"):
    out[f"grp_{c}"] = grp(c).reset_index().to_dict("records")
# label vs age on the FULL dataset (target-definition bias)
dfa = df.copy(); dfa["age"] = ((pd.Timestamp("2026-01-01") - pd.to_datetime(dfa["date_of_birth"], errors="coerce")).dt.days / 365.25)
dfa["age_group"] = pd.cut(dfa["age"], [0, 21, 25, 30, 100], labels=["<=21", "22-25", "26-30", "31+"])
out["label_by_age_full"] = pd.crosstab(dfa["age_group"], dfa["Player_Future_Potential_Rating"], normalize="index").round(3).reset_index().to_dict("records")
out["age_missing"] = int(dfa["age"].isna().sum())
print(json.dumps(out, indent=1, default=str))
