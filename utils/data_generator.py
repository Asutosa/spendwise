import numpy as np
import pandas as pd


DEPARTMENTS = ["Marketing", "Engineering", "Operations", "Human Resources", "Finance", "Sales"]
CATEGORIES = ["Travel", "Software", "Office Supplies", "Meals", "Marketing", "Utilities", "Training", "Equipment"]


def generate_sample_expenses(seed=42, count=420):
    rng = np.random.default_rng(seed)
    dates = pd.to_datetime("2025-01-01") + pd.to_timedelta(rng.integers(0, 360, count), unit="D")
    department = rng.choice(DEPARTMENTS, count, p=[0.17, 0.22, 0.19, 0.10, 0.12, 0.20])

    category_weights = {
        "Marketing": ["Marketing", "Travel", "Software", "Meals"],
        "Engineering": ["Software", "Equipment", "Training", "Travel"],
        "Operations": ["Utilities", "Office Supplies", "Equipment", "Travel"],
        "Human Resources": ["Training", "Meals", "Office Supplies", "Travel"],
        "Finance": ["Software", "Training", "Office Supplies", "Travel"],
        "Sales": ["Travel", "Meals", "Marketing", "Software"],
    }
    categories = [rng.choice(category_weights[d]) for d in department]
    base = {"Travel": 950, "Software": 650, "Office Supplies": 180, "Meals": 140,
            "Marketing": 1200, "Utilities": 520, "Training": 480, "Equipment": 1800}
    amounts = np.array([max(25, rng.normal(base[c], base[c] * 0.35)) for c in categories])
    if count > 20:
        indices = rng.choice(count, size=max(3, count // 40), replace=False)
        amounts[indices] *= rng.uniform(2.5, 4.0, len(indices))

    vendors = {
        "Travel": ["Global Travel Co", "SkyWay Airlines", "Premier Hotels"],
        "Software": ["CloudForge", "DataSync", "ProductivityHub"],
        "Office Supplies": ["Workspace Depot", "Paper & Co", "OfficeMart"],
        "Meals": ["Harvest Cafe", "City Bistro", "Catering Plus"],
        "Marketing": ["BrandWorks", "AdReach", "Creative Studio"],
        "Utilities": ["UtilityNet", "Metro Electric", "ClearWater"],
        "Training": ["SkillPath", "Learning Academy", "Business Institute"],
        "Equipment": ["TechSource", "Industrial Supply", "Office Equipment Ltd"],
    }
    descriptions = {
        "Travel": ["Team travel", "Client visit", "Conference travel"],
        "Software": ["Annual subscription", "Software license", "Cloud platform usage"],
        "Office Supplies": ["Stationery", "Office consumables", "Desk supplies"],
        "Meals": ["Team lunch", "Client meal", "Catering"],
        "Marketing": ["Campaign spend", "Media placement", "Creative services"],
        "Utilities": ["Monthly utility charge", "Service fee", "Recurring utility"],
        "Training": ["Professional development", "Course enrollment", "Workshop"],
        "Equipment": ["Hardware purchase", "Equipment upgrade", "Office hardware"],
    }
    data = {
        "Date": dates,
        "Department": department,
        "Category": categories,
        "Description": [rng.choice(descriptions[c]) for c in categories],
        "Vendor": [rng.choice(vendors[c]) for c in categories],
        "Amount": np.round(amounts, 2),
        "Payment Method": rng.choice(["Corporate Card", "Bank Transfer", "Invoice", "Petty Cash"], count),
        "Status": rng.choice(["Approved", "Approved", "Approved", "Pending", "Reconciled"], count),
    }
    df = pd.DataFrame(data)
    # A few deliberate duplicates demonstrate the anomaly workflow.
    if count >= 420:
        df = pd.concat([df, df.iloc[[17, 88]].copy()], ignore_index=True)
    return df


def generate_budgets(seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    category_base = {"Travel": 14500, "Software": 26000, "Office Supplies": 7000,
                     "Meals": 6500, "Marketing": 33000, "Utilities": 16000,
                     "Training": 12000, "Equipment": 22000}
    multipliers = {"Marketing": 1.10, "Engineering": 1.22, "Operations": 1.15,
                   "Human Resources": 0.75, "Finance": 0.82, "Sales": 1.05}
    for department in DEPARTMENTS:
        for category in CATEGORIES:
            budget = category_base[category] * multipliers[department] * rng.uniform(0.55, 1.45)
            rows.append({"Department": department, "Category": category,
                         "Allocated Budget": round(budget, 2)})
    return pd.DataFrame(rows)
