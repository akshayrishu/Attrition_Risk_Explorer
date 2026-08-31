"""
Generate all Enterprise HR AI notebooks as .ipynb files.
Run from the project root: python notebooks/generate_notebooks.py
"""
import nbformat
from nbformat.v4 import new_notebook, new_code_cell, new_markdown_cell
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_DIR = os.path.join(ROOT, "notebooks")


def make_nb(cells):
    nb = new_notebook()
    nb.cells = cells
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12.7"}
    }
    return nb


def save(nb, name):
    path = os.path.join(NB_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        nbformat.write(nb, f)
    print(f"  Saved {name}")


# ---------------------------------------------------------------------------
# NB 01 — Data Understanding
# ---------------------------------------------------------------------------
nb01_cells = [
    new_markdown_cell("# 01 — Data Understanding\n\nLoad all four raw datasets and report shape, columns, dtypes, missing values, duplicates, and ID-column candidates. **No merging happens here.**"),
    new_code_cell("""\
import pandas as pd
import numpy as np
import os, warnings
warnings.filterwarnings('ignore')

ROOT = os.path.abspath(os.path.join(os.getcwd(), '..'))
RAW  = os.path.join(ROOT, 'data', 'raw')

files = {
    'employee_attrition': 'employee_attrition.csv',
    'occupation_data':    'occupation_data.csv',
    'essential_skills':  'essential_skills.csv',
    'software_skills':   'software_skills.csv',
}

dfs = {}
for key, fname in files.items():
    dfs[key] = pd.read_csv(os.path.join(RAW, fname))
    print(f"Loaded {fname}: {dfs[key].shape}")
"""),
    new_code_cell("""\
def dataset_report(df, name):
    print(f"\\n{'='*60}")
    print(f"DATASET: {name}")
    print(f"  Shape      : {df.shape[0]:,} rows × {df.shape[1]} cols")
    print(f"  Columns    : {list(df.columns)}")
    print(f"  Dtypes:\\n{df.dtypes.to_string()}")
    
    missing = df.isnull().sum().sort_values(ascending=False)
    missing = missing[missing > 0]
    if len(missing):
        print(f"  Missing (non-zero):\\n{missing.to_string()}")
    else:
        print("  Missing    : None")
    
    dups = df.duplicated().sum()
    print(f"  Duplicate rows: {dups}")
    
    id_cols = [c for c in df.columns if 'id' in c.lower()]
    print(f"  Potential join keys (id in name): {id_cols}")

for name, df in dfs.items():
    dataset_report(df, name)
"""),
    new_code_cell("""\
# Attrition class balance (employee_attrition only)
att = dfs['employee_attrition']
balance = att['Attrition'].value_counts(normalize=True) * 100
print("\\nAttrition class balance:")
print(balance.round(2).to_string())
print(f"\\nTotal employees: {len(att):,}")
print(f"At-risk (Yes): {(att['Attrition']=='Yes').sum():,} ({balance.get('Yes', 0):.1f}%)")
print(f"Staying (No): {(att['Attrition']=='No').sum():,} ({balance.get('No', 0):.1f}%)")
"""),
    new_markdown_cell("""\
## Dataset Summaries

### 1. employee_attrition.csv
- **Rows × Cols**: 1,470 × 35  
- **Primary Key**: `EmployeeNumber` (unique integer, no EmployeeID column)  
- **% Missing**: 0% (IBM dataset is clean by design)  
- **Business Purpose**: Core HR record — demographics, compensation, satisfaction scores, and the attrition target  
- **Attrition Balance**: ~16% Yes / 84% No (imbalanced — accuracy is a misleading metric)  
- **Join Candidates**: `JobRole` (9 distinct internal labels) → crosswalk required to link to O*NET files  
- **⚠ Note**: Contains columns that proxy for engagement (EnvironmentSatisfaction, JobSatisfaction, RelationshipSatisfaction, JobInvolvement, WorkLifeBalance, PerformanceRating) — these substitute for a missing engagement file

### 2. occupation_data.csv
- **Rows × Cols**: 1,016 × 3  
- **Primary Key**: `O*NET-SOC Code`  
- **% Missing**: 0%  
- **Business Purpose**: Role master / reference table mapping O*NET-SOC codes to formal occupation titles and descriptions  
- **Join Candidates**: `O*NET-SOC Code` links to essential_skills and software_skills  
- **⚠ Note**: `Title` field does NOT match `JobRole` values in employee_attrition.csv — a crosswalk table is required

### 3. essential_skills.csv
- **Rows × Cols**: 18,200 × 15  
- **Primary Key**: (`O*NET-SOC Code`, `Element Name`, `Scale ID`) composite  
- **% Missing**: Partial — some optional columns  
- **Business Purpose**: O*NET skill ratings per occupation; Scale ID = IM (Importance, 1–5) or LV (Level, 0–7)  
- **Join Candidates**: `O*NET-SOC Code` → occupation_data and (via crosswalk) → employee_attrition

### 4. software_skills.csv
- **Rows × Cols**: 31,821 × 7  
- **Primary Key**: (`O*NET-SOC Code`, `Workplace Example`) composite  
- **% Missing**: Minimal  
- **Business Purpose**: Software/technology requirements by occupation; includes Hot Technology and In Demand flags  
- **Join Candidates**: `O*NET-SOC Code` → occupation_data

### Key Data Reality: No Shared Key Between Employee and O*NET Tables
`employee_attrition.csv` uses internal job labels (9 distinct JobRole values). The O*NET files use formal SOC codes and titles. **These cannot be joined without an explicit crosswalk table** built in Notebook 04. This is not a data quality issue — it is an inherent gap between the two data sources that must be bridged manually.
"""),
]
save(make_nb(nb01_cells), "01_data_understanding.ipynb")


# ---------------------------------------------------------------------------
# NB 02 — Data Validation
# ---------------------------------------------------------------------------
nb02_cells = [
    new_markdown_cell("# 02 — Data Validation\n\nExplicit pandas assertions covering schema, type, range, uniqueness, and category checks. Each assertion raises a clear error on failure.\n\n> **Note**: This validation logic will later be migrated to `app/validation/employee_schema.py` as Pydantic models for the FastAPI layer."),
    new_code_cell("""\
import pandas as pd
import numpy as np
import os, warnings
warnings.filterwarnings('ignore')

ROOT = os.path.abspath(os.path.join(os.getcwd(), '..'))
RAW  = os.path.join(ROOT, 'data', 'raw')

emp  = pd.read_csv(os.path.join(RAW, 'employee_attrition.csv'))
occ  = pd.read_csv(os.path.join(RAW, 'occupation_data.csv'))
ess  = pd.read_csv(os.path.join(RAW, 'essential_skills.csv'))
sw   = pd.read_csv(os.path.join(RAW, 'software_skills.csv'))
print("All files loaded for validation.")
"""),
    new_code_cell("""\
# ─── ASSERTION HELPER ────────────────────────────────────────────────────────
def assert_check(condition, msg):
    if not condition:
        raise AssertionError(f"VALIDATION FAILED: {msg}")
    else:
        print(f"  ✅ PASS: {msg}")

print("\\n── employee_attrition.csv: Schema Check ──")
REQUIRED_EMP_COLS = [
    'Age', 'Attrition', 'BusinessTravel', 'DailyRate', 'Department',
    'DistanceFromHome', 'Education', 'EducationField', 'EmployeeCount',
    'EmployeeNumber', 'EnvironmentSatisfaction', 'Gender', 'HourlyRate',
    'JobInvolvement', 'JobLevel', 'JobRole', 'JobSatisfaction', 'MaritalStatus',
    'MonthlyIncome', 'MonthlyRate', 'NumCompaniesWorked', 'Over18', 'OverTime',
    'PercentSalaryHike', 'PerformanceRating', 'RelationshipSatisfaction',
    'StandardHours', 'StockOptionLevel', 'TotalWorkingYears',
    'TrainingTimesLastYear', 'WorkLifeBalance', 'YearsAtCompany',
    'YearsInCurrentRole', 'YearsSinceLastPromotion', 'YearsWithCurrManager'
]
missing_cols = set(REQUIRED_EMP_COLS) - set(emp.columns)
assert_check(len(missing_cols) == 0, f"All expected columns present (missing: {missing_cols})")
"""),
    new_code_cell("""\
print("\\n── employee_attrition.csv: Type Checks ──")
assert_check(pd.api.types.is_integer_dtype(emp['Age']), "Age is integer")
assert_check(pd.api.types.is_numeric_dtype(emp['MonthlyIncome']), "MonthlyIncome is numeric")
assert_check(pd.api.types.is_numeric_dtype(emp['DailyRate']), "DailyRate is numeric")
assert_check(pd.api.types.is_numeric_dtype(emp['HourlyRate']), "HourlyRate is numeric")
assert_check(pd.api.types.is_numeric_dtype(emp['MonthlyRate']), "MonthlyRate is numeric")
assert_check(pd.api.types.is_object_dtype(emp['Department']), "Department is text")
assert_check(pd.api.types.is_object_dtype(emp['JobRole']), "JobRole is text")
assert_check(pd.api.types.is_object_dtype(emp['EducationField']), "EducationField is text")
"""),
    new_code_cell("""\
print("\\n── employee_attrition.csv: Range Checks ──")
assert_check(emp['Age'].between(18, 100).all(), "Age between 18–100")
assert_check(emp['EnvironmentSatisfaction'].between(1, 4).all(), "EnvironmentSatisfaction in 1–4")
assert_check(emp['JobSatisfaction'].between(1, 4).all(), "JobSatisfaction in 1–4")
assert_check(emp['RelationshipSatisfaction'].between(1, 4).all(), "RelationshipSatisfaction in 1–4")
assert_check(emp['JobInvolvement'].between(1, 4).all(), "JobInvolvement in 1–4")
assert_check(emp['WorkLifeBalance'].between(1, 4).all(), "WorkLifeBalance in 1–4")
assert_check((emp['DistanceFromHome'] >= 0).all(), "DistanceFromHome >= 0")

print("\\n── employee_attrition.csv: Uniqueness Checks ──")
assert_check(emp['EmployeeNumber'].nunique() == len(emp), "EmployeeNumber is unique (no duplicates)")

print("\\n── employee_attrition.csv: Category Checks ──")
assert_check(set(emp['Attrition'].unique()) == {'Yes', 'No'}, "Attrition in {Yes, No}")
assert_check(set(emp['OverTime'].unique()) == {'Yes', 'No'}, "OverTime in {Yes, No}")
assert_check(set(emp['Gender'].unique()) == {'Male', 'Female'}, "Gender in {Male, Female}")
"""),
    new_code_cell("""\
print("\\n── occupation_data.csv: Schema Check ──")
OCC_COLS = ['O*NET-SOC Code', 'Title', 'Description']
missing_occ = set(OCC_COLS) - set(occ.columns)
assert_check(len(missing_occ) == 0, f"occupation_data columns present (missing: {missing_occ})")
assert_check(occ['O*NET-SOC Code'].nunique() == len(occ), "O*NET-SOC Code is unique in occupation_data")

print("\\n── essential_skills.csv: Schema Check ──")
ESS_COLS = ['O*NET-SOC Code', 'Title', 'Element ID', 'Element Name', 'Scale ID',
            'Scale Name', 'Data Value', 'N', 'Standard Error',
            'Lower CI Bound', 'Upper CI Bound', 'Recommend Suppress', 'Not Relevant',
            'Date', 'Domain Source']
missing_ess = set(ESS_COLS) - set(ess.columns)
assert_check(len(missing_ess) == 0, f"essential_skills columns present (missing: {missing_ess})")
assert_check(ess['Scale ID'].isin(['IM', 'LV']).all(), "essential_skills Scale ID ∈ {IM, LV}")

print("\\n── software_skills.csv: Schema Check ──")
SW_COLS = ['O*NET-SOC Code', 'Title', 'Workplace Example', 'Element ID', 'Element Name',
           'Hot Technology', 'In Demand']
missing_sw = set(SW_COLS) - set(sw.columns)
assert_check(len(missing_sw) == 0, f"software_skills columns present (missing: {missing_sw})")
"""),
    new_code_cell("""\
print("\\n── SUMMARY ──────────────────────────────────────────────────")
print("All validation checks passed. Data is ready for cleaning.")
print(f"  employee_attrition : {emp.shape}, nulls: {emp.isnull().sum().sum()}")
print(f"  occupation_data    : {occ.shape}, nulls: {occ.isnull().sum().sum()}")
print(f"  essential_skills   : {ess.shape}, nulls: {ess.isnull().sum().sum()}")
print(f"  software_skills    : {sw.shape}, nulls: {sw.isnull().sum().sum()}")
"""),
    new_markdown_cell("> **Migration note**: The assertions above will be translated to Pydantic `BaseModel` validators in `app/validation/employee_schema.py`. At that point, invalid API requests return HTTP 400 before reaching any business logic or the ML model."),
]
save(make_nb(nb02_cells), "02_data_validation.ipynb")


# ---------------------------------------------------------------------------
# NB 03 — Data Cleaning
# ---------------------------------------------------------------------------
nb03_cells = [
    new_markdown_cell("# 03 — Data Cleaning\n\nFix issues flagged by validation: missing values, duplicates, type inconsistencies, and O*NET skill-name canonicalization. **Raw files are never overwritten.** Cleaned outputs go to `data/processed/`."),
    new_code_cell("""\
import pandas as pd
import numpy as np
import os, re, warnings
warnings.filterwarnings('ignore')

ROOT      = os.path.abspath(os.path.join(os.getcwd(), '..'))
RAW       = os.path.join(ROOT, 'data', 'raw')
PROCESSED = os.path.join(ROOT, 'data', 'processed')
os.makedirs(PROCESSED, exist_ok=True)

emp = pd.read_csv(os.path.join(RAW, 'employee_attrition.csv'))
occ = pd.read_csv(os.path.join(RAW, 'occupation_data.csv'))
ess = pd.read_csv(os.path.join(RAW, 'essential_skills.csv'))
sw  = pd.read_csv(os.path.join(RAW, 'software_skills.csv'))
print("Raw files loaded for cleaning.")
"""),
    new_code_cell("""\
# ─── CLEAN: employee_attrition ───────────────────────────────────────────────
print("\\n── employee_attrition ──")
print(f"  Raw shape: {emp.shape}")

# No nulls expected; confirm and log
null_counts = emp.isnull().sum().sum()
print(f"  Total nulls: {null_counts}")

# Drop constant columns (EmployeeCount=1, Over18='Y', StandardHours=80 for all rows)
constant_cols = [c for c in emp.columns if emp[c].nunique() == 1]
print(f"  Constant columns to drop: {constant_cols}")
emp_clean = emp.drop(columns=constant_cols)

# Ensure correct types
emp_clean['Attrition_Binary'] = (emp_clean['Attrition'] == 'Yes').astype(int)
emp_clean['OverTime_Binary']  = (emp_clean['OverTime']  == 'Yes').astype(int)

# Strip whitespace from string columns
str_cols = emp_clean.select_dtypes('object').columns
for col in str_cols:
    emp_clean[col] = emp_clean[col].str.strip()

print(f"  Clean shape: {emp_clean.shape}")
emp_clean.to_csv(os.path.join(PROCESSED, 'employee_attrition_processed.csv'), index=False)
print("  Saved: employee_attrition_processed.csv")
"""),
    new_code_cell("""\
# ─── CLEAN: occupation_data → occupation_master ──────────────────────────────
print("\\n── occupation_data ──")
print(f"  Raw shape: {occ.shape}")

occ_clean = occ.copy()
occ_clean.columns = occ_clean.columns.str.strip()

# Trim whitespace
for col in occ_clean.select_dtypes('object').columns:
    occ_clean[col] = occ_clean[col].str.strip()

# Verify unique SOC codes
assert occ_clean['O*NET-SOC Code'].nunique() == len(occ_clean), "SOC codes not unique!"

# Add a simple numeric ID for downstream convenience
occ_clean.insert(0, 'occupation_id', range(1, len(occ_clean)+1))

print(f"  Clean shape: {occ_clean.shape}")
print(f"  Distinct O*NET-SOC Codes: {occ_clean['O*NET-SOC Code'].nunique()}")
occ_clean.to_csv(os.path.join(PROCESSED, 'occupation_master.csv'), index=False)
print("  Saved: occupation_master.csv")
"""),
    new_code_cell("""\
# ─── CLEAN: essential_skills ─────────────────────────────────────────────────
print("\\n── essential_skills ──")
print(f"  Raw shape: {ess.shape}")

ess_clean = ess.copy()
ess_clean.columns = ess_clean.columns.str.strip()
for col in ess_clean.select_dtypes('object').columns:
    ess_clean[col] = ess_clean[col].str.strip()

# Canonicalize Element Name (skill): lowercase, strip leading/trailing whitespace
ess_clean['Element Name Canonical'] = (
    ess_clean['Element Name']
    .str.lower()
    .str.strip()
    .str.replace(r'\\s+', ' ', regex=True)
)

# Report Scale IDs
print(f"  Scale IDs: {ess_clean['Scale ID'].value_counts().to_dict()}")

# Keep only valid Data Values (non-null, numeric)
pre = len(ess_clean)
ess_clean = ess_clean[pd.to_numeric(ess_clean['Data Value'], errors='coerce').notna()]
ess_clean['Data Value'] = pd.to_numeric(ess_clean['Data Value'])
print(f"  Rows dropped (non-numeric Data Value): {pre - len(ess_clean)}")

print(f"  Clean shape: {ess_clean.shape}")
ess_clean.to_csv(os.path.join(PROCESSED, 'essential_skills_processed.csv'), index=False)
print("  Saved: essential_skills_processed.csv")
"""),
    new_code_cell("""\
# ─── CLEAN: software_skills ──────────────────────────────────────────────────
print("\\n── software_skills ──")
print(f"  Raw shape: {sw.shape}")

sw_clean = sw.copy()
sw_clean.columns = sw_clean.columns.str.strip()
for col in sw_clean.select_dtypes('object').columns:
    sw_clean[col] = sw_clean[col].str.strip()

# Canonicalize Element Name (software category)
sw_clean['Element Name Canonical'] = (
    sw_clean['Element Name']
    .str.lower()
    .str.strip()
    .str.replace(r'\\s+', ' ', regex=True)
)

# Hot Technology and In Demand: coerce to boolean
sw_clean['Hot Technology'] = sw_clean['Hot Technology'].map({'Y': True, 'N': False}).fillna(False)
sw_clean['In Demand']      = sw_clean['In Demand'].map({'Y': True, 'N': False}).fillna(False)

# De-duplicate: same SOC code + Workplace Example can appear multiple times; drop full dups
pre = len(sw_clean)
sw_clean = sw_clean.drop_duplicates(subset=['O*NET-SOC Code', 'Workplace Example'])
print(f"  Duplicate (SOC+Workplace) rows dropped: {pre - len(sw_clean)}")

print(f"  Distinct software categories: {sw_clean['Element Name Canonical'].nunique()}")
print(f"  Clean shape: {sw_clean.shape}")
sw_clean.to_csv(os.path.join(PROCESSED, 'software_skills_processed.csv'), index=False)
print("  Saved: software_skills_processed.csv")
"""),
    new_code_cell("""\
# ─── VERIFY all processed files exist ────────────────────────────────────────
expected = ['employee_attrition_processed.csv', 'occupation_master.csv',
            'essential_skills_processed.csv', 'software_skills_processed.csv']
for fname in expected:
    path = os.path.join(PROCESSED, fname)
    size = os.path.getsize(path)
    print(f"  ✅ {fname} ({size:,} bytes)")
print("\\nDay 1 Step 3 complete — all processed files saved.")
"""),
]
save(make_nb(nb03_cells), "03_data_cleaning.ipynb")

print("Notebooks 01-03 generated.")
