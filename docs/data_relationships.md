# Data Relationships

## Table-to-Table Relationships

### 1. employee_attrition_processed.csv <-> occupation_master.csv
- Join via: jobrole_to_onetsoc_mapping.csv (JobRole -> O*NET-SOC Code)
- Cardinality: Many-to-One

### 2. occupation_master.csv <-> essential_skills_processed.csv
- Join key: O*NET-SOC Code | Cardinality: One-to-Many

### 3. occupation_master.csv <-> software_skills_processed.csv
- Join key: O*NET-SOC Code | Cardinality: One-to-Many

## Engagement Data Substitution
No separate engagement file exists. Six proxy columns used:
EnvironmentSatisfaction, JobSatisfaction, RelationshipSatisfaction,
JobInvolvement, WorkLifeBalance, PerformanceRating (all 1-4 scale).

## Essential Skills Threshold
Scale ID: IM (Importance 1-5). Threshold: Data Value >= 3.0 = required.

## Relationship Diagram
```
employee_attrition_processed.csv
  | JobRole -> via jobrole_to_onetsoc_mapping.csv
  +-> occupation_master.csv
       +-> essential_skills_processed.csv (IM >= 3.0)
       +-> software_skills_processed.csv
```

## No Employee-Level Skill Data
employee_skills.csv is SYNTHETIC placeholder MVP data.
Replace with real records before production.
