"""
Simple notebook generator - runs as a standalone script.
Each notebook is defined via cell lists and saved.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell

ROOT   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_DIR = os.path.join(ROOT, "notebooks")


def nb(cells):
    n = new_notebook()
    n.cells = cells
    n.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"}
    }
    return n


def save(notebook, name):
    path = os.path.join(NB_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        nbformat.write(notebook, f)
    print(f"  Saved {name}")


def md(text): return new_markdown_cell(text)
def code(text): return new_code_cell(text)


# ---------------------------------------------------------------------------
# 04 - Data Relationships
# ---------------------------------------------------------------------------
save(nb([
    md("# 04 - Data Relationships and JobRole to O*NET-SOC Crosswalk"),
    code(
        "import pandas as pd\n"
        "import numpy as np\n"
        "import os, json, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "try:\n"
        "    from thefuzz import process as fuzz_process, fuzz\n"
        "    FUZZY_OK = True\n"
        "except ImportError:\n"
        "    FUZZY_OK = False\n"
        "    print('WARNING: thefuzz not available')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "DOCS      = os.path.join(ROOT, 'docs')\n"
        "os.makedirs(DOCS, exist_ok=True)\n"
        "\n"
        "emp = pd.read_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'))\n"
        "occ = pd.read_csv(os.path.join(PROCESSED, 'occupation_master.csv'))\n"
        "\n"
        "job_roles = sorted(emp['JobRole'].unique().tolist())\n"
        "print(f'IBM HR JobRoles ({len(job_roles)}):', job_roles)\n"
        "print(f'O*NET titles available: {len(occ)}')\n"
    ),
    code(
        "MANUAL_CROSSWALK = [\n"
        "    {'JobRole': 'Sales Executive',        'O*NET-SOC Code': '41-3099.00', 'Title': 'Sales Representatives, Services, All Other',                                                                'match_method': 'manual', 'confidence': 0.82},\n"
        "    {'JobRole': 'Research Scientist',     'O*NET-SOC Code': '19-1099.00', 'Title': 'Life Scientists, All Other',                                                                               'match_method': 'manual', 'confidence': 0.78},\n"
        "    {'JobRole': 'Laboratory Technician',  'O*NET-SOC Code': '19-4099.00', 'Title': 'Life, Physical, and Social Science Technicians, All Other',                                               'match_method': 'manual', 'confidence': 0.85},\n"
        "    {'JobRole': 'Manufacturing Director', 'O*NET-SOC Code': '11-3051.00', 'Title': 'Industrial Production Managers',                                                                          'match_method': 'manual', 'confidence': 0.80},\n"
        "    {'JobRole': 'Healthcare Representative','O*NET-SOC Code': '11-9111.00','Title': 'Medical and Health Services Managers',                                                                   'match_method': 'manual', 'confidence': 0.72},\n"
        "    {'JobRole': 'Manager',                'O*NET-SOC Code': '11-1021.00', 'Title': 'General and Operations Managers',                                                                         'match_method': 'manual', 'confidence': 0.88},\n"
        "    {'JobRole': 'Sales Representative',   'O*NET-SOC Code': '41-4012.00', 'Title': 'Sales Representatives, Wholesale and Manufacturing, Except Technical and Scientific Products',           'match_method': 'manual', 'confidence': 0.85},\n"
        "    {'JobRole': 'Research Director',      'O*NET-SOC Code': '11-9121.00', 'Title': 'Natural Sciences Managers',                                                                               'match_method': 'manual', 'confidence': 0.75},\n"
        "    {'JobRole': 'Human Resources',        'O*NET-SOC Code': '13-1071.00', 'Title': 'Human Resources Specialists',                                                                             'match_method': 'manual', 'confidence': 0.92},\n"
        "]\n"
        "\n"
        "crosswalk_df = pd.DataFrame(MANUAL_CROSSWALK)\n"
        "print('Crosswalk:')\n"
        "print(crosswalk_df.to_string(index=False))\n"
    ),
    code(
        "if FUZZY_OK:\n"
        "    occ_titles = occ['Title'].tolist()\n"
        "    print('\\nFuzzy validation:')\n"
        "    for _, row in crosswalk_df.iterrows():\n"
        "        best, score = fuzz_process.extractOne(row['JobRole'], occ_titles, scorer=fuzz.token_sort_ratio)\n"
        "        print(f\"  {row['JobRole']:30s} -> fuzzy: '{best}' ({score}) | manual: '{row['Title']}'\")\n"
    ),
    code(
        "valid_codes = set(occ['O*NET-SOC Code'].tolist())\n"
        "missing = crosswalk_df[~crosswalk_df['O*NET-SOC Code'].isin(valid_codes)]\n"
        "if len(missing):\n"
        "    print('WARNING SOC codes not in occupation_master:')\n"
        "    print(missing[['JobRole','O*NET-SOC Code']].to_string())\n"
        "else:\n"
        "    print('All O*NET-SOC codes validated.')\n"
        "\n"
        "out_path = os.path.join(PROCESSED, 'jobrole_to_onetsoc_mapping.csv')\n"
        "crosswalk_df.to_csv(out_path, index=False)\n"
        "print(f'Saved: {out_path}')\n"
        "\n"
        "print('\\nSpot-check:')\n"
        "for role in ['Human Resources', 'Research Scientist', 'Sales Executive']:\n"
        "    row = crosswalk_df[crosswalk_df['JobRole'] == role].iloc[0]\n"
        "    occ_row = occ[occ['O*NET-SOC Code'] == row['O*NET-SOC Code']]\n"
        "    if len(occ_row):\n"
        "        desc = occ_row.iloc[0]['Description'][:100]\n"
        "        print(f\"  {role}: {row['O*NET-SOC Code']} | {desc}...\")\n"
    ),
    code(
        "DATA_REL = (\n"
        "    '# Data Relationships\\n\\n'\n"
        "    '## Table-to-Table Relationships\\n\\n'\n"
        "    '### 1. employee_attrition_processed.csv <-> occupation_master.csv\\n'\n"
        "    '- Join via: jobrole_to_onetsoc_mapping.csv (JobRole -> O*NET-SOC Code)\\n'\n"
        "    '- Cardinality: Many-to-One\\n\\n'\n"
        "    '### 2. occupation_master.csv <-> essential_skills_processed.csv\\n'\n"
        "    '- Join key: O*NET-SOC Code | Cardinality: One-to-Many\\n\\n'\n"
        "    '### 3. occupation_master.csv <-> software_skills_processed.csv\\n'\n"
        "    '- Join key: O*NET-SOC Code | Cardinality: One-to-Many\\n\\n'\n"
        "    '## Engagement Data Substitution\\n'\n"
        "    'No separate engagement file exists. Six proxy columns used:\\n'\n"
        "    'EnvironmentSatisfaction, JobSatisfaction, RelationshipSatisfaction,\\n'\n"
        "    'JobInvolvement, WorkLifeBalance, PerformanceRating (all 1-4 scale).\\n\\n'\n"
        "    '## Essential Skills Threshold\\n'\n"
        "    'Scale ID: IM (Importance 1-5). Threshold: Data Value >= 3.0 = required.\\n\\n'\n"
        "    '## Relationship Diagram\\n'\n"
        "    '```\\n'\n"
        "    'employee_attrition_processed.csv\\n'\n"
        "    '  | JobRole -> via jobrole_to_onetsoc_mapping.csv\\n'\n"
        "    '  +-> occupation_master.csv\\n'\n"
        "    '       +-> essential_skills_processed.csv (IM >= 3.0)\\n'\n"
        "    '       +-> software_skills_processed.csv\\n'\n"
        "    '```\\n\\n'\n"
        "    '## No Employee-Level Skill Data\\n'\n"
        "    'employee_skills.csv is SYNTHETIC placeholder MVP data.\\n'\n"
        "    'Replace with real records before production.\\n'\n"
        ")\n"
        "\n"
        "DOCS = os.path.join(os.path.abspath(os.path.join(os.getcwd(), '..')), 'docs')\n"
        "os.makedirs(DOCS, exist_ok=True)\n"
        "with open(os.path.join(DOCS, 'data_relationships.md'), 'w', encoding='utf-8') as fh:\n"
        "    fh.write(DATA_REL)\n"
        "print('Saved: docs/data_relationships.md')\n"
    ),
]), "04_data_relationships.ipynb")


# ---------------------------------------------------------------------------
# 05 - Feature Engineering
# ---------------------------------------------------------------------------
save(nb([
    md("# 05 - Feature Engineering\n\nEncode categoricals, engineer 4 named features (each with stated business reason), save."),
    code(
        "import pandas as pd\n"
        "import numpy as np\n"
        "import os, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "df = pd.read_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'))\n"
        "print(f'Loaded: {df.shape}')\n"
        "print(list(df.columns))\n"
    ),
    code(
        "# Drop leaky or ID columns\n"
        "LEAK_COLS = ['EmployeeNumber', 'Attrition', 'OverTime']\n"
        "df = df.drop(columns=[c for c in LEAK_COLS if c in df.columns])\n"
        "\n"
        "# FEATURE 1: income_per_year_at_company\n"
        "# Reason: underpaid long-timers are a known attrition risk\n"
        "df['income_per_year_at_company'] = np.where(\n"
        "    df['YearsAtCompany'] > 0,\n"
        "    df['MonthlyIncome'] / df['YearsAtCompany'],\n"
        "    df['MonthlyIncome']\n"
        ")\n"
        "\n"
        "# FEATURE 2: promo_gap (alias of YearsSinceLastPromotion)\n"
        "# Reason: stagnation -> flight risk\n"
        "df['promo_gap'] = df['YearsSinceLastPromotion']\n"
        "\n"
        "# FEATURE 3: composite_satisfaction\n"
        "# Reason: single holistic engagement signal from 4 satisfaction dimensions\n"
        "df['composite_satisfaction'] = df[['JobSatisfaction','EnvironmentSatisfaction',\n"
        "                                    'RelationshipSatisfaction','WorkLifeBalance']].mean(axis=1)\n"
        "\n"
        "# FEATURE 4: experience_ratio (YearsAtCompany / TotalWorkingYears)\n"
        "# Reason: high ratio = more embedded = lower flight risk\n"
        "df['experience_ratio'] = np.where(\n"
        "    df['TotalWorkingYears'] > 0,\n"
        "    df['YearsAtCompany'] / df['TotalWorkingYears'],\n"
        "    0.0\n"
        ")\n"
        "\n"
        "print('Engineered features:')\n"
        "print(df[['income_per_year_at_company','promo_gap','composite_satisfaction','experience_ratio']].describe())\n"
    ),
    code(
        "from sklearn.preprocessing import LabelEncoder\n"
        "\n"
        "cat_cols = df.select_dtypes(include='object').columns.tolist()\n"
        "print(f'Encoding categoricals: {cat_cols}')\n"
        "\n"
        "le = LabelEncoder()\n"
        "for col in cat_cols:\n"
        "    df[col + '_enc'] = le.fit_transform(df[col].astype(str))\n"
        "df = df.drop(columns=cat_cols)\n"
        "\n"
        "y = df['Attrition_Binary']\n"
        "X = df.drop(columns=['Attrition_Binary'])\n"
        "print(f'Features: {X.shape}  Target: {y.value_counts().to_dict()}')\n"
        "\n"
        "feat_df = X.copy()\n"
        "feat_df['Attrition_Binary'] = y\n"
        "out = os.path.join(PROCESSED, 'features_engineered.csv')\n"
        "feat_df.to_csv(out, index=False)\n"
        "print(f'Saved: {out}')\n"
    ),
]), "05_feature_engineering.ipynb")


# ---------------------------------------------------------------------------
# 06 - Baseline Model
# ---------------------------------------------------------------------------
save(nb([
    md("# 06 - Baseline Model: Logistic Regression\n\nAccuracy is NOT the primary metric. Focus on Precision, Recall, F1, ROC-AUC."),
    code(
        "import pandas as pd, numpy as np, os, json, warnings\n"
        "import matplotlib; matplotlib.use('Agg')\n"
        "import matplotlib.pyplot as plt\n"
        "from sklearn.linear_model import LogisticRegression\n"
        "from sklearn.model_selection import train_test_split\n"
        "from sklearn.preprocessing import StandardScaler\n"
        "from sklearn.pipeline import Pipeline\n"
        "from sklearn.metrics import (classification_report, roc_auc_score,\n"
        "                             roc_curve, f1_score, precision_score, recall_score)\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "MODELS    = os.path.join(ROOT, 'models', 'v1')\n"
        "os.makedirs(MODELS, exist_ok=True)\n"
        "\n"
        "feat_df = pd.read_csv(os.path.join(PROCESSED, 'features_engineered.csv'))\n"
        "X = feat_df.drop(columns=['Attrition_Binary'])\n"
        "y = feat_df['Attrition_Binary']\n"
        "\n"
        "X_train, X_test, y_train, y_test = train_test_split(\n"
        "    X, y, test_size=0.2, random_state=42, stratify=y)\n"
        "print(f'Train: {X_train.shape}  Test: {X_test.shape}')\n"
        "print(f'Attrition rate Train={y_train.mean():.3f} Test={y_test.mean():.3f}')\n"
    ),
    code(
        "pipe = Pipeline([\n"
        "    ('scaler', StandardScaler()),\n"
        "    ('model', LogisticRegression(class_weight='balanced', max_iter=1000,\n"
        "                                  random_state=42, solver='lbfgs'))\n"
        "])\n"
        "pipe.fit(X_train, y_train)\n"
        "y_pred  = pipe.predict(X_test)\n"
        "y_proba = pipe.predict_proba(X_test)[:, 1]\n"
        "\n"
        "prec = precision_score(y_test, y_pred, zero_division=0)\n"
        "rec  = recall_score(y_test, y_pred, zero_division=0)\n"
        "f1   = f1_score(y_test, y_pred, zero_division=0)\n"
        "roc  = roc_auc_score(y_test, y_proba)\n"
        "\n"
        "print(f'Precision : {prec:.4f}')\n"
        "print(f'Recall    : {rec:.4f}')\n"
        "print(f'F1        : {f1:.4f}')\n"
        "print(f'ROC-AUC   : {roc:.4f}')\n"
        "print()\n"
        "print(classification_report(y_test, y_pred, target_names=['Stay','Attrition']))\n"
    ),
    code(
        "fpr, tpr, _ = roc_curve(y_test, y_proba)\n"
        "fig, ax = plt.subplots(figsize=(7,5))\n"
        "ax.plot(fpr, tpr, label=f'LR ROC-AUC={roc:.3f}', color='steelblue', lw=2)\n"
        "ax.plot([0,1],[0,1],'k--', lw=1, label='Random')\n"
        "ax.set(xlabel='FPR', ylabel='TPR', title='Baseline LR ROC Curve')\n"
        "ax.legend(); ax.grid(alpha=0.3)\n"
        "plt.tight_layout()\n"
        "plot_path = os.path.join(MODELS, 'baseline_lr_roc.png')\n"
        "plt.savefig(plot_path, dpi=120); plt.close()\n"
        "print(f'ROC curve saved: {plot_path}')\n"
        "\n"
        "with open(os.path.join(MODELS, 'baseline_metrics.json'), 'w') as fh:\n"
        "    json.dump({'algorithm':'LogisticRegression','precision':round(prec,4),\n"
        "               'recall':round(rec,4),'f1':round(f1,4),'roc_auc':round(roc,4)}, fh, indent=2)\n"
        "print('Baseline metrics saved.')\n"
    ),
]), "06_baseline_model.ipynb")


# ---------------------------------------------------------------------------
# 07 - Model Comparison
# ---------------------------------------------------------------------------
save(nb([
    md("# 07 - Model Comparison (LR vs RF vs XGBoost)\n\nWinner chosen by Recall — false negatives cost more in attrition prediction."),
    code(
        "import pandas as pd, numpy as np, os, json, warnings\n"
        "import matplotlib; matplotlib.use('Agg')\n"
        "import matplotlib.pyplot as plt\n"
        "import joblib\n"
        "from sklearn.linear_model import LogisticRegression\n"
        "from sklearn.ensemble import RandomForestClassifier\n"
        "from xgboost import XGBClassifier\n"
        "from sklearn.model_selection import train_test_split\n"
        "from sklearn.preprocessing import StandardScaler\n"
        "from sklearn.pipeline import Pipeline\n"
        "from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "MODELS    = os.path.join(ROOT, 'models')\n"
        "os.makedirs(os.path.join(MODELS, 'v1'), exist_ok=True)\n"
        "\n"
        "feat_df = pd.read_csv(os.path.join(PROCESSED, 'features_engineered.csv'))\n"
        "X = feat_df.drop(columns=['Attrition_Binary'])\n"
        "y = feat_df['Attrition_Binary']\n"
        "\n"
        "X_train, X_test, y_train, y_test = train_test_split(\n"
        "    X, y, test_size=0.2, random_state=42, stratify=y)\n"
        "print(f'Train: {X_train.shape}  Test: {X_test.shape}')\n"
    ),
    code(
        "spw = float((y_train==0).sum() / (y_train==1).sum())\n"
        "\n"
        "models = {\n"
        "    'LogisticRegression': Pipeline([\n"
        "        ('scaler', StandardScaler()),\n"
        "        ('model', LogisticRegression(class_weight='balanced', max_iter=1000, random_state=42))\n"
        "    ]),\n"
        "    'RandomForest': Pipeline([\n"
        "        ('scaler', StandardScaler()),\n"
        "        ('model', RandomForestClassifier(n_estimators=200, class_weight='balanced',\n"
        "                                          random_state=42, n_jobs=-1))\n"
        "    ]),\n"
        "    'XGBoost': Pipeline([\n"
        "        ('scaler', StandardScaler()),\n"
        "        ('model', XGBClassifier(n_estimators=200, max_depth=4, learning_rate=0.05,\n"
        "                                 scale_pos_weight=spw, random_state=42,\n"
        "                                 eval_metric='logloss', verbosity=0))\n"
        "    ]),\n"
        "}\n"
        "\n"
        "results, fitted = [], {}\n"
        "for name, pipe in models.items():\n"
        "    pipe.fit(X_train, y_train)\n"
        "    fitted[name] = pipe\n"
        "    yp    = pipe.predict(X_test)\n"
        "    yprob = pipe.predict_proba(X_test)[:, 1]\n"
        "    results.append({\n"
        "        'Model':     name,\n"
        "        'Precision': round(precision_score(y_test, yp, zero_division=0), 4),\n"
        "        'Recall':    round(recall_score(y_test, yp, zero_division=0), 4),\n"
        "        'F1':        round(f1_score(y_test, yp, zero_division=0), 4),\n"
        "        'ROC_AUC':   round(roc_auc_score(y_test, yprob), 4),\n"
        "    })\n"
        "    print(f'{name}: {results[-1]}')\n"
        "\n"
        "metrics_df = pd.DataFrame(results).set_index('Model')\n"
        "print('\\nComparison Table:')\n"
        "print(metrics_df.to_string())\n"
    ),
    code(
        "winner_name = metrics_df['Recall'].idxmax()\n"
        "print(f'WINNER: {winner_name}')\n"
        "print('Rationale: false negatives cost more than false positives in attrition')\n"
        "\n"
        "metrics_df.reset_index().to_csv(os.path.join(PROCESSED, 'model_comparison.csv'), index=False)\n"
        "\n"
        "joblib.dump(fitted[winner_name], os.path.join(MODELS, 'v1', 'attrition_pipeline.joblib'))\n"
        "for name, pipe in fitted.items():\n"
        "    joblib.dump(pipe, os.path.join(MODELS, 'v1', f'{name.lower()}_pipeline.joblib'))\n"
        "\n"
        "X_test.to_csv(os.path.join(PROCESSED, 'X_test.csv'), index=False)\n"
        "y_test.to_csv(os.path.join(PROCESSED, 'y_test.csv'), index=False)\n"
        "X_train.to_csv(os.path.join(PROCESSED, 'X_train.csv'), index=False)\n"
        "y_train.to_csv(os.path.join(PROCESSED, 'y_train.csv'), index=False)\n"
        "\n"
        "winner_info = {\n"
        "    'winner':  winner_name,\n"
        "    'recall':  float(metrics_df.loc[winner_name, 'Recall']),\n"
        "    'f1':      float(metrics_df.loc[winner_name, 'F1']),\n"
        "    'roc_auc': float(metrics_df.loc[winner_name, 'ROC_AUC']),\n"
        "}\n"
        "with open(os.path.join(MODELS, 'v1', 'winner_info.json'), 'w') as fh:\n"
        "    json.dump(winner_info, fh, indent=2)\n"
        "print('Pipeline and splits saved.')\n"
    ),
    code(
        "fig, ax = plt.subplots(figsize=(9,5))\n"
        "metrics_df[['Precision','Recall','F1','ROC_AUC']].plot(\n"
        "    kind='bar', ax=ax, color=['#4e79a7','#e15759','#59a14f','#f28e2b'],\n"
        "    width=0.7, edgecolor='white')\n"
        "ax.set_title('Model Comparison - Attrition Prediction')\n"
        "ax.set_ylabel('Score'); ax.set_ylim(0, 1.05)\n"
        "ax.legend(loc='lower right'); ax.grid(axis='y', alpha=0.3)\n"
        "plt.xticks(rotation=0); plt.tight_layout()\n"
        "chart_path = os.path.join(MODELS, 'v1', 'model_comparison_chart.png')\n"
        "plt.savefig(chart_path, dpi=120); plt.close()\n"
        "print(f'Chart saved: {chart_path}')\n"
    ),
]), "07_model_comparison.ipynb")


# ---------------------------------------------------------------------------
# 08 - SHAP Explainability
# ---------------------------------------------------------------------------
save(nb([
    md("# 08 - Model Explainability (SHAP)\n\nGlobal summary + local force plot for highest-risk employee."),
    code(
        "import pandas as pd, numpy as np, os, json, warnings\n"
        "import matplotlib; matplotlib.use('Agg')\n"
        "import matplotlib.pyplot as plt\n"
        "import joblib, shap\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "MODELS    = os.path.join(ROOT, 'models', 'v1')\n"
        "\n"
        "with open(os.path.join(MODELS, 'winner_info.json')) as fh:\n"
        "    winner_info = json.load(fh)\n"
        "winner_name = winner_info['winner']\n"
        "print(f'Winner model: {winner_name}')\n"
        "\n"
        "pipeline = joblib.load(os.path.join(MODELS, 'attrition_pipeline.joblib'))\n"
        "X_test   = pd.read_csv(os.path.join(PROCESSED, 'X_test.csv'))\n"
        "X_train  = pd.read_csv(os.path.join(PROCESSED, 'X_train.csv'))\n"
        "y_test   = pd.read_csv(os.path.join(PROCESSED, 'y_test.csv')).iloc[:,0]\n"
    ),
    code(
        "scaler = pipeline.named_steps['scaler']\n"
        "model  = pipeline.named_steps['model']\n"
        "X_test_scaled  = scaler.transform(X_test)\n"
        "X_train_scaled = scaler.transform(X_train)\n"
        "\n"
        "model_type = type(model).__name__\n"
        "print(f'Model type: {model_type}')\n"
        "\n"
        "if any(t in model_type for t in ['XGB','Forest','Gradient','Tree']):\n"
        "    explainer   = shap.TreeExplainer(model)\n"
        "    shap_values = explainer.shap_values(X_test_scaled)\n"
        "    if isinstance(shap_values, list):\n"
        "        sv = shap_values[1]\n"
        "    elif hasattr(shap_values, 'ndim') and shap_values.ndim == 3:\n"
        "        sv = shap_values[:,:,1]\n"
        "    else:\n"
        "        sv = shap_values\n"
        "    print('Using TreeExplainer')\n"
        "else:\n"
        "    explainer = shap.LinearExplainer(model, X_train_scaled,\n"
        "                                      feature_perturbation='interventional')\n"
        "    sv = explainer.shap_values(X_test_scaled)\n"
        "    print('Using LinearExplainer')\n"
        "\n"
        "print(f'SHAP values shape: {np.array(sv).shape}')\n"
    ),
    code(
        "fig, ax = plt.subplots(figsize=(10, 7))\n"
        "shap.summary_plot(sv, X_test, feature_names=X_test.columns.tolist(),\n"
        "                  plot_type='bar', max_display=15, show=False)\n"
        "plt.title(f'SHAP Global Feature Importance - {winner_name}')\n"
        "plt.tight_layout()\n"
        "global_path = os.path.join(MODELS, 'shap_global_summary.png')\n"
        "plt.savefig(global_path, dpi=120, bbox_inches='tight'); plt.close()\n"
        "print(f'Global summary plot saved: {global_path}')\n"
    ),
    code(
        "proba = pipeline.predict_proba(X_test)[:,1]\n"
        "idx   = int(np.argmax(proba))\n"
        "print(f'Highest-risk index: {idx} | prob={proba[idx]:.4f} | actual={y_test.iloc[idx]}')\n"
        "\n"
        "employee_shap = np.array(sv)[idx]\n"
        "sorted_idx    = np.argsort(np.abs(employee_shap))[::-1]\n"
        "top3 = [(X_test.columns[i], employee_shap[i], X_test.iloc[idx,i]) for i in sorted_idx[:3]]\n"
        "\n"
        "print('\\nTop 3 contributing factors:')\n"
        "for feat, sv_val, raw_val in top3:\n"
        "    direction = 'RAISES risk' if sv_val > 0 else 'LOWERS risk'\n"
        "    print(f'  {feat:40s}  SHAP={sv_val:+.4f}  value={raw_val:.2f}  -> {direction}')\n"
        "\n"
        "fig, ax = plt.subplots(figsize=(10,6))\n"
        "labels = [X_test.columns[i] for i in sorted_idx[:10]]\n"
        "values = [employee_shap[i] for i in sorted_idx[:10]]\n"
        "colors = ['#e15759' if v > 0 else '#4e79a7' for v in values]\n"
        "ax.barh(labels[::-1], values[::-1], color=colors[::-1], edgecolor='white')\n"
        "ax.axvline(0, color='black', lw=0.8)\n"
        "ax.set_xlabel('SHAP Value (impact on attrition probability)')\n"
        "ax.set_title(f'Local SHAP - Highest-Risk Employee (idx={idx})')\n"
        "ax.grid(axis='x', alpha=0.3)\n"
        "plt.tight_layout()\n"
        "local_path = os.path.join(MODELS, 'shap_local_force.png')\n"
        "plt.savefig(local_path, dpi=120, bbox_inches='tight'); plt.close()\n"
        "print(f'Local force plot saved: {local_path}')\n"
    ),
]), "08_model_explainability.ipynb")


# ---------------------------------------------------------------------------
# 09 - Model Versioning
# ---------------------------------------------------------------------------
save(nb([
    md("# 09 - Model Versioning\n\nPlain versioned folders. MLflow is the natural upgrade path."),
    code(
        "import os, json\n"
        "from datetime import datetime\n"
        "\n"
        "ROOT   = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "MODELS = os.path.join(ROOT, 'models')\n"
        "V1     = os.path.join(MODELS, 'v1')\n"
        "\n"
        "with open(os.path.join(V1, 'winner_info.json')) as fh:\n"
        "    winner_info = json.load(fh)\n"
        "\n"
        "metadata = {\n"
        "    'model_name':        'attrition_predictor',\n"
        "    'version':           'v1',\n"
        "    'algorithm':         winner_info['winner'],\n"
        "    'training_date':     datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),\n"
        "    'roc_auc':           winner_info['roc_auc'],\n"
        "    'f1_score':          winner_info['f1'],\n"
        "    'recall':            winner_info['recall'],\n"
        "    'train_test_split':  '80/20 stratified random_state=42',\n"
        "    'imbalance_handling':'class_weight=balanced or scale_pos_weight',\n"
        "    'feature_set':       'employee_attrition_processed + 4 engineered features',\n"
        "    'notes': [\n"
        "        'Recall is primary metric (false negatives > false positives in cost).',\n"
        "        'MLflow is recommended upgrade when multi-version dashboard is needed.',\n"
        "        'Retrain trigger: F1 < 0.50 OR drift > threshold OR 6 months new data.'\n"
        "    ]\n"
        "}\n"
        "\n"
        "meta_path = os.path.join(V1, 'metadata.json')\n"
        "with open(meta_path, 'w') as fh:\n"
        "    json.dump(metadata, fh, indent=2)\n"
        "\n"
        "print(json.dumps(metadata, indent=2))\n"
        "\n"
        "pipe_path = os.path.join(V1, 'attrition_pipeline.joblib')\n"
        "assert os.path.exists(pipe_path), f'Pipeline missing: {pipe_path}'\n"
        "print(f'Pipeline OK: {os.path.getsize(pipe_path)/1024:.1f} KB')\n"
        "\n"
        "print('\\nAll files in models/v1/:')\n"
        "for f in sorted(os.listdir(V1)):\n"
        "    print(f'  {f}  ({os.path.getsize(os.path.join(V1,f)):,} bytes)')\n"
    ),
]), "09_model_versioning.ipynb")


# ---------------------------------------------------------------------------
# 10 - Engagement Intelligence
# ---------------------------------------------------------------------------
save(nb([
    md("# 10 - Engagement Intelligence\n\n**No engagement file exists** - derived from 6 proxy columns in employee_attrition_processed.csv."),
    code(
        "import pandas as pd, numpy as np, os, warnings\n"
        "import matplotlib; matplotlib.use('Agg')\n"
        "import matplotlib.pyplot as plt\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "emp = pd.read_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'))\n"
        "ENG_COLS = ['EnvironmentSatisfaction','JobSatisfaction','RelationshipSatisfaction',\n"
        "            'JobInvolvement','WorkLifeBalance','PerformanceRating']\n"
        "\n"
        "eng = emp[['EmployeeNumber','Department','JobRole'] + ENG_COLS].copy()\n"
        "for col in ENG_COLS:\n"
        "    eng[col + '_norm'] = (eng[col] - 1) / 3.0\n"
        "\n"
        "norm_cols = [c + '_norm' for c in ENG_COLS]\n"
        "eng['engagement_score'] = eng[norm_cols].mean(axis=1)\n"
        "eng['engagement_pct']   = (eng['engagement_score'] * 100).round(1)\n"
        "\n"
        "print(f'Overall: Mean={eng[\"engagement_pct\"].mean():.1f}%  Median={eng[\"engagement_pct\"].median():.1f}%')\n"
    ),
    code(
        "dept_eng = (eng.groupby('Department')['engagement_pct']\n"
        "            .agg(['mean','median','std','count']).round(2)\n"
        "            .sort_values('mean'))\n"
        "print('By Department:')\n"
        "print(dept_eng.to_string())\n"
        "\n"
        "dept_eng.reset_index().to_csv(os.path.join(PROCESSED,'engagement_by_department.csv'), index=False)\n"
        "\n"
        "low_eng = (eng[['EmployeeNumber','Department','JobRole','engagement_pct'] + ENG_COLS]\n"
        "           .sort_values('engagement_pct').head(20))\n"
        "low_eng.to_csv(os.path.join(PROCESSED,'low_engagement_employees.csv'), index=False)\n"
        "\n"
        "save_cols = ['EmployeeNumber','Department','JobRole','engagement_score','engagement_pct'] + ENG_COLS\n"
        "eng[save_cols].to_csv(os.path.join(PROCESSED,'employee_engagement.csv'), index=False)\n"
        "print('Saved: employee_engagement.csv, engagement_by_department.csv, low_engagement_employees.csv')\n"
    ),
    code(
        "fig, ax = plt.subplots(figsize=(8,4))\n"
        "dept_eng['mean'].plot(kind='barh', ax=ax, color='#4e79a7', edgecolor='white')\n"
        "ax.set_xlabel('Mean Engagement Score (%)')\n"
        "ax.set_title('Average Engagement by Department')\n"
        "ax.axvline(eng['engagement_pct'].mean(), color='red', linestyle='--', label='Overall avg')\n"
        "ax.legend(); ax.grid(axis='x', alpha=0.3)\n"
        "plt.tight_layout()\n"
        "plt.savefig(os.path.join(PROCESSED,'engagement_by_dept.png'), dpi=120)\n"
        "plt.close()\n"
        "print('Chart saved.')\n"
    ),
]), "10_engagement_intelligence.ipynb")


# ---------------------------------------------------------------------------
# 11 - Role Intelligence
# ---------------------------------------------------------------------------
save(nb([
    md("# 11 - Role Intelligence\n\nClean role-reference table from occupation_master + crosswalk."),
    code(
        "import pandas as pd, os, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "occ       = pd.read_csv(os.path.join(PROCESSED, 'occupation_master.csv'))\n"
        "crosswalk = pd.read_csv(os.path.join(PROCESSED, 'jobrole_to_onetsoc_mapping.csv'))\n"
        "ess       = pd.read_csv(os.path.join(PROCESSED, 'essential_skills_processed.csv'))\n"
        "sw        = pd.read_csv(os.path.join(PROCESSED, 'software_skills_processed.csv'))\n"
        "\n"
        "ess_req = ess[(ess['Scale ID'] == 'IM') & (ess['Data Value'] >= 3.0)]\n"
        "\n"
        "role_ref = crosswalk.merge(\n"
        "    occ[['O*NET-SOC Code','Title','Description','occupation_id']],\n"
        "    on='O*NET-SOC Code', suffixes=('_cw','_onet'))\n"
        "\n"
        "skill_counts = ess_req.groupby('O*NET-SOC Code')['Element Name'].nunique().rename('required_skill_count')\n"
        "sw_counts    = sw.groupby('O*NET-SOC Code')['Element Name'].nunique().rename('software_category_count')\n"
        "\n"
        "role_ref = (role_ref.merge(skill_counts, on='O*NET-SOC Code', how='left')\n"
        "                    .merge(sw_counts,    on='O*NET-SOC Code', how='left').fillna(0))\n"
        "role_ref['required_skill_count']    = role_ref['required_skill_count'].astype(int)\n"
        "role_ref['software_category_count'] = role_ref['software_category_count'].astype(int)\n"
        "\n"
        "print(role_ref[['JobRole','O*NET-SOC Code','Title_onet','confidence',\n"
        "                 'required_skill_count','software_category_count']].to_string(index=False))\n"
        "\n"
        "role_ref.to_csv(os.path.join(PROCESSED, 'role_reference.csv'), index=False)\n"
        "print('Saved: role_reference.csv')\n"
    ),
]), "11_role_intelligence.ipynb")


# ---------------------------------------------------------------------------
# 12 - Employee Skills (synthetic)
# ---------------------------------------------------------------------------
save(nb([
    md("# 12 - Employee Skills Table\n\n**IMPORTANT: No real employee skill data exists. This creates SYNTHETIC placeholder MVP data.**"),
    code(
        "import pandas as pd, numpy as np, os, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "print('DATA REALITY CHECK')\n"
        "print('No employee-level skill data in any of the 4 source files.')\n"
        "print('Creating SYNTHETIC placeholder. Label: SYNTHETIC_PLACEHOLDER_MVP')\n"
        "\n"
        "emp       = pd.read_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'))\n"
        "crosswalk = pd.read_csv(os.path.join(PROCESSED, 'jobrole_to_onetsoc_mapping.csv'))\n"
        "ess_req   = pd.read_csv(os.path.join(PROCESSED, 'essential_skills_processed.csv'))\n"
        "ess_req   = ess_req[(ess_req['Scale ID'] == 'IM') & (ess_req['Data Value'] >= 3.0)]\n"
        "\n"
        "role_skills_map = {}\n"
        "for _, row in crosswalk.iterrows():\n"
        "    skills = ess_req[ess_req['O*NET-SOC Code'] == row['O*NET-SOC Code']]['Element Name'].tolist()\n"
        "    role_skills_map[row['JobRole']] = skills\n"
    ),
    code(
        "np.random.seed(42)\n"
        "records = []\n"
        "\n"
        "for _, emp_row in emp.iterrows():\n"
        "    job_role = emp_row['JobRole']\n"
        "    emp_id   = emp_row['EmployeeNumber']\n"
        "    required = role_skills_map.get(job_role, [])\n"
        "    if not required:\n"
        "        continue\n"
        "    edu_bonus    = (emp_row.get('Education', 3) - 1) * 0.04\n"
        "    tenure_bonus = min(emp_row.get('YearsAtCompany', 0) * 0.01, 0.15)\n"
        "    coverage     = float(np.clip(0.60 + edu_bonus + tenure_bonus, 0.55, 0.85))\n"
        "    n_known      = max(1, int(len(required) * coverage))\n"
        "    known        = np.random.choice(required, size=n_known, replace=False).tolist()\n"
        "    for skill in known:\n"
        "        records.append({'employee_id': emp_id, 'current_skill': skill,\n"
        "                         'data_source': 'SYNTHETIC_PLACEHOLDER_MVP'})\n"
        "\n"
        "emp_skills = pd.DataFrame(records)\n"
        "print(f'Synthetic table: {emp_skills.shape}')\n"
        "print(f'Employees covered: {emp_skills[\"employee_id\"].nunique()}')\n"
        "emp_skills.to_csv(os.path.join(PROCESSED, 'employee_skills.csv'), index=False)\n"
        "print('Saved: employee_skills.csv')\n"
        "print('WARNING: Replace with real data before production use.')\n"
    ),
]), "12_employee_skills.ipynb")


# ---------------------------------------------------------------------------
# 13 - Skill Gap Engine
# ---------------------------------------------------------------------------
save(nb([
    md("# 13 - Skill Gap Engine\n\n`gap = required_skills(role) - current_skills(employee)` with importance weighting."),
    code(
        "import pandas as pd, numpy as np, os, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "crosswalk  = pd.read_csv(os.path.join(PROCESSED, 'jobrole_to_onetsoc_mapping.csv'))\n"
        "ess_req    = pd.read_csv(os.path.join(PROCESSED, 'essential_skills_processed.csv'))\n"
        "emp_skills = pd.read_csv(os.path.join(PROCESSED, 'employee_skills.csv'))\n"
        "emp        = pd.read_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'))\n"
        "\n"
        "ess_req = ess_req[(ess_req['Scale ID'] == 'IM') & (ess_req['Data Value'] >= 3.0)]\n"
        "\n"
        "role_skill_imp = {}\n"
        "for _, row in crosswalk.iterrows():\n"
        "    soc = row['O*NET-SOC Code']\n"
        "    rs  = ess_req[ess_req['O*NET-SOC Code'] == soc][['Element Name','Data Value']]\n"
        "    role_skill_imp[row['JobRole']] = dict(zip(rs['Element Name'], rs['Data Value']))\n"
        "\n"
        "emp_curr = emp_skills.groupby('employee_id')['current_skill'].apply(set).to_dict()\n"
        "emp_role = emp.set_index('EmployeeNumber')['JobRole'].to_dict()\n"
        "print(f'Roles mapped: {len(role_skill_imp)} | Employees with skills: {len(emp_curr)}')\n"
    ),
    code(
        "gap_records = []\n"
        "for emp_id, curr in emp_curr.items():\n"
        "    role = emp_role.get(emp_id)\n"
        "    if not role or role not in role_skill_imp:\n"
        "        continue\n"
        "    required = role_skill_imp[role]\n"
        "    for skill, importance in required.items():\n"
        "        if skill not in curr:\n"
        "            gap_records.append({'employee_id': emp_id, 'job_role': role,\n"
        "                                 'gap_skill': skill, 'importance': importance})\n"
        "\n"
        "gap_df = pd.DataFrame(gap_records)\n"
        "print(f'Gap records: {len(gap_df)} | Employees: {gap_df[\"employee_id\"].nunique()} | Skills: {gap_df[\"gap_skill\"].nunique()}')\n"
        "print(gap_df.head(8).to_string(index=False))\n"
    ),
    code(
        "gap_df['gap_rank'] = (gap_df.groupby('employee_id')['importance']\n"
        "                      .rank(ascending=False, method='min').astype(int))\n"
        "\n"
        "top3_gaps = (gap_df[gap_df['gap_rank'] <= 3]\n"
        "             .sort_values(['employee_id','gap_rank'])\n"
        "             .groupby('employee_id')['gap_skill']\n"
        "             .apply(lambda x: ' | '.join(x.tolist()))\n"
        "             .reset_index()\n"
        "             .rename(columns={'gap_skill':'top3_skill_gaps'}))\n"
        "\n"
        "gap_df.to_csv(os.path.join(PROCESSED, 'employee_skill_gaps.csv'), index=False)\n"
        "top3_gaps.to_csv(os.path.join(PROCESSED, 'employee_top3_gaps.csv'), index=False)\n"
        "print('Saved: employee_skill_gaps.csv, employee_top3_gaps.csv')\n"
        "print(top3_gaps.head(8).to_string(index=False))\n"
    ),
]), "13_skill_gap_engine.ipynb")


# ---------------------------------------------------------------------------
# 14 - Organization Skill Gap
# ---------------------------------------------------------------------------
save(nb([
    md("# 14 - Organisation-Wide Skill Gap\n\nSeverity: >=100 -> HIGH, 50-99 -> MEDIUM, else LOW."),
    code(
        "import pandas as pd, numpy as np, os, warnings\n"
        "import matplotlib; matplotlib.use('Agg')\n"
        "import matplotlib.pyplot as plt\n"
        "from matplotlib.patches import Patch\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "gap_df = pd.read_csv(os.path.join(PROCESSED, 'employee_skill_gaps.csv'))\n"
        "\n"
        "org_gaps = (gap_df.groupby('gap_skill')\n"
        "            .agg(employees_missing=('employee_id','nunique'),\n"
        "                 avg_importance=('importance','mean'),\n"
        "                 roles_affected=('job_role', lambda x: ', '.join(sorted(set(x)))))\n"
        "            .reset_index()\n"
        "            .sort_values('employees_missing', ascending=False))\n"
        "\n"
        "org_gaps['severity'] = org_gaps['employees_missing'].apply(\n"
        "    lambda n: 'HIGH' if n >= 100 else ('MEDIUM' if n >= 50 else 'LOW'))\n"
        "org_gaps['avg_importance'] = org_gaps['avg_importance'].round(2)\n"
        "\n"
        "print(f'Total org skill gaps: {len(org_gaps)}')\n"
        "hm = (org_gaps['severity']=='HIGH').sum()\n"
        "md2 = (org_gaps['severity']=='MEDIUM').sum()\n"
        "lw  = (org_gaps['severity']=='LOW').sum()\n"
        "print(f'  HIGH={hm}  MEDIUM={md2}  LOW={lw}')\n"
        "print(org_gaps.head(20)[['gap_skill','employees_missing','avg_importance','severity']].to_string(index=False))\n"
        "\n"
        "org_gaps.to_csv(os.path.join(PROCESSED, 'org_skill_gaps.csv'), index=False)\n"
    ),
    code(
        "fig, ax = plt.subplots(figsize=(10,6))\n"
        "top15 = org_gaps.head(15)\n"
        "colors = {'HIGH':'#e15759','MEDIUM':'#f28e2b','LOW':'#4e79a7'}\n"
        "bar_colors = [colors[s] for s in top15['severity']]\n"
        "ax.barh(top15['gap_skill'][::-1], top15['employees_missing'][::-1],\n"
        "        color=bar_colors[::-1], edgecolor='white')\n"
        "ax.set_xlabel('Employees Missing Skill')\n"
        "ax.set_title('Top 15 Organisation-Wide Skill Gaps')\n"
        "ax.grid(axis='x', alpha=0.3)\n"
        "ax.legend(handles=[Patch(facecolor=c, label=s) for s,c in colors.items()],\n"
        "          loc='lower right', title='Severity')\n"
        "plt.tight_layout()\n"
        "plt.savefig(os.path.join(PROCESSED,'org_skill_gap_chart.png'), dpi=120)\n"
        "plt.close()\n"
        "print('Chart saved.')\n"
    ),
]), "14_organization_skill_gap.ipynb")


# ---------------------------------------------------------------------------
# 15 - Recommendation Engine
# ---------------------------------------------------------------------------
save(nb([
    md("# 15 - Recommendation Engine\n\nV1: Rule-based (confirmed first). V2: Sentence-transformer semantic (after V1 verified)."),
    code(
        "import pandas as pd, numpy as np, os, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "\n"
        "gap_df = pd.read_csv(os.path.join(PROCESSED, 'employee_skill_gaps.csv'))\n"
        "print(f'Gap records: {len(gap_df)}')\n"
    ),
    code(
        "SKILL_TO_COURSE = {\n"
        "    'reading comprehension':            'Technical Reading & Writing Fundamentals (LinkedIn Learning)',\n"
        "    'active listening':                 'Active Listening for Professionals (Coursera)',\n"
        "    'speaking':                         'Business Communication & Public Speaking (Coursera)',\n"
        "    'writing':                          'Professional Writing Skills (LinkedIn Learning)',\n"
        "    'critical thinking':                'Critical Thinking & Problem Solving (edX)',\n"
        "    'complex problem solving':          'Systems Thinking & Root Cause Analysis (Udemy)',\n"
        "    'judgment and decision making':     'Data-Driven Decision Making (Coursera - Google)',\n"
        "    'time management':                  'Getting Things Done - Udemy',\n"
        "    'management of personnel resources':'People Management Essentials (LinkedIn Learning)',\n"
        "    'mathematics':                      'Applied Mathematics for Business (Khan Academy)',\n"
        "    'science':                          'Scientific Method & Research Skills (edX)',\n"
        "    'technology design':                'Design Thinking for Innovation (IDEO U)',\n"
        "    'programming':                      'Python for Everybody (Coursera - UMich)',\n"
        "    'operations analysis':              'Operations Management (Coursera - Wharton)',\n"
        "    'systems analysis':                 'Systems Analysis and Design (LinkedIn Learning)',\n"
        "    'quality control analysis':         'Quality Management Fundamentals (ASQ)',\n"
        "    'negotiation':                      'Successful Negotiation: Essential Strategies (Coursera)',\n"
        "    'persuasion':                       'The Art of Persuasion (LinkedIn Learning)',\n"
        "    'service orientation':              'Customer Success Management (Gainsight Academy)',\n"
        "    'coordination':                     'Project Coordination & Management (PMI)',\n"
        "    'monitoring':                       'KPI Design and Performance Monitoring (Udemy)',\n"
        "    'instructing':                      'Train the Trainer (LinkedIn Learning)',\n"
        "    'learning strategies':              'Learning How to Learn (Coursera)',\n"
        "    'social perceptiveness':            'Emotional Intelligence at Work (LinkedIn Learning)',\n"
        "}\n"
        "GENERIC_COURSE = 'Professional Development Foundations (LinkedIn Learning)'\n"
        "\n"
        "def v1_recommend(skill):\n"
        "    sl = skill.lower()\n"
        "    for kw, course in SKILL_TO_COURSE.items():\n"
        "        if kw in sl:\n"
        "            return course\n"
        "    return GENERIC_COURSE\n"
        "\n"
        "gap_df['recommendation_v1'] = gap_df['gap_skill'].apply(v1_recommend)\n"
        "matched = (gap_df['recommendation_v1'] != GENERIC_COURSE).mean() * 100\n"
        "print(f'V1 rule coverage: {matched:.1f}%')\n"
        "print(gap_df[['gap_skill','recommendation_v1']].drop_duplicates().head(15).to_string(index=False))\n"
    ),
    code(
        "top_rec = (gap_df.sort_values(['employee_id','importance'], ascending=[True,False])\n"
        "           .groupby('employee_id').first().reset_index()\n"
        "           [['employee_id','gap_skill','importance','recommendation_v1']]\n"
        "           .rename(columns={'gap_skill':'top_gap_skill',\n"
        "                            'recommendation_v1':'primary_recommendation'}))\n"
        "\n"
        "top_rec.to_csv(os.path.join(PROCESSED, 'employee_recommendations.csv'), index=False)\n"
        "print(f'Saved: employee_recommendations.csv ({len(top_rec)} employees)')\n"
        "print(top_rec.head(10).to_string(index=False))\n"
    ),
    code(
        "try:\n"
        "    from sentence_transformers import SentenceTransformer\n"
        "    from sklearn.metrics.pairwise import cosine_similarity\n"
        "\n"
        "    CATALOG = [\n"
        "        {'title': 'Python for Data Science',\n"
        "         'description': 'Python programming pandas data manipulation visualization'},\n"
        "        {'title': 'Machine Learning Fundamentals',\n"
        "         'description': 'Supervised unsupervised learning model evaluation scikit-learn'},\n"
        "        {'title': 'Business Communication Mastery',\n"
        "         'description': 'Professional writing active listening persuasion presentation'},\n"
        "        {'title': 'Strategic Management Decision Making',\n"
        "         'description': 'Organizational strategy judgment decision making uncertainty'},\n"
        "        {'title': 'People Leadership Team Management',\n"
        "         'description': 'Personnel management coaching instructing team coordination'},\n"
        "        {'title': 'Operations Quality Management',\n"
        "         'description': 'Process optimization quality control systems analysis'},\n"
        "        {'title': 'Sales Techniques Negotiation',\n"
        "         'description': 'Persuasion negotiation customer service sales skills'},\n"
        "        {'title': 'Scientific Research Methods',\n"
        "         'description': 'Scientific thinking experimental design data analysis'},\n"
        "        {'title': 'Financial Analysis Reporting',\n"
        "         'description': 'Financial statements budget analysis mathematical modeling'},\n"
        "        {'title': 'Project Management Professional',\n"
        "         'description': 'Coordination monitoring planning resource management time management'},\n"
        "    ]\n"
        "\n"
        "    print('Loading sentence-transformer (all-MiniLM-L6-v2)...')\n"
        "    model         = SentenceTransformer('all-MiniLM-L6-v2')\n"
        "    course_embeds = model.encode([c['description'] for c in CATALOG], show_progress_bar=False)\n"
        "    course_titles = [c['title'] for c in CATALOG]\n"
        "\n"
        "    sample_skills = gap_df['gap_skill'].unique()[:10]\n"
        "    v2_results    = []\n"
        "    for skill in sample_skills:\n"
        "        emb  = model.encode([skill])\n"
        "        sims = cosine_similarity(emb, course_embeds)[0]\n"
        "        best = int(np.argmax(sims))\n"
        "        v2_results.append({'gap_skill': skill,\n"
        "                            'recommended_course_v2': course_titles[best],\n"
        "                            'cosine_similarity': round(float(sims[best]), 4)})\n"
        "        print(f'  {skill:40s} -> {course_titles[best]} (sim={sims[best]:.3f})')\n"
        "\n"
        "    pd.DataFrame(v2_results).to_csv(\n"
        "        os.path.join(PROCESSED, 'semantic_recommendations_sample.csv'), index=False)\n"
        "    print('V2 semantic recommendations saved.')\n"
        "\n"
        "except Exception as e:\n"
        "    print(f'V2 skipped: {e}')\n"
    ),
]), "15_recommendation_engine.ipynb")


# ---------------------------------------------------------------------------
# 16 - Employee Intelligence Table
# ---------------------------------------------------------------------------
save(nb([
    md("# 16 - Employee Intelligence Table\n\nCombines all Day 2-3 outputs into one row-per-employee business deliverable. Every column is traceable to an upstream notebook."),
    code(
        "import pandas as pd, numpy as np, os, json, joblib, warnings\n"
        "warnings.filterwarnings('ignore')\n"
        "\n"
        "ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))\n"
        "PROCESSED = os.path.join(ROOT, 'data', 'processed')\n"
        "MODELS    = os.path.join(ROOT, 'models', 'v1')\n"
        "\n"
        "emp        = pd.read_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'))\n"
        "engagement = pd.read_csv(os.path.join(PROCESSED, 'employee_engagement.csv'))\n"
        "top3_gaps  = pd.read_csv(os.path.join(PROCESSED, 'employee_top3_gaps.csv'))\n"
        "recs       = pd.read_csv(os.path.join(PROCESSED, 'employee_recommendations.csv'))\n"
        "crosswalk  = pd.read_csv(os.path.join(PROCESSED, 'jobrole_to_onetsoc_mapping.csv'))\n"
        "feat_df    = pd.read_csv(os.path.join(PROCESSED, 'features_engineered.csv'))\n"
        "\n"
        "with open(os.path.join(MODELS, 'metadata.json')) as fh:\n"
        "    meta = json.load(fh)\n"
        "model_version = meta.get('version', 'v1')\n"
        "print(f'Model version: {model_version} | Base employees: {len(emp)}')\n"
    ),
    code(
        "pipeline = joblib.load(os.path.join(MODELS, 'attrition_pipeline.joblib'))\n"
        "X_all    = feat_df.drop(columns=['Attrition_Binary'], errors='ignore')\n"
        "proba    = pipeline.predict_proba(X_all)[:, 1]\n"
        "\n"
        "def risk_level(p):\n"
        "    if p >= 0.60: return 'High'\n"
        "    if p >= 0.30: return 'Medium'\n"
        "    return 'Low'\n"
        "\n"
        "emp_out = emp.reset_index(drop=True).copy()\n"
        "emp_out['Attrition_Prob'] = proba.round(4)\n"
        "emp_out['Risk']           = [risk_level(p) for p in proba]\n"
        "emp_out['Model_Version']  = model_version\n"
        "print(f'Risk distribution: {emp_out[\"Risk\"].value_counts().to_dict()}')\n"
    ),
    code(
        "intel = emp_out[['EmployeeNumber','Department','JobRole',\n"
        "                  'Attrition_Prob','Risk','Model_Version']].copy()\n"
        "\n"
        "intel = intel.merge(engagement[['EmployeeNumber','engagement_pct']],\n"
        "                    on='EmployeeNumber', how='left')\n"
        "intel = intel.merge(crosswalk[['JobRole','O*NET-SOC Code','Title','confidence']],\n"
        "                    on='JobRole', how='left')\n"
        "intel = intel.rename(columns={'Title':'ONET_Role_Title',\n"
        "                               'confidence':'Mapping_Confidence'})\n"
        "intel = intel.merge(top3_gaps, left_on='EmployeeNumber',\n"
        "                    right_on='employee_id', how='left').drop(columns=['employee_id'], errors='ignore')\n"
        "intel = intel.rename(columns={'top3_skill_gaps':'Skill_Gap'})\n"
        "intel = intel.merge(recs[['employee_id','primary_recommendation']],\n"
        "                    left_on='EmployeeNumber', right_on='employee_id', how='left')\n"
        "intel = intel.drop(columns=['employee_id'], errors='ignore')\n"
        "intel = intel.rename(columns={'primary_recommendation':'Recommendation'})\n"
        "\n"
        "final = intel.rename(columns={\n"
        "    'EmployeeNumber':   'Employee_ID',\n"
        "    'Department':       'Dept',\n"
        "    'JobRole':          'Role',\n"
        "    'O*NET-SOC Code':   'ONET_SOC_Code',\n"
        "    'ONET_Role_Title':  'ONET_Title',\n"
        "    'Mapping_Confidence':'Mapping_Confidence',\n"
        "    'engagement_pct':   'Engagement',\n"
        "})\n"
        "print(f'Intelligence table: {final.shape}')\n"
    ),
    code(
        "assert final['Employee_ID'].nunique() == len(final), 'Duplicate Employee_IDs!'\n"
        "assert len(final) == len(emp), f'Row count mismatch: {len(final)} vs {len(emp)}'\n"
        "\n"
        "out_path = os.path.join(PROCESSED, 'employee_intelligence.csv')\n"
        "final.to_csv(out_path, index=False)\n"
        "print(f'Saved: {out_path}  ({len(final)} rows)')\n"
        "print(final.head(5).to_string(index=False))\n"
        "\n"
        "print('\\nColumn provenance:')\n"
        "provenance = {\n"
        "    'Employee_ID':       'NB03 EmployeeNumber',\n"
        "    'Dept':              'NB03 Department',\n"
        "    'Role':              'NB03 JobRole',\n"
        "    'Attrition_Prob':    'NB07 winning model predict_proba()',\n"
        "    'Risk':              'NB16 bucket: <0.30=Low, 0.30-0.60=Medium, >=0.60=High',\n"
        "    'Engagement':        'NB10 mean of 6 satisfaction columns (0-100%)',\n"
        "    'ONET_Title':        'NB04 crosswalk Title',\n"
        "    'ONET_SOC_Code':     'NB04 crosswalk O*NET-SOC Code',\n"
        "    'Skill_Gap':         'NB13 top-3 gaps by importance',\n"
        "    'Recommendation':    'NB15 V1 rule-based course recommendation',\n"
        "}\n"
        "for col, src in provenance.items():\n"
        "    print(f'  {col:20s} <- {src}')\n"
        "print('Day 3 complete.')\n"
    ),
]), "16_employee_intelligence.ipynb")


print("\nAll notebooks 04-16 generated successfully.")
