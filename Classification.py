import streamlit as st
import pandas as pd

# ============================================================
# PAGE CONFIG
# ============================================================
#st.set_page_config(page_title="Classification Automation Tool", page_icon="🎯", layout="wide")
st.title("🎯 Classification Automation Tool")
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
        "Select Target Variable (column to classify):",
        options=all_columns,
        index=len(all_columns) - 1,
        help="This is the categorical variable your model will predict."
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
        else:
            # Warn if target looks like regression
            if df[target].dtype in ["float64", "float32"] and df[target].nunique() > 20:
                st.warning(f"⚠️ Target has {df[target].nunique()} unique values and is float type. Are you sure this is a classification problem and not regression?")

            selected_df = df[features + [target]].copy()

            # Save original categorical info for prediction stage (features only, NOT target)
            original_cat_info = {}
            for col in features:
                if selected_df[col].dtype in ["object", "category"]:
                    original_cat_info[col] = {
                        "categories": selected_df[col].unique().tolist(),
                        "method": "label" if selected_df[col].nunique() <= 2 else "onehot"
                    }

            # Save target classes for prediction display
            target_classes = df[target].unique().tolist()

            st.session_state["target"] = target
            st.session_state["features"] = features
            st.session_state["selected_df"] = selected_df
            st.session_state["original_cat_info"] = original_cat_info
            st.session_state["target_classes"] = target_classes

            st.success(f"✅ Target: **{target}** | Features: **{len(features)}** columns selected")

            # Show class distribution
            st.subheader("Target Class Distribution")
            class_counts = df[target].value_counts()
            st.dataframe(pd.DataFrame({
                "Class": class_counts.index,
                "Count": class_counts.values,
                "Percentage": (class_counts.values / len(df) * 100).round(2)
            }), use_container_width=True)

            # Warn about imbalanced classes
            min_class_pct = (class_counts.min() / len(df) * 100)
            if min_class_pct < 10:
                st.warning(f"⚠️ Class imbalance detected! Smallest class is only {min_class_pct:.1f}% of data. Consider using SMOTE or class weights.")

            col1, col2 = st.columns(2)
            with col1:
                st.write("**🎯 Target Variable**")
                st.write(f"- {target} ({df[target].dtype}) — {df[target].nunique()} classes")
            with col2:
                st.write(f"**📊 Feature Columns ({len(features)})**")
                for f in features:
                    st.write(f"- {f} ({df[f].dtype})")

            st.subheader("Preview: Selected Data")
            st.dataframe(selected_df.head(10), use_container_width=True)


# --- Encode Target Variable ---
with st.expander("🏷️ Encode Target Variable", expanded=False):
    target = st.session_state.get("target", None)
    selected_df = st.session_state.get("selected_df", None)

    if selected_df is None or target is None:
        st.warning("⚠️ Please confirm Target & Feature Selection first.")
    else:
        if selected_df[target].dtype in ["object", "category"]:
            st.write(f"**Target `{target}` is categorical with {selected_df[target].nunique()} classes:**")
            st.write(selected_df[target].unique().tolist())

            if st.button("🏷️ Encode Target"):
                from sklearn.preprocessing import LabelEncoder

                selected_df = selected_df.copy()
                le_target = LabelEncoder()
                selected_df[target] = le_target.fit_transform(selected_df[target].astype(str))

                mapping = dict(zip(le_target.classes_, le_target.transform(le_target.classes_)))
                st.session_state["target_encoder"] = le_target
                st.session_state["target_mapping"] = mapping
                st.session_state["selected_df"] = selected_df

                st.success("✅ Target encoded!")
                st.write("**Mapping:**")
                for label, code in mapping.items():
                    st.write(f"- {label} → {code}")
        else:
            st.success(f"🎉 Target `{target}` is already numerical ({selected_df[target].dtype}). No encoding needed.")


# --- Categorical Encoding (Features) ---
with st.expander("🔄 Categorical Encoding (Features)", expanded=False):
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

        st.info("ℹ️ Recommended for Logistic Regression, SVM, KNN. Not needed for tree-based models.")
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


# --- Handle Class Imbalance (Optional) ---
with st.expander("⚖️ Handle Class Imbalance (Optional)", expanded=False):
    selected_df = st.session_state.get("selected_df", None)
    target = st.session_state.get("target", None)

    if selected_df is None or target is None:
        st.warning("⚠️ Please complete previous steps first.")
    else:
        st.write("**Current class distribution:**")
        class_counts = selected_df[target].value_counts()
        st.dataframe(pd.DataFrame({
            "Class": class_counts.index,
            "Count": class_counts.values
        }), use_container_width=True)

        balance_method = st.radio(
            "Select balancing method:",
            options=["No Balancing", "SMOTE (Oversample minority)", "Undersample majority"],
            horizontal=True
        )

        st.session_state["balance_method"] = balance_method

        if balance_method != "No Balancing":
            st.info(f"ℹ️ {balance_method} will be applied during Train/Test Split.")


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
                X, y, test_size=test_size / 100, random_state=42, stratify=y
            )

            # Apply balancing if selected
            balance_method = st.session_state.get("balance_method", "No Balancing")

            if balance_method == "SMOTE (Oversample minority)":
                try:
                    from imblearn.over_sampling import SMOTE
                    smote = SMOTE(random_state=42)
                    X_train, y_train = smote.fit_resample(X_train, y_train)
                    st.success("✅ SMOTE applied to training data!")
                except ImportError:
                    st.warning("⚠️ imbalanced-learn not installed. Run `pip install imbalanced-learn` to enable SMOTE.")

            elif balance_method == "Undersample majority":
                from sklearn.utils import resample
                train_data = pd.concat([X_train, y_train], axis=1)
                min_class_count = train_data[target].value_counts().min()

                balanced_dfs = []
                for cls in train_data[target].unique():
                    cls_data = train_data[train_data[target] == cls]
                    balanced_dfs.append(resample(cls_data, replace=False, n_samples=min_class_count, random_state=42))

                train_data = pd.concat(balanced_dfs)
                X_train = train_data[current_features]
                y_train = train_data[target]
                st.success("✅ Undersampling applied to training data!")

            st.session_state["X_train"] = X_train
            st.session_state["X_test"] = X_test
            st.session_state["y_train"] = y_train
            st.session_state["y_test"] = y_test

            st.success("✅ Data split complete!")

            col1, col2 = st.columns(2)
            col1.metric("Training Set", f"{X_train.shape[0]} rows")
            col2.metric("Test Set", f"{X_test.shape[0]} rows")

            st.write(f"**Features:** {X_train.shape[1]} columns")
            st.write(f"**Split ratio:** {100 - test_size}% train / {test_size}% test (stratified)")


# ============================================================
# STAGE 3: MODEL TRAINING
# ============================================================
st.markdown("---")
st.header("Stage 3: Model Training")

with st.expander("🤖 Train Classification Models", expanded=False):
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
                "Logistic Regression", "Ridge Classifier",
                "Decision Tree", "Random Forest",
                "Gradient Boosting", "XGBoost",
                "Support Vector Machine (SVM)", "K-Nearest Neighbors (KNN)",
                "Naive Bayes", "AdaBoost"
            ],
            default=["Logistic Regression", "Random Forest"],
            help="Pick one or more models to compare."
        )

        if st.button("🚀 Train Models"):
            if len(selected_models) == 0:
                st.warning("⚠️ Please select at least one model.")
            else:
                from sklearn.linear_model import LogisticRegression, RidgeClassifier
                from sklearn.tree import DecisionTreeClassifier
                from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier
                from sklearn.svm import SVC
                from sklearn.neighbors import KNeighborsClassifier
                from sklearn.naive_bayes import GaussianNB
                from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
                import numpy as np
                import time

                model_map = {
                    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
                    "Ridge Classifier": RidgeClassifier(random_state=42),
                    "Decision Tree": DecisionTreeClassifier(random_state=42),
                    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
                    "Gradient Boosting": GradientBoostingClassifier(n_estimators=100, random_state=42),
                    "Support Vector Machine (SVM)": SVC(probability=True, random_state=42),
                    "K-Nearest Neighbors (KNN)": KNeighborsClassifier(),
                    "Naive Bayes": GaussianNB(),
                    "AdaBoost": AdaBoostClassifier(n_estimators=100, random_state=42),
                }

                xgb_available = False
                try:
                    from xgboost import XGBClassifier
                    model_map["XGBoost"] = XGBClassifier(n_estimators=100, random_state=42, verbosity=0, use_label_encoder=False, eval_metric="logloss")
                    xgb_available = True
                except ImportError:
                    if "XGBoost" in selected_models:
                        st.warning("⚠️ XGBoost not installed. Run `pip install xgboost` to enable it.")

                # Determine averaging method
                n_classes = y_train.nunique()
                avg_method = "binary" if n_classes == 2 else "weighted"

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

                    acc = round(accuracy_score(y_test, y_pred), 4)
                    prec = round(precision_score(y_test, y_pred, average=avg_method, zero_division=0), 4)
                    rec = round(recall_score(y_test, y_pred, average=avg_method, zero_division=0), 4)
                    f1 = round(f1_score(y_test, y_pred, average=avg_method, zero_division=0), 4)

                    results.append({
                        "Model": name,
                        "Accuracy": acc,
                        "Precision": prec,
                        "Recall": rec,
                        "F1 Score": f1,
                        "Train Time (s)": train_time
                    })
                    trained_models[name] = {"model": model, "predictions": y_pred}
                    progress_bar.progress((i + 1) / len(selected_models))

                status_text.write("✅ All models trained!")

                st.session_state["trained_models"] = trained_models
                results_df = pd.DataFrame(results).sort_values(by="F1 Score", ascending=False).reset_index(drop=True)
                st.session_state["results_df"] = results_df

                st.subheader("📊 Model Comparison")
                st.dataframe(results_df, use_container_width=True)

                best = results_df.iloc[0]
                st.success(f"🏆 Best Model: **{best['Model']}** — Accuracy: {best['Accuracy']} | F1: {best['F1 Score']} | Precision: {best['Precision']} | Recall: {best['Recall']}")


# ============================================================
# STAGE 4: VISUALIZATION
# ============================================================
st.markdown("---")
st.header("Stage 4: Visualization")

with st.expander("📊 Confusion Matrix", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    y_test = st.session_state.get("y_test", None)

    if trained_models is None or y_test is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt
        import numpy as np
        from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

        model_name = st.selectbox("Select model:", options=list(trained_models.keys()), key="viz_cm")
        y_pred = trained_models[model_name]["predictions"]

        cm = confusion_matrix(y_test, y_pred)

        # Get class labels
        target_encoder = st.session_state.get("target_encoder", None)
        if target_encoder is not None:
            labels = target_encoder.classes_
        else:
            labels = sorted(y_test.unique())

        fig, ax = plt.subplots(figsize=(8, 6))
        disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
        disp.plot(cmap="Blues", ax=ax, values_format="d")
        ax.set_title(f"{model_name} — Confusion Matrix")
        plt.tight_layout()
        st.pyplot(fig)


with st.expander("📈 ROC Curve", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    y_test = st.session_state.get("y_test", None)

    if trained_models is None or y_test is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt
        import numpy as np
        from sklearn.metrics import roc_curve, auc
        from sklearn.preprocessing import label_binarize

        model_name = st.selectbox("Select model:", options=list(trained_models.keys()), key="viz_roc")
        model = trained_models[model_name]["model"]

        n_classes = y_test.nunique()

        if n_classes == 2:
            # Binary ROC
            if hasattr(model, "predict_proba"):
                y_prob = model.predict_proba(st.session_state["X_test"])[:, 1]
                fpr, tpr, _ = roc_curve(y_test, y_prob)
                roc_auc = auc(fpr, tpr)

                fig, ax = plt.subplots(figsize=(8, 5))
                ax.plot(fpr, tpr, color="#3498db", lw=2, label=f"AUC = {roc_auc:.4f}")
                ax.plot([0, 1], [0, 1], "r--", lw=1, label="Random (AUC = 0.5)")
                ax.set_xlabel("False Positive Rate")
                ax.set_ylabel("True Positive Rate")
                ax.set_title(f"{model_name} — ROC Curve")
                ax.legend()
                st.pyplot(fig)
            else:
                st.info(f"ℹ️ {model_name} does not support probability estimates for ROC curve.")
        else:
            # Multiclass ROC
            if hasattr(model, "predict_proba"):
                y_prob = model.predict_proba(st.session_state["X_test"])
                classes = sorted(y_test.unique())
                y_test_bin = label_binarize(y_test, classes=classes)

                fig, ax = plt.subplots(figsize=(8, 5))
                for i, cls in enumerate(classes):
                    fpr, tpr, _ = roc_curve(y_test_bin[:, i], y_prob[:, i])
                    roc_auc = auc(fpr, tpr)
                    label_name = cls
                    target_encoder = st.session_state.get("target_encoder", None)
                    if target_encoder is not None:
                        label_name = target_encoder.classes_[i]
                    ax.plot(fpr, tpr, lw=2, label=f"Class {label_name} (AUC = {roc_auc:.2f})")

                ax.plot([0, 1], [0, 1], "r--", lw=1)
                ax.set_xlabel("False Positive Rate")
                ax.set_ylabel("True Positive Rate")
                ax.set_title(f"{model_name} — ROC Curves (One-vs-Rest)")
                ax.legend(fontsize=8)
                st.pyplot(fig)
            else:
                st.info(f"ℹ️ {model_name} does not support probability estimates for ROC curve.")


with st.expander("📊 Classification Report", expanded=False):
    trained_models = st.session_state.get("trained_models", None)
    y_test = st.session_state.get("y_test", None)

    if trained_models is None or y_test is None:
        st.warning("⚠️ Please train models first.")
    else:
        from sklearn.metrics import classification_report

        model_name = st.selectbox("Select model:", options=list(trained_models.keys()), key="viz_report")
        y_pred = trained_models[model_name]["predictions"]

        target_encoder = st.session_state.get("target_encoder", None)
        if target_encoder is not None:
            target_names = [str(c) for c in target_encoder.classes_]
        else:
            target_names = [str(c) for c in sorted(y_test.unique())]

        report = classification_report(y_test, y_pred, target_names=target_names, output_dict=True)
        report_df = pd.DataFrame(report).transpose().round(4)
        st.dataframe(report_df, use_container_width=True)


with st.expander("🏅 Model Comparison Chart", expanded=False):
    results_df = st.session_state.get("results_df", None)

    if results_df is None:
        st.warning("⚠️ Please train models first.")
    else:
        import matplotlib.pyplot as plt

        metric = st.radio("Select metric to compare:", options=["Accuracy", "Precision", "Recall", "F1 Score"], horizontal=True)

        fig, ax = plt.subplots(figsize=(10, 5))
        colors = ["#2ecc71" if v == results_df[metric].max() else "#3498db" for v in results_df[metric]]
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
            st.info("ℹ️ Feature importance is only available for tree-based models.")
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

        # Pure numerical columns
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

            # Decode prediction back to original label
            target_encoder = st.session_state.get("target_encoder", None)
            if target_encoder is not None:
                predicted_label = target_encoder.inverse_transform([int(prediction)])[0]
            else:
                predicted_label = prediction

            st.success(f"🎯 Predicted Class: **{predicted_label}**")
            st.write(f"Model used: **{model_name}**")

            # Show prediction probabilities if available
            if hasattr(model, "predict_proba"):
                proba = model.predict_proba(input_df)[0]
                classes = sorted(st.session_state["y_train"].unique())

                if target_encoder is not None:
                    class_labels = target_encoder.inverse_transform(classes)
                else:
                    class_labels = classes

                proba_df = pd.DataFrame({
                    "Class": class_labels,
                    "Probability": [round(p, 4) for p in proba]
                }).sort_values(by="Probability", ascending=False).reset_index(drop=True)

                st.subheader("Prediction Probabilities")
                st.dataframe(proba_df, use_container_width=True)