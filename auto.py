import streamlit as st
import pandas as pd

# ============================================================
# PAGE CONFIG
# ============================================================
#st.set_page_config(page_title="Regression Automation Tool", page_icon="📊", layout="wide")
st.title("📊 Regression Automation Tool")
st.markdown("---")

# ============================================================
# STAGE 1: DATA COLLECTION
# ============================================================
st.header("Stage 1: Data Collection")

uploaded_file = st.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx", "xls"],
    help="Supported formats: CSV, Excel (.xlsx, .xls)"
)

if uploaded_file is not None:
    try:
        if "df" not in st.session_state or st.session_state.get("file_name") != uploaded_file.name:
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            st.session_state["df"] = df
            st.session_state["file_name"] = uploaded_file.name

        df = st.session_state["df"]

        st.success(f"✅ Loaded **{uploaded_file.name}** — {df.shape[0]} rows × {df.shape[1]} columns")

        st.subheader("Preview")
        st.dataframe(df.head(10), use_container_width=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("Rows", df.shape[0])
        col2.metric("Columns", df.shape[1])
        col3.metric("Missing Values", int(df.isnull().sum().sum()))

    except Exception as e:
        st.error(f"❌ Error reading file: {e}")
else:
    st.info("👆 Upload a CSV or Excel file to get started.")

# ============================================================
# STOP HERE IF NO DATA
# ============================================================
if st.session_state.get("df") is None:
    st.stop()

df = st.session_state["df"]

# ============================================================
# SHOW COLUMN TYPES
# ============================================================
st.markdown("---")
st.subheader("Column Types")

if st.button("📋 Show Categorical & Numerical Columns"):
    df = st.session_state["df"]
    num_cols = df.select_dtypes(include=["int64", "float64", "Int64", "float32", "int32"]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**🔢 Numerical Columns ({len(num_cols)})**")
        if len(num_cols) > 0:
            for c in num_cols:
                st.write(f"- {c}")
        else:
            st.info("No numerical columns found.")
    with col2:
        st.write(f"**🔤 Categorical Columns ({len(cat_cols)})**")
        if len(cat_cols) > 0:
            for c in cat_cols:
                st.write(f"- {c}")
        else:
            st.info("No categorical columns found.")

# ============================================================
# AUTOMATIC PROCESSING (OPTIONAL)
# ============================================================
st.markdown("---")
if st.checkbox("⚙️ Enable Automatic Processing"):
    st.subheader("Automatic Processing")
    df = st.session_state["df"]

    cat_cols = df.select_dtypes(include=["object", "category"]).columns.tolist()

    if len(cat_cols) == 0:
        st.info("No categorical columns available to convert.")
    else:
        selected_cols = st.multiselect(
            "Select columns to extract numerical values from:",
            options=cat_cols,
            help="Choose columns like price ($3000), mileage (34000mi), etc."
        )

        convert_type = st.radio("Convert to:", options=["float", "int"], horizontal=True)

        if st.button("⚙️ Run Automatic Processing"):
            if len(selected_cols) == 0:
                st.warning("⚠️ Please select at least one column.")
            else:
                for col in selected_cols:
                    df[col] = df[col].astype(str).str.strip().str.lower()
                    df[col] = df[col].replace(["none", "n/a", "na", "nan", "null", ""], "0")
                    df[col] = df[col].str.replace(r"[^\d.]", "", regex=True)
                    df[col] = df[col].replace("", "0")

                    if convert_type == "float":
                        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
                    else:
                        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
                        df[col] = df[col].round(0).astype("Int64")

                st.session_state["df"] = df
                st.success(f"✅ Converted {len(selected_cols)} column(s) to {convert_type}.")
                st.dataframe(df[selected_cols].head(10), use_container_width=True)

# Refresh df
df = st.session_state["df"]

# ============================================================
# MISSING VALUES
# ============================================================
if st.button("🔍 Show Missing Values Per Column"):
    df = st.session_state["df"]
    missing = df.isnull().sum()
    missing_pct = (df.isnull().sum() / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        "Column": df.columns,
        "Missing Count": missing.values,
        "Missing %": missing_pct.values
    }).sort_values(by="Missing Count", ascending=False).reset_index(drop=True)

    if missing_df["Missing Count"].sum() == 0:
        st.success("🎉 No missing values found in any column!")
    else:
        st.warning(f"⚠️ {(missing_df['Missing Count'] > 0).sum()} column(s) have missing values")
        st.dataframe(missing_df, use_container_width=True)

st.markdown("---")
st.subheader("Handle Missing Values")

col_a, col_b = st.columns(2)
with col_a:
    if st.button("🗑️ Remove Missing Values"):
        df = st.session_state["df"]
        before = len(df)
        df = df.dropna()
        st.session_state["df"] = df
        after = len(df)
        st.success(f"✅ Removed {before - after} rows. Remaining: {after} rows.")

with col_b:
    if st.button("🩹 Fill Missing Values"):
        df = st.session_state["df"]
        for col in df.columns:
            if df[col].isnull().sum() > 0:
                if df[col].dtype in ["float64", "int64"]:
                    df[col] = df[col].fillna(df[col].median())
                else:
                    df[col] = df[col].fillna(df[col].mode()[0])
        st.session_state["df"] = df
        st.success("✅ Filled numerical columns with median, categorical columns with most frequent value.")

# ============================================================
# DUPLICATES
# ============================================================
st.markdown("---")
st.subheader("Handle Duplicate Values")

col_c, col_d = st.columns(2)
with col_c:
    if st.button("🔎 Show Duplicate Rows"):
        df = st.session_state["df"]
        duplicates = df[df.duplicated()]
        if len(duplicates) == 0:
            st.success("🎉 No duplicate rows found!")
        else:
            st.warning(f"⚠️ Found {len(duplicates)} duplicate rows")
            st.dataframe(duplicates, use_container_width=True)

with col_d:
    if st.button("🗑️ Remove Duplicate Rows"):
        df = st.session_state["df"]
        before = len(df)
        df = df.drop_duplicates()
        st.session_state["df"] = df
        after = len(df)
        if before - after == 0:
            st.success("🎉 No duplicates to remove!")
        else:
            st.success(f"✅ Removed {before - after} duplicate rows. Remaining: {after} rows.")

# ============================================================
# STATISTICAL DESCRIPTION
# ============================================================
st.markdown("---")
st.subheader("Statistical Description")

if st.button("📈 Show Statistical Description"):
    df = st.session_state["df"]
    tab1, tab2, tab3 = st.tabs(["Numerical Columns", "Categorical Columns", "Full Dataset"])

    with tab1:
        num_cols = df.select_dtypes(include=["int64", "float64", "Int64", "float32", "int32"])
        if num_cols.shape[1] > 0:
            st.dataframe(num_cols.describe().round(2), use_container_width=True)
        else:
            st.info("No numerical columns found.")

    with tab2:
        cat_cols = df.select_dtypes(include=["object", "category"])
        if cat_cols.shape[1] > 0:
            st.dataframe(cat_cols.describe(), use_container_width=True)
        else:
            st.info("No categorical columns found.")

    with tab3:
        st.dataframe(df.describe(include="all").round(2), use_container_width=True)


# ============================================================
# STAGE 2: PREPROCESSING
# ============================================================
st.markdown("---")
st.header("Stage 2: Preprocessing")

# --- Target & Feature Selection ---
with st.expander("🎯 Target & Feature Selection", expanded=False):
    df = st.session_state["df"]
    all_columns = df.columns.tolist()

    target = st.selectbox(
        "Select Target Variable (column to predict):",
        options=all_columns,
        index=len(all_columns) - 1,
        help="This is the dependent variable your model will predict."
    )

    remaining_cols = [col for col in all_columns if col != target]

    features = st.multiselect(
        "Select Feature Columns (inputs to the model):",
        options=remaining_cols,
        default=remaining_cols,
        help="Choose columns that will be used to predict the target."
    )

    if st.button("✅ Confirm Selection"):
        if len(features) == 0:
            st.warning("⚠️ Please select at least one feature column.")
        elif df[target].dtype in ["object", "category"]:
            st.error("❌ Target variable is categorical. This tool is for **Regression** (numerical targets). Please select a numerical column as target.")
        else:
            if df[target].nunique() < 10:
                st.warning(f"⚠️ Target has only {df[target].nunique()} unique values. Are you sure this is a regression problem?")

            selected_df = df[features + [target]].copy()

            # Save original categorical info BEFORE any encoding
            original_cat_info = {}
            for col in features:
                if selected_df[col].dtype in ["object", "category"]:
                    original_cat_info[col] = {
                        "categories": selected_df[col].unique().tolist(),
                        "method": "label" if selected_df[col].nunique() <= 2 else "onehot"
                    }

            st.session_state["target"] = target
            st.session_state["features"] = features
            st.session_state["selected_df"] = selected_df
            st.session_state["original_cat_info"] = original_cat_info

            st.success(f"✅ Target: **{target}** | Features: **{len(features)}** columns selected")

            col1, col2 = st.columns(2)
            with col1:
                st.write("**🎯 Target Variable**")
                st.write(f"- {target} ({df[target].dtype})")
            with col2:
                st.write(f"**📊 Feature Columns ({len(features)})**")
                for f in features:
                    st.write(f"- {f} ({df[f].dtype})")

            st.subheader("Preview: Selected Data")
            st.dataframe(selected_df.head(10), use_container_width=True)


# --- Categorical Encoding ---
with st.expander("🔄 Categorical Encoding", expanded=False):
    target = st.session_state.get("target", None)
    selected_df = st.session_state.get("selected_df", None)

    if selected_df is None or target is None:
        st.warning("⚠️ Please confirm Target & Feature Selection first.")
    else:
        selected_df = selected_df.copy()
        current_features = [c for c in selected_df.columns if c != target]
        cat_features = selected_df[current_features].select_dtypes(include=["object", "category"]).columns.tolist()

        if len(cat_features) == 0:
            st.success("🎉 No categorical columns in features. All good for ML!")
        else:
            st.write(f"**Found {len(cat_features)} categorical column(s) to encode:**")
            for col in cat_features:
                st.write(f"- **{col}** — {selected_df[col].nunique()} unique values")

            if st.button("🔄 Apply Encoding"):
                from sklearn.preprocessing import LabelEncoder

                for col in cat_features:
                    unique_count = selected_df[col].nunique()

                    if unique_count <= 2:
                        le = LabelEncoder()
                        selected_df[col] = le.fit_transform(selected_df[col].astype(str))
                        st.write(f"✅ `{col}` → Label Encoded ({unique_count} values)")
                    else:
                        dummies = pd.get_dummies(selected_df[col], prefix=col, drop_first=True)
                        selected_df = pd.concat([selected_df.drop(columns=[col]), dummies], axis=1)
                        st.write(f"✅ `{col}` → One-Hot Encoded into {dummies.shape[1]} columns")

                new_features = [c for c in selected_df.columns if c != target]
                st.session_state["features"] = new_features
                st.session_state["selected_df"] = selected_df
                st.success(f"✅ Encoding complete! Dataset now has {selected_df.shape[1]} columns.")
                st.dataframe(selected_df.head(10), use_container_width=True)


# --- Feature Scaling (Optional) ---
with st.expander("⚖️ Feature Scaling (Optional)", expanded=False):
    selected_df = st.session_state.get("selected_df", None)
    target = st.session_state.get("target", None)

    if selected_df is None or target is None:
        st.warning("⚠️ Please complete previous steps first.")
    else:
        current_features = [c for c in selected_df.columns if c != target]

        st.info("ℹ️ Recommended for Linear Regression, Ridge, Lasso, SVR. Not needed for tree-based models.")
        scale_data = st.checkbox("Apply Feature Scaling (StandardScaler)")

        if scale_data:
            if st.button("⚖️ Scale Features"):
                from sklearn.preprocessing import StandardScaler

                num_features = selected_df[current_features].select_dtypes(
                    include=["int64", "float64", "Int64", "float32", "int32"]
                ).columns.tolist()

                if len(num_features) == 0:
                    st.warning("⚠️ No numerical columns to scale.")
                else:
                    scaler = StandardScaler()
                    selected_df = selected_df.copy()
                    selected_df[num_features] = scaler.fit_transform(selected_df[num_features])
                    st.session_state["selected_df"] = selected_df
                    st.session_state["scaler"] = scaler
                    st.success(f"✅ Scaled {len(num_features)} numerical columns.")
                    st.dataframe(selected_df.head(10), use_container_width=True)


# --- Train/Test Split ---
with st.expander("✂️ Train/Test Split", expanded=False):
    selected_df = st.session_state.get("selected_df", None)
    target = st.session_state.get("target", None)

    if selected_df is None or target is None:
        st.warning("⚠️ Please complete previous steps first.")
    else:
        current_features = [c for c in selected_df.columns if c != target]

        test_size = st.slider("Test set size (%):", min_value=10, max_value=40, value=20, step=5)

        if st.button("✂️ Split Data"):
            from sklearn.model_selection import train_test_split

            X = selected_df[current_features]
            y = selected_df[target]

            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=test_size / 100, random_state=42
            )

            st.session_state["X_train"] = X_train
            st.session_state["X_test"] = X_test
            st.session_state["y_train"] = y_train
            st.session_state["y_test"] = y_test

            st.success("✅ Data split complete!")

            col1, col2 = st.columns(2)
            col1.metric("Training Set", f"{X_train.shape[0]} rows")
            col2.metric("Test Set", f"{X_test.shape[0]} rows")

            st.write(f"**Features:** {X_train.shape[1]} columns")
            st.write(f"**Split ratio:** {100 - test_size}% train / {test_size}% test")


# ============================================================
# STAGE 3: MODEL TRAINING
# ============================================================
st.markdown("---")
st.header("Stage 3: Model Training")

with st.expander("🤖 Train Regression Models", expanded=False):
    X_train = st.session_state.get("X_train", None)
    X_test = st.session_state.get("X_test", None)
    y_train = st.session_state.get("y_train", None)
    y_test = st.session_state.get("y_test", None)

    if X_train is None:
        st.warning("⚠️ Please complete Train/Test Split first.")
    else:
        st.write(f"**Training set:** {X_train.shape[0]} rows | **Test set:** {X_test.shape[0]} rows | **Features:** {X_train.shape[1]}")

        selected_models = st.multiselect(
            "Select models to train:",
            options=[
                "Linear Regression", "Ridge Regression", "Lasso Regression",
                "ElasticNet", "Decision Tree", "Random Forest",
                "Gradient Boosting", "XGBoost",
                "Support Vector Regression (SVR)", "K-Nearest Neighbors (KNN)"
            ],
            default=["Linear Regression", "Random Forest"],
            help="Pick one or more models to compare."
        )

        if st.button("🚀 Train Models"):
            if len(selected_models) == 0:
                st.warning("⚠️ Please select at least one model.")
            else:
                from sklearn.linear_model import LinearRegression, Ridge, Lasso, ElasticNet
                from sklearn.tree import DecisionTreeRegressor
                from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
                from sklearn.svm import SVR
                from sklearn.neighbors import KNeighborsRegressor
                from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error
                import numpy as np
                import time

                model_map = {
                    "Linear Regression": LinearRegression(),
                    "Ridge Regression": Ridge(),
                    "Lasso Regression": Lasso(),
                    "ElasticNet": ElasticNet(),
                    "Decision Tree": DecisionTreeRegressor(random_state=42),
                    "Random Forest": RandomForestRegressor(n_estimators=100, random_state=42),
                    "Gradient Boosting": GradientBoostingRegressor(n_estimators=100, random_state=42),
                    "Support Vector Regression (SVR)": SVR(),
                    "K-Nearest Neighbors (KNN)": KNeighborsRegressor(),
                }

                xgb_available = False
                try:
                    from xgboost import XGBRegressor
                    model_map["XGBoost"] = XGBRegressor(n_estimators=100, random_state=42, verbosity=0)
                    xgb_available = True
                except ImportError:
                    if "XGBoost" in selected_models:
                        st.warning("⚠️ XGBoost not installed. Run `pip install xgboost` to enable it.")

                results = []
                trained_models = {}

                progress_bar = st.progress(0)
                status_text = st.empty()

                for i, name in enumerate(selected_models):
                    if name == "XGBoost" and not xgb_available:
                        continue

                    status_text.write(f"⏳ Training **{name}**...")
                    start = time.time()

                    model = model_map[name]
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)

                    train_time = round(time.time() - start, 2)
                    r2 = round(r2_score(y_test, y_pred), 4)
                    mae = round(mean_absolute_error(y_test, y_pred), 4)
                    rmse = round(np.sqrt(mean_squared_error(y_test, y_pred)), 4)

                    results.append({
                        "Model": name,
                        "R² Score": r2,
                        "MAE": mae,
                        "RMSE": rmse,
                        "Train Time (s)": train_time
                    })
                    trained_models[name] = {"model": model, "predictions": y_pred}
                    progress_bar.progress((i + 1) / len(selected_models))

                status_text.write("✅ All models trained!")

                st.session_state["trained_models"] = trained_models
                results_df = pd.DataFrame(results).sort_values(by="R² Score", ascending=False).reset_index(drop=True)
                st.session_state["results_df"] = results_df

                st.subheader("📊 Model Comparison")
                st.dataframe(results_df, use_container_width=True)

                best = results_df.iloc[0]
                st.success(f"🏆 Best Model: **{best['Model']}** — R²: {best['R² Score']} | MAE: {best['MAE']} | RMSE: {best['RMSE']}")


# ============================================================
# STAGE 4: VISUALIZATION
# ============================================================
st.markdown("---")
st.header("Stage 4: Visualization")

with st.expander("📈 Actual vs Predicted Plot", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    y_test = st.session_state.get("y_test", None)

    if trained_models is None or y_test is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt
        import numpy as np

        model_name = st.selectbox("Select model to visualize:", options=list(trained_models.keys()), key="viz_actual_pred")
        y_pred = trained_models[model_name]["predictions"]

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.scatter(y_test, y_pred, alpha=0.5, edgecolors="k", linewidths=0.5)
        ax.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], "r--", lw=2, label="Perfect Prediction")
        ax.set_xlabel("Actual Values")
        ax.set_ylabel("Predicted Values")
        ax.set_title(f"{model_name} — Actual vs Predicted")
        ax.legend()
        st.pyplot(fig)

with st.expander("📉 Residual Plot", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    y_test = st.session_state.get("y_test", None)

    if trained_models is None or y_test is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt
        import numpy as np

        model_name = st.selectbox("Select model:", options=list(trained_models.keys()), key="viz_residual")
        y_pred = trained_models[model_name]["predictions"]
        residuals = y_test - y_pred

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.scatter(y_pred, residuals, alpha=0.5, edgecolors="k", linewidths=0.5)
        ax.axhline(y=0, color="r", linestyle="--", lw=2)
        ax.set_xlabel("Predicted Values")
        ax.set_ylabel("Residuals")
        ax.set_title(f"{model_name} — Residual Plot")
        st.pyplot(fig)

        if np.abs(residuals).mean() > np.abs(residuals).median() * 1.5:
            st.info("ℹ️ Residuals show some large outliers. Consider removing extreme values or using a robust model.")

with st.expander("🏅 Model Comparison Chart", expanded=False):
    results_df = st.session_state.get("results_df", None)

    if results_df is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt

        metric = st.radio("Select metric to compare:", options=["R² Score", "MAE", "RMSE"], horizontal=True)

        fig, ax = plt.subplots(figsize=(10, 5))
        if metric == "R² Score":
            colors = ["#2ecc71" if v == results_df[metric].max() else "#3498db" for v in results_df[metric]]
        else:
            colors = ["#2ecc71" if v == results_df[metric].min() else "#3498db" for v in results_df[metric]]
        ax.barh(results_df["Model"], results_df[metric], color=colors)
        ax.set_xlabel(metric)
        ax.set_title(f"Model Comparison — {metric}")
        for i, v in enumerate(results_df[metric]):
            ax.text(v, i, f" {v}", va="center")
        plt.tight_layout()
        st.pyplot(fig)

with st.expander("🔑 Feature Importance", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    X_train = st.session_state.get("X_train", None)

    if trained_models is None or X_train is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt
        import numpy as np

        tree_models = {name: data for name, data in trained_models.items()
                       if hasattr(data["model"], "feature_importances_")}

        if len(tree_models) == 0:
            st.info("ℹ️ Feature importance is only available for tree-based models (Decision Tree, Random Forest, Gradient Boosting, XGBoost).")
        else:
            model_name = st.selectbox("Select model:", options=list(tree_models.keys()), key="viz_importance")
            model = tree_models[model_name]["model"]

            importances = model.feature_importances_
            feature_names = X_train.columns
            indices = np.argsort(importances)[::-1][:15]

            fig, ax = plt.subplots(figsize=(10, 6))
            ax.barh(range(len(indices)), importances[indices][::-1], color="#3498db")
            ax.set_yticks(range(len(indices)))
            ax.set_yticklabels([feature_names[i] for i in indices][::-1])
            ax.set_xlabel("Importance")
            ax.set_title(f"{model_name} — Top 15 Feature Importances")
            plt.tight_layout()
            st.pyplot(fig)


# ============================================================
# STAGE 5: PREDICTION
# ============================================================
st.markdown("---")
st.header("Stage 5: Prediction")

with st.expander("🔮 Make Predictions", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    X_train = st.session_state.get("X_train", None)
    original_cat_info = st.session_state.get("original_cat_info", {})

    if trained_models is None or X_train is None:
        st.warning("⚠️ Please train models first.")
    else:
        model_name = st.selectbox(
            "Select model for prediction:",
            options=list(trained_models.keys()),
            index=0,
            key="pred_model"
        )

        st.write("**Enter values for each feature:**")

        num_inputs = {}
        cat_inputs = {}

        all_cat_names = list(original_cat_info.keys())

        # Pure numerical columns = not derived from any categorical
        num_cols = [c for c in X_train.columns
                    if not any(c == cat or c.startswith(f"{cat}_") for cat in all_cat_names)]

        cols = st.columns(3)
        col_index = 0

        # Categorical columns as dropdowns
        for col_name, info in original_cat_info.items():
            with cols[col_index % 3]:
                cat_inputs[col_name] = st.selectbox(
                    f"{col_name}",
                    options=sorted([str(c) for c in info["categories"]]),
                    key=f"pred_cat_{col_name}"
                )
            col_index += 1

        # Numerical columns as number inputs
        for feature in num_cols:
            with cols[col_index % 3]:
                num_inputs[feature] = st.number_input(
                    f"{feature}",
                    value=float(X_train[feature].median()),
                    key=f"pred_num_{feature}"
                )
            col_index += 1

        if st.button("🔮 Predict"):
            input_row = {}

            # Numerical values
            for col, val in num_inputs.items():
                input_row[col] = val

            # Encode categorical values
            for col_name, selected_value in cat_inputs.items():
                info = original_cat_info[col_name]

                if info["method"] == "onehot":
                    one_hot_cols = [c for c in X_train.columns if c.startswith(f"{col_name}_")]
                    for oh_col in one_hot_cols:
                        input_row[oh_col] = 1 if oh_col == f"{col_name}_{selected_value}" else 0
                else:
                    from sklearn.preprocessing import LabelEncoder
                    le = LabelEncoder()
                    le.fit([str(c) for c in info["categories"]])
                    input_row[col_name] = le.transform([selected_value])[0]

            # Create dataframe matching training column order
            input_df = pd.DataFrame([input_row])[X_train.columns]

            model = trained_models[model_name]["model"]
            prediction = model.predict(input_df)[0]

            st.success(f"🎯 Predicted Value: **{round(prediction, 2)}**")
            st.write(f"Model used: **{model_name}**")