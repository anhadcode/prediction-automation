import streamlit as st

# ============================================================
# PAGE CONFIG
# ============================================================
st.set_page_config(
    page_title="Prediction Automation Tool",
    page_icon="🚀",
    layout="wide"
)

# ============================================================
# CUSTOM CSS
# ============================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=Playfair+Display:wght@700&display=swap');

    .main-title {
        font-family: 'Playfair Display', serif;
        font-size: 3.2rem;
        font-weight: 700;
        text-align: center;
        color: #1a1a2e;
        margin-bottom: 0;
        padding-top: 1rem;
    }
    .subtitle {
        font-family: 'DM Sans', sans-serif;
        font-size: 1.2rem;
        text-align: center;
        color: #555;
        margin-top: 0.5rem;
        margin-bottom: 2rem;
    }
    .highlight {
        background: linear-gradient(120deg, #f6d365 0%, #fda085 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .card {
        background: #ffffff;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 4px 24px rgba(0,0,0,0.08);
        border: 1px solid #eee;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
        height: 100%;
    }
    .card:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 32px rgba(0,0,0,0.12);
    }
    .card-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
    }
    .card-title {
        font-family: 'Playfair Display', serif;
        font-size: 1.6rem;
        font-weight: 700;
        color: #1a1a2e;
        margin-bottom: 0.8rem;
    }
    .card-desc {
        font-family: 'DM Sans', sans-serif;
        font-size: 1rem;
        color: #666;
        line-height: 1.7;
    }
    .use-case {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.9rem;
        color: #888;
        margin-top: 1rem;
        padding-top: 1rem;
        border-top: 1px solid #eee;
    }
    .mission-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 16px;
        padding: 2rem;
        color: white;
        text-align: center;
        margin: 2rem 0;
    }
    .mission-title {
        font-family: 'Playfair Display', serif;
        font-size: 1.4rem;
        margin-bottom: 0.8rem;
    }
    .mission-text {
        font-family: 'DM Sans', sans-serif;
        font-size: 1rem;
        opacity: 0.9;
        line-height: 1.7;
    }
    .step-number {
        font-family: 'Playfair Display', serif;
        font-size: 2rem;
        font-weight: 700;
        color: #764ba2;
    }
    .step-text {
        font-family: 'DM Sans', sans-serif;
        font-size: 0.95rem;
        color: #555;
    }
    .footer {
        font-family: 'DM Sans', sans-serif;
        text-align: center;
        color: #aaa;
        font-size: 0.85rem;
        margin-top: 3rem;
        padding-top: 1rem;
        border-top: 1px solid #eee;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# HEADER
# ============================================================
st.markdown('<p class="main-title">🚀 Prediction <span class="highlight">Automation</span> Tool</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Built for teams who need answers, not equations.<br>No coding. No jargon. Just upload, click, and predict.</p>', unsafe_allow_html=True)


# ============================================================
# MISSION STATEMENT
# ============================================================
st.markdown("""
<div class="mission-box">
    <div class="mission-title">🎯 Why This Tool Exists</div>
    <div class="mission-text">
        Data science shouldn't be a bottleneck. This tool lets anyone on your team — 
        marketing, sales, operations, HR — make data-driven predictions without 
        writing a single line of code. Upload a spreadsheet, follow the steps, get results.
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# TWO TOOL CARDS
# ============================================================
col1, col2 = st.columns(2, gap="large")

with col1:
    st.markdown("""
    <div class="card">
        <div class="card-icon">📈</div>
        <div class="card-title">Regression Tool</div>
        <div class="card-desc">
            <strong>Predicts a number.</strong><br><br>
            Use this when you want to predict something measurable — 
            like a price, a salary, a score, or a quantity. 
            You give it past data with known outcomes, and it learns 
            the pattern to predict new numbers.<br><br>
            <em>"Based on these car features, what will the price be?"</em>
        </div>
        <div class="use-case">
            <strong>Use cases:</strong> Sales forecasting, price estimation, 
            demand prediction, budget planning, performance scoring
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    if st.button("🚀 Launch Regression Tool", use_container_width=True, key="reg_btn"):
        st.page_link("pages/auto.py", label="🚀 Launch Regression Tool")

with col2:
    st.markdown("""
    <div class="card">
        <div class="card-icon">🏷️</div>
        <div class="card-title">Classification Tool</div>
        <div class="card-desc">
            <strong>Predicts a category.</strong><br><br>
            Use this when you want to sort something into groups — 
            like yes/no, spam/not spam, or which department a ticket belongs to. 
            It learns from labeled examples to classify new data.<br><br>
            <em>"Will this customer churn — yes or no?"</em>
        </div>
        <div class="use-case">
            <strong>Use cases:</strong> Customer churn, fraud detection, 
            email filtering, disease diagnosis, sentiment analysis
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    if st.button("🚀 Launch Classification Tool", use_container_width=True, key="cls_btn"):
        st.page_link("pages/Classification.py", label="🚀 Launch Classifier Tool")


# ============================================================
# HOW IT WORKS
# ============================================================
st.markdown("---")
st.markdown('<p class="main-title" style="font-size: 2rem;">How It Works</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Five simple steps. No experience needed.</p>', unsafe_allow_html=True)

steps = [
    ("1", "Upload", "Drop your CSV or Excel file. The tool reads it instantly."),
    ("2", "Clean", "Handle missing values, duplicates, and messy data with one click."),
    ("3", "Prepare", "Select what to predict, and the tool prepares your data for ML."),
    ("4", "Train", "Pick from 10 algorithms. The tool trains them and shows which is best."),
    ("5", "Predict", "Enter new values and get instant predictions. Done."),
]

cols = st.columns(5)
for i, (num, title, desc) in enumerate(steps):
    with cols[i]:
        st.markdown(f"""
        <div style="text-align: center; padding: 1rem;">
            <div class="step-number">{num}</div>
            <div style="font-family: 'DM Sans', sans-serif; font-weight: 700; font-size: 1.1rem; color: #1a1a2e; margin: 0.5rem 0;">{title}</div>
            <div class="step-text">{desc}</div>
        </div>
        """, unsafe_allow_html=True)


# ============================================================
# QUICK COMPARISON TABLE
# ============================================================
st.markdown("---")
st.markdown('<p class="main-title" style="font-size: 2rem;">Which Tool Should I Use?</p>', unsafe_allow_html=True)
st.markdown("")

comparison_data = {
    "": ["What it predicts", "Target column type", "Example question", "Key metric", "Example output"],
    "📈 Regression": [
        "A number",
        "Numerical (price, age, score)",
        "How much will this house sell for?",
        "R² Score (closer to 1 = better)",
        "$45,00,000"
    ],
    "🏷️ Classification": [
        "A category",
        "Categorical (yes/no, A/B/C)",
        "Will this customer leave?",
        "F1 Score (closer to 1 = better)",
        "Yes (87% confidence)"
    ]
}
import pandas as pd
st.dataframe(
    pd.DataFrame(comparison_data).set_index(""),
    use_container_width=True,
    hide_index=False
)


# ============================================================
# FOOTER
# ============================================================
st.markdown("""
<div class="footer">
    Built with ❤️ using Streamlit & Scikit-learn<br>
    Designed for non-technical teams who want data-driven decisions<br>
    By Anhad Singh Bhatia | Github: anhadcode
</div>
""", unsafe_allow_html=True)


# Need pandas for the comparison table
import pandas as pd
