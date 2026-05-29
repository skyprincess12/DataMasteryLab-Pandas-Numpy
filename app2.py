import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import traceback
import io
import sys
import json
import os
import time
import tempfile

st.set_page_config(
    page_title="DataMastery Lab",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

THEME_STYLES = {
    'dark': {
        'bg_main': '#0f1117',
        'bg_card': '#1e2139',
        'bg_panel': '#252844',
        'text': '#e2e8f0',
        'muted': '#94a3b8',
        'accent': '#a78bfa',
        'border': '#2d2f45',
        'success': '#34d399',
        'danger': '#f87171',
        'code_bg': '#2d3748',
    },
    'light': {
        'bg_main': '#f8fafc',
        'bg_card': '#ffffff',
        'bg_panel': '#eef2ff',
        'text': '#111827',
        'muted': '#4b5563',
        'accent': '#4f46e5',
        'border': '#d1d5db',
        'success': '#047857',
        'danger': '#b91c1c',
        'code_bg': '#e5e7eb',
    }
}

def render_theme_css(theme='dark'):
    s = THEME_STYLES.get(theme, THEME_STYLES['dark'])
    st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; background: {s['bg_main']} !important; color: {s['text']} !important; }}

.main {{ background: {s['bg_main']}; }}
[data-testid="stSidebar"] {{ background: {s['bg_panel']}; border-right: 1px solid {s['border']}; }}
[data-testid="stSidebar"] * {{ color: {s['text']} !important; }}

.lesson-card {{
    background: linear-gradient(135deg, {s['bg_card']} 0%, {s['bg_panel']} 100%);
    border: 1px solid {s['border']};
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1rem;
}}
.lesson-card h3 {{ color: {s['accent']}; margin: 0 0 0.5rem 0; font-size: 1.1rem; }}
.lesson-card p {{ color: {s['muted']}; margin: 0; font-size: 0.9rem; }}

.concept-box {{
    background: {s['bg_card']};
    border-left: 4px solid {s['accent']};
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.25rem;
    margin: 1rem 0;
    color: {s['text']};
}}
.concept-box code {{ background: {s['code_bg']}; padding: 2px 6px; border-radius: 4px; color: {s['accent']}; font-family: 'JetBrains Mono', monospace; }}

.output-box {{
    background: {s['bg_card']};
    border: 1px solid {s['border']};
    border-radius: 8px;
    padding: 1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    color: {s['success']};
    white-space: pre-wrap;
    margin-top: 0.5rem;
}}
.error-box {{
    background: {s['bg_card']};
    border: 1px solid {s['danger']};
    border-radius: 8px;
    padding: 1rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.85rem;
    color: {s['danger']};
    white-space: pre-wrap;
    margin-top: 0.5rem;
}}

.badge {{
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-right: 6px;
}}
.badge-basic {{ background: #064e3b; color: #34d399; }}
.badge-inter {{ background: #1e3a5f; color: #60a5fa; }}
.badge-adv {{ background: #4c1d95; color: #a78bfa; }}

.quiz-option {{
    background: {s['bg_card']};
    border: 1px solid {s['border']};
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin: 0.4rem 0;
    cursor: pointer;
    color: {s['text']};
}}
.quiz-correct {{ background: #d1fae5; border-color: #10b981; color: #065f46; }}
.quiz-wrong {{ background: #fee2e2; border-color: #ef4444; color: #991b1b; }}

.progress-bar-bg {{
    background: {s['bg_card']};
    border-radius: 999px;
    height: 8px;
    margin: 0.5rem 0;
}}
.progress-bar-fill {{
    background: linear-gradient(90deg, #6366f1, #a78bfa);
    height: 8px;
    border-radius: 999px;
    transition: width 0.5s ease;
}}

.stButton > button {{
    background: linear-gradient(135deg, #6366f1, #8b5cf6);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 0.5rem 1.5rem;
    font-weight: 600;
    font-family: 'Inter', sans-serif;
}}
.stButton > button:hover {{ opacity: 0.9; transform: translateY(-1px); }}

.stat-card {{
    background: {s['bg_card']};
    border: 1px solid {s['border']};
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
}}
.stat-number {{ font-size: 2rem; font-weight: 700; color: {s['accent']}; }}
.stat-label {{ font-size: 0.8rem; color: {s['muted']}; margin-top: 0.2rem; }}

h1, h2, h3 {{ color: {s['text']} !important; }}
p, li {{ color: {s['muted']} !important; }}
.stMarkdown {{ color: {s['muted']} !important; }}

@media(max-width: 900px) {{
    .lesson-card {{ padding: 1rem; }}
    .concept-box {{ padding: 0.8rem; }}
    .stat-card {{ margin-bottom: 1rem; }}
}}

@media(max-width: 640px) {{
    .stTextInput, .stTextArea, .stSelectbox, .stButton > button {{ width: 100% !important; }}
}}
</style>
""", unsafe_allow_html=True)

# ─── CURRICULUM DATA ─────────────────────────────────────────────────────────
CURRICULUM = {
    "🐼 Pandas": {
        "Basic": [
            {
                "title": "Creating DataFrames",
                "concept": """A DataFrame is a 2D table with labeled rows and columns — the core of pandas.
You can create one from a dict, list of dicts, CSV, or NumPy array.""",
                "code": """import pandas as pd

# From a dictionary
df = pd.DataFrame({
    'Name': ['Alice', 'Bob', 'Charlie', 'Diana'],
    'Age': [25, 30, 35, 28],
    'City': ['Manila', 'Cebu', 'Davao', 'Manila'],
    'Salary': [50000, 60000, 75000, 55000]
})

print(df)
print("\\nShape:", df.shape)
print("Columns:", df.columns.tolist())""",
                "expected": "DataFrame with 4 rows, shape (4, 4)",
                "quiz": {
                    "question": "What does `df.shape` return for a DataFrame with 5 rows and 3 columns?",
                    "options": ["(3, 5)", "(5, 3)", "[5, 3]", "15"],
                    "answer": 1,
                    "explanation": "`df.shape` returns a tuple (rows, columns) — so (5, 3) for 5 rows and 3 columns."
                }
            },
            {
                "title": "Selecting Data",
                "concept": """Select columns with `df['col']` or `df[['col1','col2']]`.
Select rows with `.iloc[i]` (by integer position) or `.loc[label]` (by label/condition).""",
                "code": """import pandas as pd
df = pd.DataFrame({
    'Name': ['Alice', 'Bob', 'Charlie', 'Diana'],
    'Age': [25, 30, 35, 28],
    'City': ['Manila', 'Cebu', 'Davao', 'Manila'],
    'Salary': [50000, 60000, 75000, 55000]
})

# Single column
print("Ages:")
print(df['Age'].values)

# Multiple columns
print("\\nName & City:")
print(df[['Name', 'City']])

# Row by position
print("\\nFirst row (iloc):")
print(df.iloc[0])

# Filter rows
print("\\nSalary > 55000:")
print(df[df['Salary'] > 55000])""",
                "expected": "Filtered DataFrame",
                "quiz": {
                    "question": "Which selects rows 2 to 4 (by position)?",
                    "options": ["df.loc[2:4]", "df.iloc[2:4]", "df[2:4]", "df.rows(2,4)"],
                    "answer": 1,
                    "explanation": "`df.iloc[2:4]` selects rows by integer position (exclusive end). `df.loc` uses labels, not positions."
                }
            },
            {
                "title": "Inspecting Data",
                "concept": """Essential functions to understand your dataset at a glance:
`head()`, `tail()`, `info()`, `describe()`, `dtypes`, `isnull()`.""",
                "code": """import pandas as pd
import numpy as np

df = pd.DataFrame({
    'Name': ['Alice', 'Bob', None, 'Diana', 'Eve'],
    'Age': [25, 30, 35, None, 22],
    'Score': [88.5, 92.0, 78.3, 95.1, 85.0]
})

print("--- head(3) ---")
print(df.head(3))

print("\\n--- Data types ---")
print(df.dtypes)

print("\\n--- Null counts ---")
print(df.isnull().sum())

print("\\n--- describe() ---")
print(df.describe())""",
                "expected": "Summary statistics and null counts",
                "quiz": {
                    "question": "Which function shows column data types and non-null counts?",
                    "options": ["df.describe()", "df.summary()", "df.info()", "df.dtypes"],
                    "answer": 2,
                    "explanation": "`df.info()` shows dtypes, non-null counts, and memory usage. `df.dtypes` only shows types."
                }
            },
            {
                "title": "Handling Missing Data",
                "concept": """Missing values appear as `NaN`. Handle them with:
`dropna()` to remove, `fillna(value)` to replace, or `interpolate()` to estimate.""",
                "code": """import pandas as pd
import numpy as np

df = pd.DataFrame({
    'Name': ['Alice', 'Bob', None, 'Diana'],
    'Age': [25, np.nan, 35, 28],
    'Score': [88.5, 92.0, np.nan, 95.1]
})

print("Original:")
print(df)

print("\\nDrop rows with ANY null:")
print(df.dropna())

print("\\nFill Age nulls with mean:")
df2 = df.copy()
df2['Age'] = df2['Age'].fillna(df2['Age'].mean())
print(df2)""",
                "expected": "Cleaned DataFrames",
                "quiz": {
                    "question": "How do you fill all NaN values in a column with 0?",
                    "options": ["df['col'].replace(NaN, 0)", "df['col'].fillna(0)", "df['col'].fill(0)", "df['col'].dropna(0)"],
                    "answer": 1,
                    "explanation": "`fillna(0)` replaces all NaN values with 0. `replace` works differently and `fill` doesn't exist."
                }
            },
        ],
        "Intermediate": [
            {
                "title": "GroupBy & Aggregation",
                "concept": """`.groupby()` splits data into groups, then you apply aggregation functions.
The split-apply-combine pattern is one of pandas' most powerful tools.""",
                "code": """import pandas as pd

df = pd.DataFrame({
    'Department': ['HR','IT','IT','HR','Finance','Finance','IT'],
    'Employee': ['Ana','Ben','Cara','Dan','Eva','Fay','Gus'],
    'Salary': [45000, 80000, 75000, 50000, 90000, 85000, 70000],
    'Years': [2, 5, 3, 4, 8, 6, 2]
})

# Single aggregation
print("Avg salary by dept:")
print(df.groupby('Department')['Salary'].mean().round(0))

# Multiple aggregations
print("\\nMultiple aggs:")
print(df.groupby('Department').agg(
    Avg_Salary=('Salary', 'mean'),
    Max_Salary=('Salary', 'max'),
    Headcount=('Employee', 'count')
).round(0))""",
                "expected": "Grouped aggregation tables",
                "quiz": {
                    "question": "What does `df.groupby('A')['B'].mean()` return?",
                    "options": ["Mean of all B values", "Mean of B for each group in A", "A DataFrame", "A list"],
                    "answer": 1,
                    "explanation": "It returns a Series with the mean of column B for each unique value in column A."
                }
            },
            {
                "title": "Merging & Joining",
                "concept": """Combine DataFrames with `merge()` (like SQL JOIN) or `concat()` (stack them).
Types: inner (intersection), left, right, outer (union).""",
                "code": """import pandas as pd

employees = pd.DataFrame({
    'emp_id': [1, 2, 3, 4],
    'name': ['Alice', 'Bob', 'Charlie', 'Diana'],
    'dept_id': [10, 20, 10, 30]
})
departments = pd.DataFrame({
    'dept_id': [10, 20, 30],
    'dept_name': ['Engineering', 'Marketing', 'Finance']
})

# Inner join (default)
merged = pd.merge(employees, departments, on='dept_id')
print("Inner merge:")
print(merged)

# Left join
sales = pd.DataFrame({'emp_id': [1, 2, 5], 'sales': [100, 200, 150]})
left = pd.merge(employees, sales, on='emp_id', how='left')
print("\\nLeft merge (keeps all employees):")
print(left)""",
                "expected": "Merged DataFrames",
                "quiz": {
                    "question": "Which join keeps ALL rows from the left DataFrame, even with no match?",
                    "options": ["inner", "right", "left", "outer"],
                    "answer": 2,
                    "explanation": "`how='left'` keeps all rows from the left DataFrame, filling NaN where there's no match on the right."
                }
            },
            {
                "title": "Apply & Lambda",
                "concept": """`.apply()` runs a function on each row or column.
Great for custom transformations that can't be done with built-in methods.""",
                "code": """import pandas as pd

df = pd.DataFrame({
    'Name': ['alice smith', 'BOB JONES', 'charlie brown'],
    'Score': [88, 45, 72],
    'Price': [1500, 3200, 800]
})

# Apply to column (element-wise)
df['Name_Clean'] = df['Name'].apply(lambda x: x.title())

# Apply custom function
def grade(score):
    if score >= 90: return 'A'
    elif score >= 75: return 'B'
    elif score >= 60: return 'C'
    else: return 'F'

df['Grade'] = df['Score'].apply(grade)

# Apply across rows (axis=1)
df['Category'] = df.apply(
    lambda row: 'Premium' if row['Price'] > 1000 and row['Score'] > 50 else 'Standard',
    axis=1
)

print(df)""",
                "expected": "DataFrame with new computed columns",
                "quiz": {
                    "question": "What does `axis=1` mean in `.apply(func, axis=1)`?",
                    "options": ["Apply to each column", "Apply to each row", "Apply to index", "Apply twice"],
                    "answer": 1,
                    "explanation": "`axis=1` means the function receives each ROW as a Series. `axis=0` (default) passes each column."
                }
            },
            {
                "title": "String Operations",
                "concept": """Pandas string methods let you clean and transform text data fast.
Use `.str.lower()`, `.str.contains()`, `.str.replace()`, `.str.extract()`, and `.str.len()`.""",
                "code": """import pandas as pd

df = pd.DataFrame({
    'name': ['juan DELA CRUZ', 'maria santos', 'PEDRO Reyes', 'Ana GARCIA'],
    'email': ['juan@company.com', 'MariaS@work.net', 'pedro@example.com', 'ana@company.com'],
    'notes': ['Delayed order', 'urgent shipment', 'follow-up needed', 'New client']
})

# Clean casing
cs = df['name'].str.title()
df['clean_name'] = cs

# Find company email addresses
is_company = df['email'].str.contains('@company\\.com', case=False, regex=True)
df['company_email'] = is_company

# Extract first name and note length
first_names = df['name'].str.split().str[0].str.title()
df['first_name'] = first_names
df['note_length'] = df['notes'].str.len()

print(df)
print("\nCompany emails:")
print(df[df['company_email']])""",
                "expected": "Text cleaned and new string columns created",
                "quiz": {
                    "question": "Which pandas accessor is used for string operations on Series?",
                    "options": ["df.str", "df['col'].str", "df['col'].string", "df.strings"],
                    "answer": 1,
                    "explanation": "Use the `.str` accessor on a Series, e.g. `df['col'].str.lower()`."
                }
            },
            {
                "title": "Pivot Tables",
                "concept": """Pivot tables reshape data for summary analysis — like Excel pivot tables.
Use `pivot_table()` to cross-tabulate and aggregate.""",
                "code": """import pandas as pd

df = pd.DataFrame({
    'Month': ['Jan','Jan','Feb','Feb','Mar','Mar'],
    'Product': ['A','B','A','B','A','B'],
    'Sales': [100, 150, 120, 130, 90, 200],
    'Units': [10, 15, 12, 13, 9, 20]
})

pivot = pd.pivot_table(
    df,
    values='Sales',
    index='Month',
    columns='Product',
    aggfunc='sum',
    margins=True,      # adds totals row/col
    margins_name='Total'
)

print("Sales Pivot Table:")
print(pivot)

# Heatmap-style with multiple values
pivot2 = pd.pivot_table(df, values=['Sales','Units'],
                         index='Month', columns='Product',
                         aggfunc='sum')
print("\\nMulti-value pivot:")
print(pivot2)""",
                "expected": "Pivot tables with margins",
                "quiz": {
                    "question": "What does `margins=True` add to a pivot table?",
                    "options": ["Border styling", "Row and column totals", "Extra index", "NaN handling"],
                    "answer": 1,
                    "explanation": "`margins=True` adds subtotal rows and columns (named 'All' by default) showing aggregated totals."
                }
            },
        ],
        "Advanced": [
            {
                "title": "MultiIndex & Advanced Indexing",
                "concept": """MultiIndex creates hierarchical row/column labels, enabling powerful data manipulation.
Use `.xs()`, `.swaplevel()`, and `.unstack()` to navigate multi-level data.""",
                "code": """import pandas as pd
import numpy as np

arrays = [
    ['Q1','Q1','Q2','Q2','Q3','Q3'],
    ['North','South','North','South','North','South']
]
index = pd.MultiIndex.from_arrays(arrays, names=['Quarter','Region'])
df = pd.DataFrame({
    'Revenue': [100,80,120,95,110,105],
    'Costs': [60,50,70,55,65,60]
}, index=index)

print("MultiIndex DataFrame:")
print(df)

print("\\nQ1 slice:")
print(df.loc['Q1'])

print("\\nNorth across all quarters:")
print(df.xs('North', level='Region'))

print("\\nUnstack Region to columns:")
print(df['Revenue'].unstack('Region'))""",
                "expected": "MultiIndex DataFrame and slices",
                "quiz": {
                    "question": "What does `.unstack()` do to a MultiIndex?",
                    "options": ["Removes the index", "Moves inner index level to columns", "Sorts the index", "Resets to RangeIndex"],
                    "answer": 1,
                    "explanation": "`.unstack()` pivots the innermost (or specified) index level into column labels, reshaping the DataFrame."
                }
            },
            {
                "title": "Time Series Analysis",
                "concept": """Pandas has first-class support for time series: date parsing, resampling,
rolling windows, and time-based indexing with `DatetimeIndex`.""",
                "code": """import pandas as pd
import numpy as np

np.random.seed(42)
dates = pd.date_range('2024-01-01', periods=90, freq='D')
df = pd.DataFrame({
    'date': dates,
    'sales': np.random.randint(100, 500, 90) + np.sin(np.arange(90)*0.2)*50
})
df.set_index('date', inplace=True)

print("Daily head:")
print(df.head(3))

print("\\nMonthly resampled (sum):")
print(df.resample('ME').sum().round(0))

print("\\n7-day rolling average:")
df['rolling_7'] = df['sales'].rolling(7).mean()
print(df[['sales','rolling_7']].tail(5).round(2))""",
                "expected": "Time series with resampling and rolling",
                "quiz": {
                    "question": "What does `.resample('ME').sum()` do?",
                    "options": ["Resamples every minute", "Aggregates by month-end", "Removes missing entries", "Sorts by date"],
                    "answer": 1,
                    "explanation": "'ME' means Month End frequency. `resample('ME').sum()` groups all rows by month and sums them."
                }
            },
            {
                "title": "Memory Optimization",
                "concept": """Large DataFrames can eat GBs of RAM. Optimize with:
downcasting numeric types, using `category` dtype for low-cardinality strings.""",
                "code": """import pandas as pd
import numpy as np

np.random.seed(0)
df = pd.DataFrame({
    'id': np.arange(100000),
    'category': np.random.choice(['A','B','C','D'], 100000),
    'value': np.random.rand(100000) * 1000,
    'count': np.random.randint(0, 1000, 100000)
})

def memory_mb(df):
    return df.memory_usage(deep=True).sum() / 1024**2

print(f"Before: {memory_mb(df):.2f} MB")
print(df.dtypes)

# Optimize
df_opt = df.copy()
df_opt['id'] = pd.to_numeric(df_opt['id'], downcast='integer')
df_opt['category'] = df_opt['category'].astype('category')
df_opt['value'] = df_opt['value'].astype('float32')
df_opt['count'] = pd.to_numeric(df_opt['count'], downcast='integer')

print(f"\\nAfter: {memory_mb(df_opt):.2f} MB")
print(df_opt.dtypes)""",
                "expected": "Memory reduced significantly",
                "quiz": {
                    "question": "Which dtype saves the most memory for a column with only 5 unique string values repeated 1M times?",
                    "options": ["object", "str", "category", "string"],
                    "answer": 2,
                    "explanation": "`category` dtype stores only the unique values once and uses integer codes for the rest — far more efficient than `object` for low-cardinality strings."
                }
            },
        ]
    },
    "🔢 NumPy": {
        "Basic": [
            {
                "title": "Creating Arrays",
                "concept": """NumPy arrays (`ndarray`) are the foundation of scientific Python.
Faster than lists, support vectorized operations, and underpin pandas.""",
                "code": """import numpy as np

# From a list
a = np.array([1, 2, 3, 4, 5])
print("1D array:", a)
print("dtype:", a.dtype)

# 2D array
b = np.array([[1,2,3],[4,5,6]])
print("\\n2D array:")
print(b)
print("Shape:", b.shape, "| ndim:", b.ndim)

# Built-in constructors
print("\\nzeros(3):", np.zeros(3))
print("ones((2,3)):\\n", np.ones((2,3)))
print("arange(0,10,2):", np.arange(0,10,2))
print("linspace(0,1,5):", np.linspace(0,1,5))
print("eye(3):\\n", np.eye(3))""",
                "expected": "Various NumPy arrays",
                "quiz": {
                    "question": "What does `np.linspace(0, 1, 5)` return?",
                    "options": ["[0,1,2,3,4]", "5 zeros", "5 evenly spaced values from 0 to 1", "[0.0, 0.5, 1.0]"],
                    "answer": 2,
                    "explanation": "`linspace(start, stop, num)` returns `num` evenly spaced points INCLUDING both endpoints: [0, 0.25, 0.5, 0.75, 1.0]"
                }
            },
            {
                "title": "Array Operations",
                "concept": """NumPy operations are vectorized — they apply element-wise automatically.
No loops needed! This makes NumPy 10–100x faster than pure Python.""",
                "code": """import numpy as np

a = np.array([1, 2, 3, 4, 5])
b = np.array([10, 20, 30, 40, 50])

print("a + b:", a + b)
print("a * b:", a * b)
print("a ** 2:", a ** 2)
print("b / a:", b / a)

# Universal functions (ufuncs)
print("\\nsqrt(a):", np.sqrt(a))
print("log(a):", np.log(a).round(3))
print("exp(a):", np.exp(a).round(2))

# Comparison (returns bool array)
print("\\na > 2:", a > 2)
print("a[a > 2]:", a[a > 2])   # Boolean indexing""",
                "expected": "Element-wise vectorized results",
                "quiz": {
                    "question": "What does `a[a > 3]` do when `a = np.array([1,2,3,4,5])`?",
                    "options": ["Returns True/False", "Returns [4, 5]", "Returns indices [3,4]", "Raises error"],
                    "answer": 1,
                    "explanation": "Boolean indexing filters the array — `a > 3` creates [F,F,F,T,T] and `a[...]` returns elements where True: [4, 5]."
                }
            },
            {
                "title": "Reshaping Arrays",
                "concept": """Change array shape with `reshape()`, flatten with `ravel()`,
transpose with `.T`, and add dimensions with `np.newaxis`.""",
                "code": """import numpy as np

a = np.arange(12)
print("Original:", a)

# Reshape
b = a.reshape(3, 4)
print("\\nReshape to (3,4):")
print(b)

# Transpose
print("\\nTransposed (4,3):")
print(b.T)

# Flatten
print("\\nFlattened:", b.ravel())

# Add dimension (useful for broadcasting)
col = a[:4].reshape(-1, 1)   # -1 means infer
print("\\nColumn vector shape:", col.shape)
print(col.T)""",
                "expected": "Reshaped arrays",
                "quiz": {
                    "question": "What shape does `np.arange(24).reshape(2, -1, 4)` produce?",
                    "options": ["(2, 24, 4)", "(2, 3, 4)", "(2, 4, 4)", "Error"],
                    "answer": 1,
                    "explanation": "-1 means 'infer this dimension'. Total elements = 24, 2×?×4 = 24, so ? = 3. Shape = (2, 3, 4)."
                }
            },
        ],
        "Intermediate": [
            {
                "title": "Broadcasting",
                "concept": """Broadcasting lets NumPy operate on arrays of different shapes.
The smaller array is 'broadcast' across the larger — no copies made.""",
                "code": """import numpy as np

# Scalar broadcast
a = np.array([1,2,3,4,5])
print("a + 10:", a + 10)
print("a * 3:", a * 3)

# 1D + 2D broadcast
matrix = np.array([[1,2,3],[4,5,6],[7,8,9]])
row = np.array([10, 20, 30])
print("\\nMatrix + row (broadcast across rows):")
print(matrix + row)

# Column vector broadcast
col = np.array([[100],[200],[300]])
print("\\nMatrix + column (broadcast across cols):")
print(matrix + col)

# Normalize each row (real use case)
data = np.random.randint(1, 100, (4, 3))
normalized = (data - data.mean(axis=1, keepdims=True)) / data.std(axis=1, keepdims=True)
print("\\nRow-normalized data:")
print(normalized.round(3))""",
                "expected": "Broadcasted operation results",
                "quiz": {
                    "question": "Can you add arrays of shape (3, 1) and (1, 4)?",
                    "options": ["No — shapes don't match", "Yes — result shape (3, 4)", "Yes — result shape (1, 1)", "Yes — result shape (3, 1)"],
                    "answer": 1,
                    "explanation": "Broadcasting rules: dimensions are compared right-to-left. (3,1) + (1,4) → (3,4). A size-1 dimension stretches to match the other."
                }
            },
            {
                "title": "Linear Algebra",
                "concept": """NumPy's `linalg` module handles matrix operations used in ML and statistics:
dot products, matrix multiplication, determinants, eigenvalues, and solving systems.""",
                "code": """import numpy as np

A = np.array([[2, 1], [5, 3]])
B = np.array([[1, 0], [0, 1]])
v = np.array([8, 13])

# Matrix multiplication
print("A @ B (identity):")
print(A @ B)

# Determinant
print("\\ndet(A):", np.linalg.det(A))

# Inverse
print("\\nInverse of A:")
print(np.linalg.inv(A))

# Solve linear system Ax = v
x = np.linalg.solve(A, v)
print("\\nSolve Ax = v → x:", x)
print("Verify A @ x:", A @ x)

# Eigenvalues
vals, vecs = np.linalg.eig(A)
print("\\nEigenvalues:", vals.round(4))""",
                "expected": "Linear algebra computations",
                "quiz": {
                    "question": "What does `np.linalg.solve(A, b)` compute?",
                    "options": ["A + b", "A @ b", "x where A @ x = b", "b / A"],
                    "answer": 2,
                    "explanation": "`solve(A, b)` finds x such that A·x = b — solving a system of linear equations. More numerically stable than `inv(A) @ b`."
                }
            },
            {
                "title": "Statistics with NumPy",
                "concept": """NumPy provides fast statistical functions over entire arrays or along specific axes.
Essential for data analysis and building ML algorithms from scratch.""",
                "code": """import numpy as np

np.random.seed(42)
data = np.random.normal(loc=100, scale=15, size=(5, 4))

print("Data:")
print(data.round(2))

print("\\n--- Overall stats ---")
print(f"Mean:   {data.mean():.2f}")
print(f"Std:    {data.std():.2f}")
print(f"Median: {np.median(data):.2f}")
print(f"Min/Max: {data.min():.2f} / {data.max():.2f}")

print("\\n--- Column means (axis=0) ---")
print(data.mean(axis=0).round(2))

print("\\n--- Row means (axis=1) ---")
print(data.mean(axis=1).round(2))

# Percentiles
print("\\n25th/75th percentile:", np.percentile(data, [25, 75]).round(2))

# Correlation matrix
corr = np.corrcoef(data.T)
print("\\nCorrelation matrix:")
print(corr.round(3))""",
                "expected": "Statistical summaries",
                "quiz": {
                    "question": "What does `data.mean(axis=0)` compute for a (5, 4) array?",
                    "options": ["Mean of all 20 values", "4 column means", "5 row means", "Mean of first row"],
                    "answer": 1,
                    "explanation": "`axis=0` collapses across rows (the 0th dimension), giving one mean per column — a shape-(4,) result."
                }
            },
        ],
        "Advanced": [
            {
                "title": "Vectorization & Performance",
                "concept": """Vectorized code replaces Python loops with NumPy operations — orders of magnitude faster.
Use `timeit` to measure, and avoid explicit Python `for` loops over arrays.""",
                "code": """import numpy as np
import time

n = 1_000_000
a = np.random.rand(n)
b = np.random.rand(n)

# Python loop (slow)
start = time.perf_counter()
result_loop = [a[i] * b[i] + a[i]**2 for i in range(n)]
loop_time = time.perf_counter() - start

# NumPy vectorized (fast)
start = time.perf_counter()
result_np = a * b + a**2
np_time = time.perf_counter() - start

print(f"Python loop: {loop_time*1000:.1f} ms")
print(f"NumPy:       {np_time*1000:.1f} ms")
print(f"Speedup:     {loop_time/np_time:.0f}x faster")

# np.where — vectorized if-else
scores = np.random.randint(0, 100, 10)
labels = np.where(scores >= 60, 'Pass', 'Fail')
print("\\nScores:", scores)
print("Labels:", labels)""",
                "expected": "NumPy ~50-200x faster than loops",
                "quiz": {
                    "question": "What is `np.where(condition, x, y)` equivalent to?",
                    "options": ["np.filter()", "Element-wise if condition then x else y", "np.select()", "Loop with if/else"],
                    "answer": 1,
                    "explanation": "`np.where(cond, x, y)` returns x where cond is True, y elsewhere — a vectorized ternary operator. No Python loop needed."
                }
            },
            {
                "title": "Fancy Indexing & Structured Arrays",
                "concept": """Fancy indexing: use arrays of indices or booleans to select elements.
Structured arrays: NumPy arrays with named fields (like a table with dtypes).""",
                "code": """import numpy as np

# Fancy indexing
a = np.array([10, 20, 30, 40, 50, 60])
idx = np.array([0, 2, 5])
print("Fancy index [0,2,5]:", a[idx])

# 2D fancy indexing
matrix = np.arange(25).reshape(5, 5)
rows = np.array([0, 2, 4])
cols = np.array([1, 3, 4])
print("\\nSelected elements:", matrix[rows, cols])

# Structured array (like a typed table)
dtype = np.dtype([
    ('name', 'U20'),
    ('age', 'i4'),
    ('score', 'f8')
])
data = np.array([
    ('Alice', 25, 88.5),
    ('Bob', 30, 92.0),
    ('Charlie', 22, 78.3)
], dtype=dtype)

print("\\nStructured array:")
print(data)
print("\\nNames:", data['name'])
print("High scorers:", data[data['score'] > 85]['name'])""",
                "expected": "Fancy-indexed results and structured array",
                "quiz": {
                    "question": "Given `a = np.array([5,10,15,20])`, what does `a[[3,1,0]]` return?",
                    "options": ["[5,10,20]", "[20,10,5]", "[15,10,5]", "Error"],
                    "answer": 1,
                    "explanation": "Fancy indexing with `[3,1,0]` picks elements at positions 3, 1, 0 in that order: [20, 10, 5]."
                }
            },
            {
                "title": "FFT & Signal Processing",
                "concept": """Use NumPy's FFT to analyze periodic signals, detect frequency peaks, and filter noise.
This is the bridge from numeric arrays to real-world signal processing.""",
                "code": """import numpy as np
import matplotlib.pyplot as plt

# Create a noisy signal with two frequencies
fs = 1000  # sample rate
t = np.linspace(0, 1, fs, endpoint=False)
signal = 2*np.sin(2*np.pi*50*t) + 0.5*np.sin(2*np.pi*120*t)
signal += 0.8 * np.random.randn(fs)

# FFT
fft_vals = np.fft.rfft(signal)
freqs = np.fft.rfftfreq(len(signal), 1/fs)

# Power spectrum
power = np.abs(fft_vals)
peak_freq = freqs[np.argmax(power)]
print(f"Peak frequency: {peak_freq:.1f} Hz")
print("Top 5 frequencies:")
for f, p in sorted(zip(freqs, power), key=lambda x: x[1], reverse=True)[:5]:
    print(f"{f:.1f} Hz -> {p:.1f}")

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(freqs, power, color='#6366f1')
ax.set_xlim(0, 200)
ax.set_xlabel('Frequency (Hz)')
ax.set_ylabel('Amplitude')
ax.set_title('FFT Spectrum')
plt.tight_layout()
plt.show()""",
                "expected": "FFT peak frequency and spectrum plot",
                "quiz": {
                    "question": "What function computes the FFT of a signal in NumPy?",
                    "options": ["np.fft.rfft()", "np.signal.fft()", "np.fft.fftshift()", "np.freq.fft()"],
                    "answer": 0,
                    "explanation": "NumPy's real FFT is `np.fft.rfft()`. Use `np.fft.fftfreq()` or `np.fft.rfftfreq()` for frequency bins."
                }
            },
        ]
    },
    "🔗 Pandas + NumPy Together": {
        "Intermediate": [
            {
                "title": "DataFrame ↔ ndarray Interoperability",
                "concept": """Learn how pandas and NumPy play together: convert DataFrames to ndarrays for fast numeric work and bring results back into labeled tables.""",
                "code": """import pandas as pd
import numpy as np

df = pd.DataFrame({
    'Line': ['A','B','C','D'],
    'Yield': [0.83, 0.87, 0.79, 0.91],
    'Temp': [128, 132, 126, 130]
})
arr = df[['Yield', 'Temp']].to_numpy()
print('NumPy array shape:', arr.shape)
print(arr)

# Compute in NumPy and restore labels
scaled = (arr - arr.mean(axis=0)) / arr.std(axis=0)
df_scaled = pd.DataFrame(scaled, columns=['Yield_z', 'Temp_z'])
print('\nScaled DataFrame:')
print(df_scaled)
""",
                "expected": "Converted DataFrame to ndarray, transformed values, and restored labels",
                "quiz": {
                    "question": "What method converts selected DataFrame columns to a NumPy array?",
                    "options": ["df.to_numpy()", "np.array(df)", "df.values", "All of the above"],
                    "answer": 3,
                    "explanation": "`df.to_numpy()` and `df.values` both give ndarray output. `np.array(df)` may also work but `to_numpy()` is the pandas-recommended API."
                }
            },
            {
                "title": "Numeric Features from Text",
                "concept": """Combine pandas string extraction with NumPy vector math: extract numeric features from text and prepare them for modeling.""",
                "code": """import pandas as pd
import numpy as np

df = pd.DataFrame({
    'item': ['Sugar-120', 'Sugar-110', 'Molasses-85', 'Sugar-130'],
    'qty': [1200, 980, 760, 1450]
})
df['grade'] = df['item'].str.extract(r'-(\d+)$').astype(int)
df['normalized'] = (df['grade'] - df['grade'].mean()) / df['grade'].std()
print(df)
print('\nAverage normalized grade:', df['normalized'].mean().round(3))
""",
                "expected": "Extracted numeric grade values and normalized them",
                "quiz": {
                    "question": "Which method extracts numbers from strings into a DataFrame column?",
                    "options": [".str.extract()", ".str.split()", ".apply(int)", ".astype('int')"],
                    "answer": 0,
                    "explanation": ".str.extract() can use a regex to capture digits from strings and return them as a Series."
                }
            },
        ],
        "Advanced": [
            {
                "title": "Time Series + NumPy Arrays",
                "concept": """Use pandas for timestamps and NumPy for numeric transforms: resample a signal, compute rolling arrays, and detect peaks.""",
                "code": """import pandas as pd
import numpy as np

idx = pd.date_range('2024-01-01', periods=120, freq='H')
df = pd.DataFrame({'power': np.sin(np.linspace(0, 8*np.pi, 120)) * 10 + 100}, index=idx)
rolling = df['power'].rolling(6).mean()
array = rolling.to_numpy()
peaks = np.where((array[1:-1] > array[:-2]) & (array[1:-1] > array[2:]))[0] + 1
print('Rolling mean head:')
print(rolling.head())
print('\nPeak positions in NumPy index:', peaks)
""",
                "expected": "Rolling statistics and peak locations using pandas and NumPy",
                "quiz": {
                    "question": "What does `.to_numpy()` return from a pandas Series?",
                    "options": ["A list", "A NumPy ndarray", "A pandas array", "A dict"],
                    "answer": 1,
                    "explanation": "`.to_numpy()` converts the Series to a NumPy ndarray for numeric operations."
                }
            },
            {
                "title": "Reshape + Merge Numeric Results",
                "concept": """Combine DataFrame merges with NumPy reshaping: create summary arrays, reshape them, and merge back into a clean pandas table.""",
                "code": """import pandas as pd
import numpy as np

df = pd.DataFrame({
    'product': ['A','A','B','B','C','C'],
    'month': ['Jan','Feb','Jan','Feb','Jan','Feb'],
    'revenue': [100, 120, 90, 105, 65, 75]
})
summary = df.pivot_table(index='product', columns='month', values='revenue').fillna(0)
arr = summary.to_numpy()
reshaped = arr.reshape(-1, 1)
print('Summary table:')
print(summary)
print('\nReshaped array:')
print(reshaped)
""",
                "expected": "Pivoted revenue table, converted to ndarray, and reshaped for numeric work",
                "quiz": {
                    "question": "What shape does a (3,2) array become after `.reshape(-1,1)`?",
                    "options": ["(3,2)", "(6,1)", "(1,6)", "(2,3)"],
                    "answer": 1,
                    "explanation": "Reshaping to (-1,1) turns a 3x2 matrix into a 6x1 column vector."
                }
            },
        ]
    }
}

# ─── PRACTICE PROBLEMS ───────────────────────────────────────────────────────
PRACTICE_PROBLEMS = [
    {
        "id": "p01",
        "title": "Monthly Energy Consumption Report",
        "difficulty": "Basic",
        "topic": "Pandas · GroupBy · Aggregation",
        "context": "You are an energy coordinator at an industrial facility. Given daily meter readings across three feeders, compute the monthly total and average energy consumption per feeder, then flag any day where consumption exceeded 500 kWh.",
        "dataset": """\
# Sample dataset — paste this at the top of your solution
import pandas as pd
import numpy as np

data = {
    'Date': pd.date_range('2024-01-01', periods=30, freq='D'),
    'MF1_kWh': [312, 298, 450, 512, 480, 390, 275, 501, 488, 320,
                 340, 295, 510, 470, 388, 402, 315, 498, 465, 330,
                 288, 501, 477, 395, 310, 492, 460, 325, 285, 505],
    'MF2_kWh': [180, 175, 210, 195, 220, 185, 165, 230, 215, 190,
                 178, 172, 225, 198, 212, 188, 170, 228, 210, 182,
                 168, 218, 205, 192, 175, 222, 208, 185, 162, 235],
    'MF3_kWh': [95, 102, 88, 115, 98, 110, 92, 120, 105, 99,
                 97, 104, 90, 118, 101, 112, 94, 122, 107, 96,
                 98, 106, 91, 116, 100, 113, 95, 121, 108, 97],
}
df = pd.DataFrame(data)
""",
        "hint": "Use `.sum()` and `.mean()` on the numeric columns. For flagging, use a boolean condition across all three feeder columns with `.any(axis=1)`.",
        "solution": """\
import pandas as pd
import numpy as np

data = {
    'Date': pd.date_range('2024-01-01', periods=30, freq='D'),
    'MF1_kWh': [312, 298, 450, 512, 480, 390, 275, 501, 488, 320,
                 340, 295, 510, 470, 388, 402, 315, 498, 465, 330,
                 288, 501, 477, 395, 310, 492, 460, 325, 285, 505],
    'MF2_kWh': [180, 175, 210, 195, 220, 185, 165, 230, 215, 190,
                 178, 172, 225, 198, 212, 188, 170, 228, 210, 182,
                 168, 218, 205, 192, 175, 222, 208, 185, 162, 235],
    'MF3_kWh': [95, 102, 88, 115, 98, 110, 92, 120, 105, 99,
                 97, 104, 90, 118, 101, 112, 94, 122, 107, 96,
                 98, 106, 91, 116, 100, 113, 95, 121, 108, 97],
}
df = pd.DataFrame(data)

# 1. Monthly totals and averages
feeder_cols = ['MF1_kWh', 'MF2_kWh', 'MF3_kWh']
print("=== Monthly Totals (kWh) ===")
print(df[feeder_cols].sum().rename('Total'))

print("\\n=== Monthly Averages (kWh/day) ===")
print(df[feeder_cols].mean().round(1).rename('Avg/day'))

# 2. Flag days where ANY feeder exceeded 500 kWh
threshold = 500
df['High_Consumption_Day'] = (df[feeder_cols] > threshold).any(axis=1)
flagged = df[df['High_Consumption_Day']][['Date'] + feeder_cols]
print(f"\\n=== Days with any feeder > {threshold} kWh ===")
print(flagged.to_string(index=False))
print(f"Total flagged days: {len(flagged)}")
""",
    },
    {
        "id": "p02",
        "title": "Employee Salary Analysis & Grading",
        "difficulty": "Basic",
        "topic": "Pandas · Apply · String Operations",
        "context": "HR needs a clean report from a messy employee dataset. Standardize name casing, compute a performance grade based on KPI score, add a salary band label, and produce a summary count per department.",
        "dataset": """\
import pandas as pd

data = {
    'employee_name': ['juan DELA CRUZ', 'maria santos', 'PEDRO Reyes',
                       'ana GARCIA', 'jose MARTINEZ', 'rosa LOPEZ',
                       'carlos HERNANDEZ', 'lucia TORRES'],
    'department':    ['Operations', 'HR', 'Operations', 'Finance',
                      'IT', 'HR', 'IT', 'Finance'],
    'kpi_score':     [88, 45, 72, 95, 61, 78, 53, 90],
    'monthly_salary':[35000, 28000, 42000, 55000, 48000, 30000, 45000, 58000],
}
df = pd.DataFrame(data)
""",
        "hint": "Use `.apply(lambda x: x.title())` for name casing. Write a grade function and apply it to `kpi_score`. Use `pd.cut()` for salary bands. End with `groupby('department').size()`.",
        "solution": """\
import pandas as pd

data = {
    'employee_name': ['juan DELA CRUZ', 'maria santos', 'PEDRO Reyes',
                       'ana GARCIA', 'jose MARTINEZ', 'rosa LOPEZ',
                       'carlos HERNANDEZ', 'lucia TORRES'],
    'department':    ['Operations', 'HR', 'Operations', 'Finance',
                      'IT', 'HR', 'IT', 'Finance'],
    'kpi_score':     [88, 45, 72, 95, 61, 78, 53, 90],
    'monthly_salary':[35000, 28000, 42000, 55000, 48000, 30000, 45000, 58000],
}
df = pd.DataFrame(data)

# 1. Standardize names
df['name_clean'] = df['employee_name'].apply(lambda x: x.title())

# 2. KPI grade
def grade(score):
    if score >= 90: return 'Outstanding'
    elif score >= 75: return 'Proficient'
    elif score >= 60: return 'Satisfactory'
    else: return 'Needs Improvement'

df['grade'] = df['kpi_score'].apply(grade)

# 3. Salary band using pd.cut
bins = [0, 30000, 45000, 60000, float('inf')]
labels = ['Band 1', 'Band 2', 'Band 3', 'Band 4']
df['salary_band'] = pd.cut(df['monthly_salary'], bins=bins, labels=labels)

# 4. Clean report
report = df[['name_clean', 'department', 'kpi_score', 'grade', 'monthly_salary', 'salary_band']]
print("=== Employee Report ===")
print(report.to_string(index=False))

print("\\n=== Headcount per Department ===")
print(df.groupby('department').size().rename('headcount'))

print("\\n=== Avg KPI by Department ===")
print(df.groupby('department')['kpi_score'].mean().round(1))
""",
    },
    {
        "id": "p03",
        "title": "Inventory Missing Data Cleanup",
        "difficulty": "Basic",
        "topic": "Pandas · Missing Data · fillna / dropna",
        "context": "A warehouse inventory export has missing values scattered throughout. Clean the dataset: fill missing unit prices with the column median, fill missing stock quantities with 0, drop rows where both supplier and category are missing, and flag items that are low stock (< 10 units).",
        "dataset": """\
import pandas as pd
import numpy as np

data = {
    'item_code':   ['ITM001','ITM002','ITM003','ITM004','ITM005',
                    'ITM006','ITM007','ITM008','ITM009','ITM010'],
    'category':    ['Chemicals','Electrical',None,'Mechanical','Chemicals',
                    'Electrical','Mechanical',None,None,'Chemicals'],
    'supplier':    ['SupA','SupB','SupA',None,'SupC',
                    'SupB','SupA','SupC',None,'SupA'],
    'unit_price':  [1200, np.nan, 850, 3400, np.nan,
                    2100, 760, np.nan, 980, 1450],
    'stock_qty':   [25, 8, np.nan, 42, 3,
                    np.nan, 15, 7, np.nan, 0],
}
df = pd.DataFrame(data)
""",
        "hint": "Use `fillna(df['col'].median())` for price, `fillna(0)` for stock. For dropping rows, use `df.dropna(subset=['supplier','category'], how='all')`. Boolean indexing handles low stock flagging.",
        "solution": """\
import pandas as pd
import numpy as np

data = {
    'item_code':   ['ITM001','ITM002','ITM003','ITM004','ITM005',
                    'ITM006','ITM007','ITM008','ITM009','ITM010'],
    'category':    ['Chemicals','Electrical',None,'Mechanical','Chemicals',
                    'Electrical','Mechanical',None,None,'Chemicals'],
    'supplier':    ['SupA','SupB','SupA',None,'SupC',
                    'SupB','SupA','SupC',None,'SupA'],
    'unit_price':  [1200, np.nan, 850, 3400, np.nan,
                    2100, 760, np.nan, 980, 1450],
    'stock_qty':   [25, 8, np.nan, 42, 3,
                    np.nan, 15, 7, np.nan, 0],
}
df = pd.DataFrame(data)

print("=== Original null counts ===")
print(df.isnull().sum())

# 1. Fill unit_price with median
price_median = df['unit_price'].median()
df['unit_price'] = df['unit_price'].fillna(price_median)
print(f"\\nFilled unit_price NaN with median: {price_median:.0f}")

# 2. Fill stock_qty with 0
df['stock_qty'] = df['stock_qty'].fillna(0)

# 3. Drop rows where BOTH supplier AND category are missing
before = len(df)
df = df.dropna(subset=['supplier', 'category'], how='all')
print(f"Dropped {before - len(df)} row(s) where both supplier and category were null")

# 4. Flag low stock (< 10 units)
df['low_stock'] = df['stock_qty'] < 10

print("\\n=== Cleaned Inventory ===")
print(df.to_string(index=False))

print("\\n=== Low Stock Items ===")
print(df[df['low_stock']][['item_code','category','stock_qty']].to_string(index=False))
""",
    },
    {
        "id": "p04",
        "title": "Sales Performance Pivot & Ranking",
        "difficulty": "Intermediate",
        "topic": "Pandas · Pivot Table · Merge · Rank",
        "context": "A regional sales team has transaction-level data. Build a pivot table of total revenue by region and product, add a rank column showing each region's revenue rank, then merge in a target table to compute % attainment per region.",
        "dataset": """\
import pandas as pd
import numpy as np

np.random.seed(99)
n = 120
sales = pd.DataFrame({
    'region':  np.random.choice(['North','South','East','West'], n),
    'product': np.random.choice(['SugarRaw','SugarRef','Molasses'], n),
    'revenue': np.random.randint(50_000, 500_000, n),
    'units':   np.random.randint(10, 200, n),
})

targets = pd.DataFrame({
    'region': ['North','South','East','West'],
    'target': [8_000_000, 7_500_000, 6_000_000, 9_000_000],
})
""",
        "hint": "Use `pd.pivot_table` with `aggfunc='sum'` and `margins=True`. For ranking, use `.rank(ascending=False)` on the pivot totals. Merge with `pd.merge(pivot, targets, on='region')`.",
        "solution": """\
import pandas as pd
import numpy as np

np.random.seed(99)
n = 120
sales = pd.DataFrame({
    'region':  np.random.choice(['North','South','East','West'], n),
    'product': np.random.choice(['SugarRaw','SugarRef','Molasses'], n),
    'revenue': np.random.randint(50_000, 500_000, n),
    'units':   np.random.randint(10, 200, n),
})
targets = pd.DataFrame({
    'region': ['North','South','East','West'],
    'target': [8_000_000, 7_500_000, 6_000_000, 9_000_000],
})

# 1. Pivot table
pivot = pd.pivot_table(
    sales, values='revenue',
    index='region', columns='product',
    aggfunc='sum', margins=True, margins_name='Grand Total',
    fill_value=0
)
print("=== Revenue Pivot Table ===")
print(pivot.to_string())

# 2. Rank regions by grand total
region_totals = pivot.drop('Grand Total')['Grand Total'].reset_index()
region_totals.columns = ['region', 'total_revenue']
region_totals['rank'] = region_totals['total_revenue'].rank(ascending=False).astype(int)
region_totals = region_totals.sort_values('rank')

# 3. Merge with targets and compute attainment
region_totals = pd.merge(region_totals, targets, on='region')
region_totals['attainment_pct'] = (region_totals['total_revenue'] / region_totals['target'] * 100).round(1)

print("\\n=== Region Summary ===")
print(region_totals.to_string(index=False))
""",
    },
    {
        "id": "p05",
        "title": "Power Quality Anomaly Detection",
        "difficulty": "Intermediate",
        "topic": "Pandas · NumPy · Rolling Stats · Z-Score",
        "context": "You have hourly voltage readings from a power quality analyzer. Use a rolling 24-hour window to compute the mean and standard deviation, then flag readings that deviate more than 2 standard deviations from the rolling mean. Report how many anomalies exist per day.",
        "dataset": """\
import pandas as pd
import numpy as np

np.random.seed(7)
hours = pd.date_range('2024-03-01', periods=168, freq='h')  # 7 days
voltage = np.random.normal(220, 3, 168)
spike_idx = [12, 37, 55, 89, 102, 130, 145, 162]
voltage[spike_idx] += np.random.choice([-25, 25], len(spike_idx))
df = pd.DataFrame({'timestamp': hours, 'voltage_V': voltage.round(2)})
""",
        "hint": "Use `.rolling(window=24).mean()` and `.rolling(window=24).std()`. Compute z-score as `(value - rolling_mean) / rolling_std`. Flag where `abs(z) > 2`. Group by date with `.dt.date`.",
        "solution": """\
import pandas as pd
import numpy as np

np.random.seed(7)
hours = pd.date_range('2024-03-01', periods=168, freq='h')
voltage = np.random.normal(220, 3, 168)
spike_idx = [12, 37, 55, 89, 102, 130, 145, 162]
voltage[spike_idx] += np.random.choice([-25, 25], len(spike_idx))
df = pd.DataFrame({'timestamp': hours, 'voltage_V': voltage.round(2)})

window = 24
df['roll_mean'] = df['voltage_V'].rolling(window=window, min_periods=1).mean()
df['roll_std']  = df['voltage_V'].rolling(window=window, min_periods=1).std().fillna(1)
df['z_score']   = ((df['voltage_V'] - df['roll_mean']) / df['roll_std']).round(3)
df['anomaly']   = df['z_score'].abs() > 2

anomalies = df[df['anomaly']][['timestamp','voltage_V','roll_mean','z_score']]
print("=== Detected Anomalies ===")
print(anomalies.round(2).to_string(index=False))

df['date'] = df['timestamp'].dt.date
daily = df.groupby('date')['anomaly'].sum().rename('anomaly_count')
print("\\n=== Anomalies per Day ===")
print(daily[daily > 0])
print(f"\\nTotal anomalies: {df['anomaly'].sum()} / {len(df)} readings ({df['anomaly'].mean()*100:.1f}%)")
""",
    },
    {
        "id": "p06",
        "title": "Production Yield Matrix (NumPy)",
        "difficulty": "Intermediate",
        "topic": "NumPy · Broadcasting · Statistics",
        "context": "A sugar refinery tracks daily yield (ratio of refined sugar output to raw cane input) across 5 production lines over 6 shifts. Compute per-line efficiency (mean yield), normalize yields row-wise to [0,1], find the shift with the best overall yield, and compute the correlation matrix between production lines.",
        "dataset": """\
import numpy as np

np.random.seed(42)
# Shape: (6 shifts) x (5 production lines)
yields = np.random.normal(loc=0.84, scale=0.03, size=(6, 5)).clip(0.75, 0.95).round(4)
line_names  = ['Line A', 'Line B', 'Line C', 'Line D', 'Line E']
shift_names = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']
""",
        "hint": "Use `.mean(axis=0)` for per-line means. For normalization: `(row - row.min()) / (row.max() - row.min())` with `keepdims=True`. `np.argmax(yields.mean(axis=1))` gives best shift. `np.corrcoef(yields.T)` gives the 5x5 correlation matrix.",
        "solution": """\
import numpy as np

np.random.seed(42)
yields = np.random.normal(loc=0.84, scale=0.03, size=(6, 5)).clip(0.75, 0.95).round(4)
line_names  = ['Line A', 'Line B', 'Line C', 'Line D', 'Line E']
shift_names = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']

print("=== Yield Matrix ===")
header = "        " + "  ".join(f"{n:>8}" for n in line_names)
print(header)
for i, row in enumerate(yields):
    print(f"{shift_names[i]:>6}  " + "  ".join(f"{v:>8.4f}" for v in row))

# 1. Per-line efficiency
line_means = yields.mean(axis=0)
print("\\n=== Per-Line Mean Yield ===")
for name, mean in zip(line_names, line_means):
    print(f"  {name}: {mean:.4f}  ({mean*100:.2f}%)")

# 2. Row-wise normalization
row_min = yields.min(axis=1, keepdims=True)
row_max = yields.max(axis=1, keepdims=True)
norm = (yields - row_min) / (row_max - row_min)
print("\\n=== Normalized Yields (per shift) ===")
print(norm.round(3))

# 3. Best shift
shift_means = yields.mean(axis=1)
best_idx = np.argmax(shift_means)
print(f"\\n=== Best Shift: {shift_names[best_idx]} (avg yield {shift_means[best_idx]:.4f}) ===")

# 4. Correlation matrix
corr = np.corrcoef(yields.T)
print("\\n=== Line Correlation Matrix ===")
print("        " + "  ".join(f"{n:>8}" for n in line_names))
for i, row in enumerate(corr):
    print(f"{line_names[i]:>8}  " + "  ".join(f"{v:>8.3f}" for v in row))
""",
    },
    {
        "id": "p07",
        "title": "Customer Churn Risk Scoring",
        "difficulty": "Advanced",
        "topic": "Pandas · Weighted Score · GroupBy Rank",
        "context": "Compute a composite churn risk score = 0.4*(1 - tenure_norm) + 0.35*complaint_rate_norm + 0.25*bill_volatility_norm, where each component is min-max normalized. Rank customers within each plan type and flag the top 20% as High Risk.",
        "dataset": """\
import pandas as pd
import numpy as np

np.random.seed(55)
n = 50
customers = pd.DataFrame({
    'customer_id':    [f'C{i:03d}' for i in range(1, n+1)],
    'plan_type':      np.random.choice(['Basic','Standard','Premium'], n),
    'tenure_months':  np.random.randint(1, 72, n),
    'complaints_6mo': np.random.randint(0, 8, n),
    'avg_bill':       np.random.uniform(500, 2000, n).round(2),
    'bill_volatility':np.random.uniform(20, 400, n).round(2),
})
""",
        "hint": "Write a `minmax(series)` function returning `(s - s.min()) / (s.max() - s.min())`. Use `groupby('plan_type')['risk_score'].rank(pct=True)` for within-group percentile. Flag where pct_rank >= 0.80.",
        "solution": """\
import pandas as pd
import numpy as np

np.random.seed(55)
n = 50
customers = pd.DataFrame({
    'customer_id':    [f'C{i:03d}' for i in range(1, n+1)],
    'plan_type':      np.random.choice(['Basic','Standard','Premium'], n),
    'tenure_months':  np.random.randint(1, 72, n),
    'complaints_6mo': np.random.randint(0, 8, n),
    'avg_bill':       np.random.uniform(500, 2000, n).round(2),
    'bill_volatility':np.random.uniform(20, 400, n).round(2),
})

def minmax(series):
    return (series - series.min()) / (series.max() - series.min())

customers['tenure_norm']    = minmax(customers['tenure_months'])
customers['complaint_norm'] = minmax(customers['complaints_6mo'])
customers['volatility_norm']= minmax(customers['bill_volatility'])

customers['risk_score'] = (
    0.40 * (1 - customers['tenure_norm']) +
    0.35 * customers['complaint_norm']    +
    0.25 * customers['volatility_norm']
).round(4)

customers['within_plan_pct_rank'] = (
    customers.groupby('plan_type')['risk_score']
    .rank(pct=True).round(3)
)
customers['churn_risk'] = customers['within_plan_pct_rank'].apply(
    lambda r: 'HIGH' if r >= 0.80 else 'Normal'
)

cols = ['customer_id','plan_type','tenure_months','complaints_6mo',
        'bill_volatility','risk_score','within_plan_pct_rank','churn_risk']
result = customers[cols].sort_values(['plan_type','risk_score'], ascending=[True, False])
print("=== High-Risk Customers ===")
print(result[result['churn_risk']=='HIGH'].to_string(index=False))

print("\\n=== Risk Distribution by Plan ===")
print(customers.groupby(['plan_type','churn_risk']).size().unstack(fill_value=0))
""",
    },
    {
        "id": "p08",
        "title": "Monte Carlo Sugar Price Simulation",
        "difficulty": "Advanced",
        "topic": "NumPy · Monte Carlo · GBM · Statistics",
        "context": "Simulate 10,000 price paths of Philippine raw sugar over 30 trading days using Geometric Brownian Motion. Compute the 5th-percentile VaR, the probability of price falling below ₱1,600/Lkg, and plot the distribution of final prices.",
        "dataset": """\
import numpy as np
import matplotlib.pyplot as plt

# Philippine mill-gate raw sugar (₱/Lkg)
S0    = 1_850.0   # current price
mu    = 0.0002    # daily drift
sigma = 0.015     # daily volatility
T     = 30        # trading days
n_sim = 10_000    # simulation paths
floor = 1_600.0   # downside floor for risk
""",
        "hint": "Generate `Z = np.random.randn(n_sim, T)`. Daily log-returns = `(mu - 0.5*sigma**2) + sigma*Z`. Use `np.cumprod(np.exp(returns), axis=1) * S0` for price paths. Final prices = last column. `np.percentile(final, 5)` gives VaR.",
        "solution": """\
import numpy as np
import matplotlib.pyplot as plt

S0, mu, sigma, T, n_sim, floor = 1_850.0, 0.0002, 0.015, 30, 10_000, 1_600.0
np.random.seed(42)

Z       = np.random.randn(n_sim, T)
returns = np.exp((mu - 0.5 * sigma**2) + sigma * Z)
paths   = S0 * np.cumprod(returns, axis=1)
final   = paths[:, -1]

var_5      = np.percentile(final, 5)
prob_below = (final < floor).mean()

print("=== GBM Sugar Price Simulation ===")
print(f"Starting price:      P{S0:,.2f}")
print(f"Mean final price:    P{final.mean():,.2f}")
print(f"Std dev (final):     P{final.std():,.2f}")
print(f"5th pct VaR:         P{var_5:,.2f}")
print(f"P(price < P{floor:,.0f}):  {prob_below*100:.2f}%")

fig, ax = plt.subplots(figsize=(9, 4))
ax.hist(final, bins=80, color='#6366f1', alpha=0.8, edgecolor='none')
ax.axvline(var_5, color='#f87171', lw=2, label=f'5th pct VaR P{var_5:,.0f}')
ax.axvline(floor, color='#fbbf24', lw=2, linestyle='--', label=f'Floor P{floor:,.0f}')
ax.axvline(final.mean(), color='#4ade80', lw=2, linestyle='--', label=f'Mean P{final.mean():,.0f}')
ax.set_xlabel('Final Price (P/Lkg)', color='#e2e8f0')
ax.set_ylabel('Frequency', color='#e2e8f0')
ax.set_title('GBM Sugar Price Simulation — Day 30 Distribution', color='#e2e8f0')
ax.legend(); ax.set_facecolor('#1e2139'); fig.patch.set_facecolor('#0f1117')
ax.tick_params(colors='#94a3b8')
plt.tight_layout()
plt.show()
""",
    },
    {
        "id": "p09",
        "title": "Financial Excel Upload & Cleanup",
        "difficulty": "Intermediate",
        "topic": "Pandas · Excel Upload · Date Parsing",
        "context": "A sales manager uploads a quarterly Excel export with a date column, blank cost values, and mixed number formatting. Load the file, parse the dates, fill missing costs with the product mean, and compute gross margin for each row.",
        "dataset": """\
# Simulated upload example — paste into the Sandbox
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'Invoice': ['Q1-01','Q1-02','Q1-03','Q1-04','Q1-05'],
    'Date': ['2024-01-05','2024-01-15','2024-01-22','2024-01-30','2024-02-03'],
    'Product': ['Refined Sugar','Raw Sugar','Molasses','Refined Sugar','Raw Sugar'],
    'Revenue': [12000, 8700, 5400, 13600, 9200],
    'Cost': [7800, np.nan, 3200, 8500, np.nan]
})
""",
        "hint": "Use `pd.to_datetime()` for the Date column, `.fillna()` with a group mean per product, and compute `gross_margin = revenue - cost`.",
        "solution": """\
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'Invoice': ['Q1-01','Q1-02','Q1-03','Q1-04','Q1-05'],
    'Date': ['2024-01-05','2024-01-15','2024-01-22','2024-01-30','2024-02-03'],
    'Product': ['Refined Sugar','Raw Sugar','Molasses','Refined Sugar','Raw Sugar'],
    'Revenue': [12000, 8700, 5400, 13600, 9200],
    'Cost': [7800, np.nan, 3200, 8500, np.nan]
})

df['Date'] = pd.to_datetime(df['Date'])
product_mean_cost = df.groupby('Product')['Cost'].transform('mean')
df['Cost'] = df['Cost'].fillna(product_mean_cost)
df['Gross_Margin'] = df['Revenue'] - df['Cost']
print(df)
print('\nTotal margin:', df['Gross_Margin'].sum())
""",
        "verification": {
            "fields": [
                {"label": "Total gross margin", "key": "margin", "expected": "25000"}
            ]
        }
    },
    {
        "id": "p10",
        "title": "String Matching for Customer Feedback",
        "difficulty": "Intermediate",
        "topic": "Pandas · String Operations · Boolean Filtering",
        "context": "Customer comments contain unstructured text. Create a clean sentiment flag for comments containing urgent keywords, normalize the text, and compute the share of urgent feedback.",
        "dataset": """\
import pandas as pd

df = pd.DataFrame({
    'comment': [
        'Please deliver ASAP',
        'order delayed',
        'Great service, thank you',
        'urgent shipment needed',
        'please follow up on quality issue'
    ]
})
""",
        "hint": "Use `.str.lower()`, `.str.contains()` with a regex, and `.mean()` on the boolean flag.",
        "solution": """\
import pandas as pd

df = pd.DataFrame({
    'comment': [
        'Please deliver ASAP',
        'order delayed',
        'Great service, thank you',
        'urgent shipment needed',
        'please follow up on quality issue'
    ]
})

df['comment_clean'] = df['comment'].str.lower()
keywords = r'(urgent|asap|delayed|follow up|quality issue)'
df['urgent'] = df['comment_clean'].str.contains(keywords, regex=True)
print(df)
print('\nUrgent ratio:', df['urgent'].mean())
""",
        "verification": {
            "fields": [
                {"label": "Urgent feedback count", "key": "urgent_count", "expected": "4"}
            ]
        }
    },
    {
        "id": "p11",
        "title": "Time Series Trend Detection",
        "difficulty": "Intermediate",
        "topic": "Pandas · Time Series · Rolling",
        "context": "Hourly production volume is noisy. Compute a 12-hour rolling average and identify the number of hours when the raw value exceeded the rolling average by more than 15%.",
        "dataset": """\
import pandas as pd
import numpy as np

np.random.seed(1)
hours = pd.date_range('2024-02-01', periods=72, freq='h')
volume = (np.sin(np.linspace(0, 8*np.pi, 72)) * 15 + 120 + np.random.randn(72) * 5).round(1)
df = pd.DataFrame({'timestamp': hours, 'volume': volume})
""",
        "hint": "Set the timestamp as the index, use `.rolling(12).mean()`, then compare raw volume to the rolling average. Count the rows where the ratio is > 1.15.",
        "solution": """\
import pandas as pd
import numpy as np

np.random.seed(1)
hours = pd.date_range('2024-02-01', periods=72, freq='h')
volume = (np.sin(np.linspace(0, 8*np.pi, 72)) * 15 + 120 + np.random.randn(72) * 5).round(1)
df = pd.DataFrame({'timestamp': hours, 'volume': volume})

df = df.set_index('timestamp')
df['rolling_12h'] = df['volume'].rolling(12, min_periods=1).mean()
df['spike'] = df['volume'] > df['rolling_12h'] * 1.15
print(df[['volume','rolling_12h','spike']].tail())
print('\nSpikes count:', df['spike'].sum())
""",
        "verification": {
            "fields": [
                {"label": "High-volume spike count", "key": "spike_count", "expected": "11"}
            ]
        }
    },
    {
        "id": "p12",
        "title": "FFT Peak Frequency Identification",
        "difficulty": "Advanced",
        "topic": "NumPy · FFT · Signal Processing",
        "context": "A sensor stream contains two dominant frequencies plus noise. Use FFT to identify the higher peak frequency in the spectrum.",
        "dataset": """\
import numpy as np

fs = 500
t = np.linspace(0, 1, fs, endpoint=False)
signal = 1.5*np.sin(2*np.pi*30*t) + 0.9*np.sin(2*np.pi*90*t) + 0.6*np.random.randn(fs)
""",
        "hint": "Compute `np.fft.rfft(signal)` and `np.fft.rfftfreq(len(signal), 1/fs)`, then find the frequency with the second-highest power.",
        "solution": """\
import numpy as np

fs = 500
t = np.linspace(0, 1, fs, endpoint=False)
signal = 1.5*np.sin(2*np.pi*30*t) + 0.9*np.sin(2*np.pi*90*t) + 0.6*np.random.randn(fs)

fft_vals = np.fft.rfft(signal)
freqs = np.fft.rfftfreq(len(signal), 1/fs)
power = np.abs(fft_vals)

ranking = sorted(zip(power, freqs), reverse=True)
for p, f in ranking[:4]:
    print(f"{f:.1f} Hz -> {p:.1f}")

peak = freqs[np.argmax(power)]
print('\nHighest peak frequency:', peak)
""",
        "verification": {
            "fields": [
                {"label": "Highest peak frequency", "key": "peak_freq", "expected": "30.0"}
            ]
        }
    },
    {
        "id": "p13",
        "title": "Feature Engineering with NumPy Arrays",
        "difficulty": "Advanced",
        "topic": "Pandas + NumPy Together · Feature Prep",
        "context": "Create features from production line sensor data by extracting values into NumPy, computing normalized deviations, then bringing them back into a pandas DataFrame.",
        "dataset": """\
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'line': ['A','B','C','D'],
    'sensor1': [12.5, 13.0, 11.8, 12.9],
    'sensor2': [8.3, 8.7, 8.1, 8.4],
    'sensor3': [5.2, 5.9, 5.4, 5.7]
})
""",
        "hint": "Use `df[['sensor1','sensor2','sensor3']].to_numpy()`, normalize each column, and assign the result back to new DataFrame columns.",
        "solution": """\
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'line': ['A','B','C','D'],
    'sensor1': [12.5, 13.0, 11.8, 12.9],
    'sensor2': [8.3, 8.7, 8.1, 8.4],
    'sensor3': [5.2, 5.9, 5.4, 5.7]
})

arr = df[['sensor1','sensor2','sensor3']].to_numpy()
means = arr.mean(axis=0)
stdevs = arr.std(axis=0)
normalized = (arr - means) / stdevs
for i, name in enumerate(['sensor1_norm', 'sensor2_norm', 'sensor3_norm']):
    df[name] = normalized[:, i]
print(df)
""",
        "verification": {
            "fields": [
                {"label": "Normalized sensor1 mean (approx)", "key": "sensor1_mean", "expected": "0.0"}
            ]
        }
    },
    {
        "id": "p14",
        "title": "Sales CSV Upload Analysis",
        "difficulty": "Intermediate",
        "topic": "Pandas · CSV Upload · Aggregation",
        "context": "A marketing analyst uploads a CSV of product sales. After loading it, compute total revenue per category and the percentage share of the top category.",
        "dataset": """\
import pandas as pd

df = pd.DataFrame({
    'category': ['A','A','B','B','C','C','A','B','C','C'],
    'revenue': [1200, 950, 780, 650, 910, 1020, 1100, 590, 880, 770]
})
""",
        "hint": "Use `.groupby('category')['revenue'].sum()` and divide the top category revenue by total revenue.",
        "solution": """\
import pandas as pd

df = pd.DataFrame({
    'category': ['A','A','B','B','C','C','A','B','C','C'],
    'revenue': [1200, 950, 780, 650, 910, 1020, 1100, 590, 880, 770]
})

totals = df.groupby('category')['revenue'].sum()
print(totals)
share = totals.max() / totals.sum() * 100
print(f"\nTop category share: {share:.1f}%")
""",
        "verification": {
            "fields": [
                {"label": "Top category revenue share (%)", "key": "top_share", "expected": "37.4"}
            ]
        }
    },
    {
        "id": "p15",
        "title": "Mixed Data Merge Challenge",
        "difficulty": "Advanced",
        "topic": "Pandas · Merge · Lookup",
        "context": "You have sales order data and a separate product master table. Merge them, compute the revenue per order, and flag any orders with unit price above the expected range.",
        "dataset": """\
import pandas as pd

df_orders = pd.DataFrame({
    'order_id': [101, 102, 103, 104, 105],
    'product': ['SugarRef','SugarRaw','Molasses','SugarRef','Molasses'],
    'units': [110, 95, 140, 75, 80]
})
df_products = pd.DataFrame({
    'product': ['SugarRef','SugarRaw','Molasses'],
    'price': [45, 38, 26],
    'max_price': [50, 42, 30]
})
""",
        "hint": "Use `pd.merge()` on product, compute `revenue=units*price`, and compare price to `max_price` after the join.",
        "solution": """\
import pandas as pd

df_orders = pd.DataFrame({
    'order_id': [101, 102, 103, 104, 105],
    'product': ['SugarRef','SugarRaw','Molasses','SugarRef','Molasses'],
    'units': [110, 95, 140, 75, 80]
})
df_products = pd.DataFrame({
    'product': ['SugarRef','SugarRaw','Molasses'],
    'price': [45, 38, 26],
    'max_price': [50, 42, 30]
})

merged = pd.merge(df_orders, df_products, on='product', how='left')
merged['revenue'] = merged['units'] * merged['price']
merged['above_expected'] = merged['price'] > merged['max_price']
print(merged)
print('\nOrders above expected price:', merged['above_expected'].sum())
""",
        "verification": {
            "fields": [
                {"label": "Orders above expected price", "key": "above_expected", "expected": "0"}
            ]
        }
    },
]

# ─── PROGRESS PERSISTENCE ────────────────────────────────────────────────────
SAVE_FILE = os.path.join(tempfile.gettempdir(), "data_mastery_progress.json")

def load_progress():
    """Load saved progress from disk."""
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
            return {
                'completed': set(data.get('completed', [])),
                'quiz_answers': data.get('quiz_answers', {}),
                'xp': data.get('xp', 0),
            }
        except Exception:
            pass
    return {'completed': set(), 'quiz_answers': {}, 'xp': 0}

def save_progress():
    """Save current progress to disk."""
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump({
                'completed': list(st.session_state['completed']),
                'quiz_answers': st.session_state['quiz_answers'],
                'xp': st.session_state['xp'],
            }, f)
    except Exception:
        pass

def export_progress_csv():
    """Export progress summary as CSV."""
    rows = []
    for lib, levels in CURRICULUM.items():
        for level, lessons in levels.items():
            for idx, lesson in enumerate(lessons):
                key = get_lesson_key(lib, level, idx)
                rows.append({
                    'section': lib,
                    'level': level,
                    'lesson': lesson['title'],
                    'completed': key in st.session_state['completed'],
                })
    df = pd.DataFrame(rows)
    summary = pd.DataFrame([{
        'section': 'SUMMARY',
        'level': '',
        'lesson': 'XP Earned',
        'completed': st.session_state['xp'],
    }, {
        'section': 'SUMMARY',
        'level': '',
        'lesson': 'Lessons Completed',
        'completed': len(st.session_state['completed']),
    }, {
        'section': 'SUMMARY',
        'level': '',
        'lesson': 'Total Lessons',
        'completed': total_lessons(),
    }])
    return pd.concat([summary, df], ignore_index=True).to_csv(index=False)


def reset_progress():
    """Wipe all progress — completed lessons, quizzes, XP."""
    st.session_state['completed'] = set()
    st.session_state['quiz_answers'] = {}
    st.session_state['xp'] = 0
    # Clear any cached code edits
    for key in list(st.session_state.keys()):
        if key.startswith('code_'):
            del st.session_state[key]
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)

def reset_lesson(lib, level, idx):
    """Reset a single lesson — unmark complete, clear quiz."""
    key = get_lesson_key(lib, level, idx)
    if key in st.session_state['completed']:
        st.session_state['completed'].discard(key)
        st.session_state['xp'] = max(0, st.session_state['xp'] - 20)
    quiz_key = f"quiz_{key}"
    if quiz_key in st.session_state['quiz_answers']:
        del st.session_state['quiz_answers'][quiz_key]
        st.session_state['xp'] = max(0, st.session_state['xp'] - 10)
    code_key = f"code_{key}"
    if code_key in st.session_state:
        del st.session_state[code_key]
    save_progress()

# ─── SESSION STATE ────────────────────────────────────────────────────────────
def init_state():
    # Load persisted progress on first run
    if 'progress_loaded' not in st.session_state:
        saved = load_progress()
        st.session_state['completed'] = saved['completed']
        st.session_state['quiz_answers'] = saved['quiz_answers']
        st.session_state['xp'] = saved['xp']
        st.session_state['progress_loaded'] = True

    defaults = {
        'page': 'landing',
        'current_lesson': None,
        'code_outputs': {},
        'confirm_reset': False,
        'theme': 'dark',
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()
render_theme_css(st.session_state.get('theme', 'dark'))

def total_lessons():
    total = 0
    for lib in CURRICULUM.values():
        for lvl in lib.values():
            total += len(lvl)
    return total

def get_lesson_key(lib, level, idx):
    return f"{lib}|{level}|{idx}"

def run_code(code, uploaded_df=None):
    stdout_capture = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = stdout_capture
    local_vars = {}
    error = None
    env = {"__builtins__": __builtins__, "pd": pd, "np": np,
           "plt": plt, "sns": sns}
    if uploaded_df is not None:
        env['uploaded_df'] = uploaded_df
    try:
        exec(code, env, local_vars)
    except Exception:
        error = traceback.format_exc()
    finally:
        sys.stdout = old_stdout
    output = stdout_capture.getvalue()
    return output, error, local_vars


def validate_practice_submission(pid, answers):
    prob = next((p for p in PRACTICE_PROBLEMS if p['id'] == pid), None)
    if not prob or 'verification' not in prob:
        return []
    results = []
    for field in prob['verification']['fields']:
        expected = field['expected']
        actual = str(answers.get(field['key'], '')).strip()
        correct = False
        if actual == '':
            correct = False
        else:
            try:
                exp = float(expected)
                act = float(actual)
                correct = abs(exp - act) < 0.1
            except Exception:
                correct = actual.lower() == str(expected).lower()
        results.append({
            'label': field['label'],
            'expected': expected,
            'actual': actual,
            'correct': correct,
        })
    return results

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🧠 DataMastery Lab")
    st.markdown("---")

    st.selectbox(
        "Theme",
        options=["dark", "light"],
        index=0 if st.session_state.get('theme', 'dark') == 'dark' else 1,
        key='theme',
        help='Toggle between dark and light themes',
    )
    render_theme_css(st.session_state.get('theme', 'dark'))

    completed = len(st.session_state['completed'])
    total = total_lessons()
    pct = int(completed / total * 100) if total > 0 else 0

    st.markdown(f"**Progress: {completed}/{total} lessons ({pct}%)**")
    st.markdown(f"""
    <div class="progress-bar-bg">
        <div class="progress-bar-fill" style="width:{pct}%"></div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"⚡ **XP: {st.session_state['xp']}**")

    st.download_button(
        "⬇️ Export Progress CSV",
        data=export_progress_csv(),
        file_name='data_mastery_progress.csv',
        mime='text/csv',
        use_container_width=True,
    )

    # Save indicator
    if os.path.exists(SAVE_FILE):
        st.markdown("<span style='color:#34d399;font-size:0.75rem'>💾 Progress auto-saved</span>", unsafe_allow_html=True)
    else:
        st.markdown("<span style='color:#94a3b8;font-size:0.75rem'>💾 No save file yet</span>", unsafe_allow_html=True)

    st.markdown("---")

    if st.button("🏠 Learning Path", use_container_width=True):
        st.session_state['page'] = 'landing'
        st.rerun()
    if st.button("🧪 Sandbox", use_container_width=True):
        st.session_state['page'] = 'sandbox'
        st.rerun()
    if st.button("📊 Cheat Sheet", use_container_width=True):
        st.session_state['page'] = 'cheatsheet'
        st.rerun()
    if st.button("🧩 Practice Problems", use_container_width=True):
        st.session_state['page'] = 'practice'
        st.rerun()

    st.markdown("---")

    # ── Reset controls ──────────────────────────────────────────────────────
    st.markdown("**⚙️ Progress**")

    if not st.session_state.get('confirm_reset', False):
        if st.button("🗑️ Reset ALL Progress", use_container_width=True):
            st.session_state['confirm_reset'] = True
            st.rerun()
    else:
        st.warning("This will erase ALL progress and XP. Are you sure?")
        col_yes, col_no = st.columns(2)
        with col_yes:
            if st.button("✅ Yes", use_container_width=True):
                reset_progress()
                st.session_state['confirm_reset'] = False
                st.session_state['page'] = 'landing'
                st.rerun()
        with col_no:
            if st.button("❌ No", use_container_width=True):
                st.session_state['confirm_reset'] = False
                st.rerun()

    st.markdown("---")
    st.markdown("**Curriculum**")
    for lib, levels in CURRICULUM.items():
        st.markdown(f"**{lib}**")
        for level, lessons in levels.items():
            badge_color = {"Basic": "#064e3b", "Intermediate": "#1e3a5f", "Advanced": "#4c1d95"}[level]
            badge_text_color = {"Basic": "#34d399", "Intermediate": "#60a5fa", "Advanced": "#a78bfa"}[level]
            done = sum(1 for i in range(len(lessons)) if get_lesson_key(lib, level, i) in st.session_state['completed'])
            st.markdown(
                f'<span style="background:{badge_color};color:{badge_text_color};padding:2px 8px;border-radius:10px;font-size:0.7rem;">{level}</span> '
                f'<span style="font-size:0.8rem;color:#94a3b8;">{done}/{len(lessons)}</span>',
                unsafe_allow_html=True
            )

# ─── PAGES ───────────────────────────────────────────────────────────────────

# LANDING PAGE
if st.session_state['page'] == 'landing':
    st.markdown("# 🧠 DataMastery Lab")
    st.markdown("*A guided learning experience for data professionals and aspiring analysts.*")
    st.markdown(
        "Learn Pandas and NumPy with interactive lessons, real datasets, and progress tracking. "
        "Start with the curriculum, practice problems, and the sandbox to build confidence quickly."
    )

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{len(st.session_state["completed"])}</div><div class="stat-label">Lessons Done</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{total_lessons()}</div><div class="stat-label">Total Lessons</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{st.session_state["xp"]}</div><div class="stat-label">XP Earned</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="stat-card"><div class="stat-number">{pct}%</div><div class="stat-label">Complete</div></div>', unsafe_allow_html=True)

    st.markdown("---")

    for lib, levels in CURRICULUM.items():
        st.markdown(f"## {lib}")
        for level, lessons in levels.items():
            colors = {"Basic": ("#064e3b","#34d399"), "Intermediate": ("#1e3a5f","#60a5fa"), "Advanced": ("#4c1d95","#a78bfa")}
            bg, fg = colors[level]
            st.markdown(f'<span style="background:{bg};color:{fg};padding:4px 14px;border-radius:20px;font-size:0.8rem;font-weight:600;">{level}</span>', unsafe_allow_html=True)

            cols = st.columns(min(len(lessons), 3))
            for i, lesson in enumerate(lessons):
                key = get_lesson_key(lib, level, i)
                done = key in st.session_state['completed']
                with cols[i % 3]:
                    status = "✅" if done else "📖"
                    st.markdown(f"""
                    <div class="lesson-card">
                        <h3>{status} {lesson['title']}</h3>
                        <p>{lesson['concept'][:80]}...</p>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"{'Review' if done else 'Start'}", key=f"btn_{key}"):
                        st.session_state['page'] = 'lesson'
                        st.session_state['current_lesson'] = (lib, level, i)
                        st.rerun()
        st.markdown("")

# LESSON PAGE
elif st.session_state['page'] == 'lesson' and st.session_state['current_lesson']:
    lib, level, idx = st.session_state['current_lesson']
    lesson = CURRICULUM[lib][level][idx]
    key = get_lesson_key(lib, level, idx)
    lessons_list = CURRICULUM[lib][level]

    # Navigation
    col_back, col_title, col_next = st.columns([1, 6, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state['page'] = 'landing'
            st.rerun()
    with col_next:
        if idx < len(lessons_list) - 1:
            if st.button("Next →"):
                st.session_state['current_lesson'] = (lib, level, idx + 1)
                st.rerun()

    colors = {"Basic": ("#064e3b","#34d399"), "Intermediate": ("#1e3a5f","#60a5fa"), "Advanced": ("#4c1d95","#a78bfa")}
    bg, fg = colors[level]
    st.markdown(f'<span style="background:{bg};color:{fg};padding:4px 14px;border-radius:20px;font-size:0.8rem;font-weight:600;">{lib} › {level}</span>', unsafe_allow_html=True)
    st.markdown(f"# {lesson['title']}")

    if key in st.session_state['completed']:
        st.success("✅ You've completed this lesson!")

    # Concept
    st.markdown("### 📚 Concept")
    st.markdown(f'<div class="concept-box">{lesson["concept"]}</div>', unsafe_allow_html=True)

    # Code
    st.markdown("### 💻 Code Example")
    tab1, tab2 = st.tabs(["✏️ Edit & Run", "📋 Read Only"])

    with tab1:
        code_key = f"code_{key}"
        if code_key not in st.session_state:
            st.session_state[code_key] = lesson['code']

        user_code = st.text_area("Edit the code below:", value=st.session_state[code_key], height=300, key=f"ta_{key}", label_visibility="collapsed")
        st.session_state[code_key] = user_code

        col_run, col_reset = st.columns([1, 1])
        with col_run:
            if st.button("▶ Run Code", key=f"run_{key}"):
                output, error, local_vars = run_code(user_code)
                if error:
                    st.markdown(f'<div class="error-box">{error}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="output-box">{output if output else "(No print output)"}</div>', unsafe_allow_html=True)
                    # Plot
                    if plt.get_fignums():
                        st.pyplot(plt.gcf())
                        plt.close('all')
                    # Mark done
                    if key not in st.session_state['completed']:
                        st.session_state['completed'].add(key)
                        st.session_state['xp'] += 20
                        save_progress()
                        st.balloons()
                    else:
                        save_progress()
        with col_reset:
            if st.button("↺ Reset Code", key=f"reset_{key}"):
                st.session_state[code_key] = lesson['code']
                st.rerun()

    with tab2:
        st.code(lesson['code'], language='python')

    # Quiz
    st.markdown("---")
    st.markdown("### 🧠 Knowledge Check")
    quiz = lesson['quiz']
    quiz_key = f"quiz_{key}"

    st.markdown(f"**{quiz['question']}**")

    if quiz_key not in st.session_state['quiz_answers']:
        for i, opt in enumerate(quiz['options']):
            if st.button(opt, key=f"quiz_{key}_{i}"):
                st.session_state['quiz_answers'][quiz_key] = i
                if i == quiz['answer']:
                    st.session_state['xp'] += 10
                save_progress()
                st.rerun()
    else:
        chosen = st.session_state['quiz_answers'][quiz_key]
        for i, opt in enumerate(quiz['options']):
            if i == quiz['answer']:
                st.markdown(f'<div class="quiz-option quiz-correct">✅ {opt}</div>', unsafe_allow_html=True)
            elif i == chosen:
                st.markdown(f'<div class="quiz-option quiz-wrong">❌ {opt}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="quiz-option">{opt}</div>', unsafe_allow_html=True)

        if chosen == quiz['answer']:
            st.success(f"🎉 Correct! {quiz['explanation']}")
        else:
            st.error(f"💡 {quiz['explanation']}")

        col_retry, col_reset_lesson = st.columns([1, 1])
        with col_retry:
            if st.button("🔄 Retry Quiz", key=f"retry_{key}"):
                del st.session_state['quiz_answers'][quiz_key]
                st.session_state['xp'] = max(0, st.session_state['xp'] - 10)
                save_progress()
                st.rerun()
        with col_reset_lesson:
            if st.button("🗑️ Reset This Lesson", key=f"reset_lesson_{key}"):
                reset_lesson(lib, level, idx)
                st.rerun()

# SANDBOX PAGE
elif st.session_state['page'] == 'sandbox':
    st.markdown("# 🧪 Code Sandbox")
    st.markdown("Write and run any pandas/numpy code freely.")

    starter = st.selectbox("Load a starter template:", [
        "Blank",
        "Pandas DataFrame",
        "NumPy Array Ops",
        "Matplotlib Plot",
        "Seaborn Heatmap",
        "GroupBy Analysis",
    ])

    templates = {
        "Blank": "import pandas as pd\nimport numpy as np\n\n# Your code here\n",
        "Pandas DataFrame": """import pandas as pd
import numpy as np

np.random.seed(42)
df = pd.DataFrame({
    'Name': ['Alice','Bob','Charlie','Diana','Eve'],
    'Score': np.random.randint(60, 100, 5),
    'Dept': ['HR','IT','IT','HR','Finance']
})
print(df)
print("\\nGrouped mean:")
print(df.groupby('Dept')['Score'].mean())""",
        "NumPy Array Ops": """import numpy as np

a = np.random.randn(4, 4)
print("Array:\\n", a.round(3))
print("\\nRow means:", a.mean(axis=1).round(3))
print("Col stds:", a.std(axis=0).round(3))
print("\\nEigenvalues:", np.linalg.eigvals(a).round(3))""",
        "Matplotlib Plot": """import numpy as np
import matplotlib.pyplot as plt

x = np.linspace(0, 2*np.pi, 100)
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
axes[0].plot(x, np.sin(x), color='#6366f1', lw=2, label='sin')
axes[0].plot(x, np.cos(x), color='#f59e0b', lw=2, label='cos')
axes[0].legend(); axes[0].set_title('Trig functions')
axes[1].bar(['A','B','C','D'], [23,45,12,67], color='#8b5cf6')
axes[1].set_title('Sample bar chart')
plt.tight_layout()
plt.show()""",
        "Seaborn Heatmap": """import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt

np.random.seed(0)
data = pd.DataFrame(np.random.rand(8, 8), 
    columns=list('ABCDEFGH'),
    index=list('ABCDEFGH'))

fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(data, annot=True, fmt='.2f', cmap='viridis', ax=ax)
ax.set_title('Random Correlation Heatmap')
plt.tight_layout()
plt.show()""",
        "GroupBy Analysis": """import pandas as pd
import numpy as np

np.random.seed(7)
df = pd.DataFrame({
    'Region': np.random.choice(['North','South','East','West'], 100),
    'Product': np.random.choice(['A','B','C'], 100),
    'Revenue': np.random.randint(100, 10000, 100),
    'Units': np.random.randint(1, 50, 100)
})

summary = df.groupby(['Region','Product']).agg(
    Total_Revenue=('Revenue','sum'),
    Avg_Revenue=('Revenue','mean'),
    Total_Units=('Units','sum')
).round(1)

print(summary)
print("\\nBest product per region:")
print(df.groupby(['Region','Product'])['Revenue'].sum().unstack().idxmax(axis=1))""",
    }

    if 'sandbox_code' not in st.session_state or starter != st.session_state.get('sandbox_template'):
        st.session_state['sandbox_code'] = templates[starter]
        st.session_state['sandbox_template'] = starter

    uploaded_file = st.file_uploader("Upload CSV/Excel dataset to use as `uploaded_df`", type=["csv", "xlsx", "xls"])
    uploaded_df = None
    if uploaded_file is not None:
        try:
            if uploaded_file.name.lower().endswith('.csv'):
                uploaded_df = pd.read_csv(uploaded_file)
            else:
                uploaded_df = pd.read_excel(uploaded_file)
            st.markdown("**Uploaded dataset preview**")
            st.dataframe(uploaded_df.head(5))
            st.markdown("Use `uploaded_df` directly in your code. For example: `print(uploaded_df.head())`")
        except Exception as e:
            st.error(f"Failed to load dataset: {e}")

    code = st.text_area("Code:", value=st.session_state['sandbox_code'], height=350, label_visibility="collapsed")
    st.session_state['sandbox_code'] = code

    if st.button("▶ Run", key="sandbox_run"):
        output, error, _ = run_code(code, uploaded_df=uploaded_df)
        if error:
            st.markdown(f'<div class="error-box">{error}</div>', unsafe_allow_html=True)
        else:
            if output:
                st.markdown(f'<div class="output-box">{output}</div>', unsafe_allow_html=True)
            if plt.get_fignums():
                st.pyplot(plt.gcf())
                plt.close('all')
            if not output and not plt.get_fignums():
                st.info("Code ran successfully with no output.")

# CHEAT SHEET PAGE
elif st.session_state['page'] == 'cheatsheet':
    st.markdown("# 📊 Quick Reference Cheat Sheet")

    tab_pd, tab_np = st.tabs(["🐼 Pandas", "🔢 NumPy"])

    with tab_pd:
        sections = {
            "Creating": [
                ("DataFrame from dict", "pd.DataFrame({'a':[1,2],'b':[3,4]})"),
                ("Read CSV", "pd.read_csv('file.csv')"),
                ("Read Excel", "pd.read_excel('file.xlsx')"),
                ("Series", "pd.Series([1,2,3], name='col')"),
            ],
            "Inspecting": [
                ("First n rows", "df.head(n)"),
                ("Shape", "df.shape"),
                ("Data types", "df.dtypes"),
                ("Summary stats", "df.describe()"),
                ("Null counts", "df.isnull().sum()"),
                ("Unique values", "df['col'].value_counts()"),
            ],
            "Selecting": [
                ("Column", "df['col']"),
                ("Multiple cols", "df[['a','b']]"),
                ("Row by index", "df.iloc[0]"),
                ("Row by label", "df.loc['label']"),
                ("Filter rows", "df[df['col'] > 5]"),
                ("Filter multiple", "df[(df['a']>1) & (df['b']<5)]"),
            ],
            "Transforming": [
                ("Add column", "df['new'] = df['a'] + df['b']"),
                ("Drop column", "df.drop('col', axis=1)"),
                ("Rename", "df.rename(columns={'old':'new'})"),
                ("Sort", "df.sort_values('col', ascending=False)"),
                ("Apply function", "df['col'].apply(lambda x: x*2)"),
                ("Reset index", "df.reset_index(drop=True)"),
            ],
            "Aggregating": [
                ("GroupBy", "df.groupby('col')['val'].mean()"),
                ("Multiple aggs", "df.groupby('col').agg({'a':'sum','b':'mean'})"),
                ("Pivot table", "pd.pivot_table(df, values='v', index='r', columns='c')"),
            ],
            "Combining": [
                ("Merge (inner)", "pd.merge(df1, df2, on='key')"),
                ("Left join", "pd.merge(df1, df2, on='k', how='left')"),
                ("Concat rows", "pd.concat([df1, df2], ignore_index=True)"),
                ("Concat cols", "pd.concat([df1, df2], axis=1)"),
            ],
            "Missing Data": [
                ("Drop nulls", "df.dropna()"),
                ("Fill nulls", "df.fillna(0)"),
                ("Fill with mean", "df['col'].fillna(df['col'].mean())"),
                ("Check nulls", "df.isnull()"),
            ],
        }

        for section, items in sections.items():
            st.markdown(f"**{section}**")
            for desc, code in items:
                c1, c2 = st.columns([2, 3])
                with c1:
                    st.markdown(f"<span style='color:#94a3b8;font-size:0.9rem'>{desc}</span>", unsafe_allow_html=True)
                with c2:
                    st.code(code, language='python')

    with tab_np:
        np_sections = {
            "Creating": [
                ("Array from list", "np.array([1,2,3])"),
                ("Zeros", "np.zeros((3,4))"),
                ("Ones", "np.ones((2,3))"),
                ("Range", "np.arange(0, 10, 2)"),
                ("Linspace", "np.linspace(0, 1, 50)"),
                ("Random normal", "np.random.randn(3, 4)"),
                ("Identity matrix", "np.eye(4)"),
            ],
            "Inspection": [
                ("Shape", "a.shape"),
                ("Num dims", "a.ndim"),
                ("Data type", "a.dtype"),
                ("Num elements", "a.size"),
            ],
            "Reshaping": [
                ("Reshape", "a.reshape(3, 4)"),
                ("Flatten", "a.ravel()"),
                ("Transpose", "a.T"),
                ("Add dimension", "a[:, np.newaxis]"),
            ],
            "Math": [
                ("Element-wise ops", "a + b, a * b, a ** 2"),
                ("Matrix multiply", "a @ b"),
                ("Dot product", "np.dot(a, b)"),
                ("Sqrt / Log / Exp", "np.sqrt(a), np.log(a), np.exp(a)"),
                ("Clip values", "np.clip(a, 0, 1)"),
            ],
            "Statistics": [
                ("Mean", "a.mean() or np.mean(a, axis=0)"),
                ("Std/Var", "a.std(), a.var()"),
                ("Min/Max", "a.min(), a.max(), a.argmin()"),
                ("Sum", "a.sum(axis=1)"),
                ("Percentile", "np.percentile(a, 75)"),
                ("Correlation", "np.corrcoef(a, b)"),
            ],
            "Indexing": [
                ("Basic slice", "a[1:4], a[:, 2]"),
                ("Boolean mask", "a[a > 0]"),
                ("Fancy index", "a[[0, 2, 4]]"),
                ("Where", "np.where(a > 0, a, 0)"),
            ],
            "Linear Algebra": [
                ("Inverse", "np.linalg.inv(A)"),
                ("Determinant", "np.linalg.det(A)"),
                ("Solve Ax=b", "np.linalg.solve(A, b)"),
                ("Eigenvalues", "np.linalg.eig(A)"),
                ("SVD", "np.linalg.svd(A)"),
            ],
        }

        for section, items in np_sections.items():
            st.markdown(f"**{section}**")
            for desc, code in items:
                c1, c2 = st.columns([2, 3])
                with c1:
                    st.markdown(f"<span style='color:#94a3b8;font-size:0.9rem'>{desc}</span>", unsafe_allow_html=True)
                with c2:
                    st.code(code, language='python')

# PRACTICE PROBLEMS PAGE
elif st.session_state['page'] == 'practice':
    st.markdown("# 🧩 Practice Problems")
    st.markdown("*Real-world scenarios — write your solution in the Sandbox, then reveal the answer.*")

    difficulty_colors = {
        "Basic":        ("#064e3b", "#34d399"),
        "Intermediate": ("#1e3a5f", "#60a5fa"),
        "Advanced":     ("#4c1d95", "#a78bfa"),
    }

    diff_filter = st.selectbox(
        "Filter by difficulty:",
        ["All", "Basic", "Intermediate", "Advanced"],
        key="practice_diff_filter"
    )

    problems_to_show = PRACTICE_PROBLEMS if diff_filter == "All" else [
        p for p in PRACTICE_PROBLEMS if p["difficulty"] == diff_filter
    ]

    st.markdown(f"**{len(problems_to_show)} problem(s) shown**")
    st.markdown("---")

    for prob in problems_to_show:
        bg, fg = difficulty_colors[prob["difficulty"]]
        pid = prob["id"]
        verify = prob.get("verification")

        st.markdown(
            f'<span style="background:{bg};color:{fg};padding:3px 12px;border-radius:20px;font-size:0.75rem;font-weight:600;">{prob["difficulty"]}</span> '
            f'<span style="color:#94a3b8;font-size:0.82rem;">{prob["topic"]}</span>',
            unsafe_allow_html=True
        )
        st.markdown(f"### {prob['title']}")

        st.markdown(
            f'<div class="concept-box"><strong style="color:#a78bfa;">Scenario:</strong><br>'
            f'{prob["context"]}</div>',
            unsafe_allow_html=True
        )

        tabs = ["📋 Dataset", "💡 Hint", "✅ Solution"]
        if verify:
            tabs.append("🧪 Validate")
        tab_objs = st.tabs(tabs)
        tab_data, tab_hint, tab_solution = tab_objs[:3]
        tab_validate = tab_objs[3] if verify else None

        def open_practice_in_sandbox(code_text, pid=None):
            st.session_state['sandbox_code'] = code_text
            st.session_state['sandbox_template'] = "__practice__"
            st.session_state['page'] = 'sandbox'
            st.rerun()

        with tab_data:
            st.markdown("**Copy this dataset into the Sandbox to get started:**")
            st.code(prob["dataset"], language="python")
            if st.button("▶ Open in Sandbox", key=f"open_sandbox_{pid}"):
                open_practice_in_sandbox(prob["dataset"], pid=pid)

        with tab_hint:
            st.markdown(
                f'<div class="concept-box">💡 <strong>Hint</strong><br><br>{prob["hint"]}</div>',
                unsafe_allow_html=True
            )

        with tab_solution:
            show_key = f"show_solution_{pid}"
            if not st.session_state.get(show_key, False):
                if st.button("🔓 Reveal Solution", key=f"reveal_{pid}"):
                    st.session_state[show_key] = True
                    st.rerun()
                st.markdown(
                    "<span style='color:#94a3b8;font-size:0.85rem;'>Try it yourself first — the hint tab can help.</span>",
                    unsafe_allow_html=True
                )
            else:
                st.code(prob["solution"], language="python")
                run_key = f"run_solution_{pid}"
                if st.button("▶ Run Solution in Sandbox", key=run_key):
                    open_practice_in_sandbox(prob["solution"], pid=pid)
                if st.button("🙈 Hide Solution", key=f"hide_{pid}"):
                    st.session_state[show_key] = False
                    st.rerun()

        if tab_validate:
            with tab_validate:
                st.markdown("### 🧪 Validate Your Answer")
                answers = {}
                for field in verify["fields"]:
                    answers[field["key"]] = st.text_input(field["label"], key=f"verify_{pid}_{field['key']}")

                if st.button("✔️ Submit Validation", key=f"validate_{pid}"):
                    results = validate_practice_submission(pid, answers)
                    correct_count = sum(1 for result in results if result["correct"])
                    total_fields = len(results)
                    st.markdown(f"**{correct_count}/{total_fields} answers correct**")
                    for result in results:
                        status = "✅" if result["correct"] else "❌"
                        st.markdown(f"{status} **{result['label']}** — expected: {result['expected']}, your answer: {result['actual']}")
                    if correct_count == total_fields:
                        key_done = f"practice_validated_{pid}"
                        if not st.session_state.get(key_done, False):
                            st.session_state[key_done] = True
                            st.session_state['xp'] += 15
                            save_progress()
                        st.success("Great work — all checks passed! +15 XP")
                    else:
                        st.info("Review your solution and try again. Focus on the exact values expected.")

        st.markdown("---")

st.markdown("---")
st.markdown("<p style='text-align:center;color:#4a5568;font-size:0.8rem'>🧠 DataMastery Lab • Run locally with: streamlit run app.py</p>", unsafe_allow_html=True)
