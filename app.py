
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from validator import validate_data

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Customer Data Validator",
    page_icon="📊",
    layout="wide"
)

st.title("Customer Data Validation Dashboard")

# ==================================================
# FILE UPLOAD
# ==================================================

uploaded_file = st.file_uploader(
    "Upload Customer Dataset",
    type=["csv", "xlsx"]
)

# ==================================================
# MAIN PROCESS
# ==================================================

if uploaded_file is not None:

    # ------------------------------------------------
    # READ FILE
    # ------------------------------------------------

    try:

        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.success("Dataset processed successfully")
    except Exception as e:

        st.error(f"Error reading file: {e}")
        st.stop()

    # ------------------------------------------------
    # DATE FORMATTING
    # ------------------------------------------------

    display_df = df.copy()

    if "signup_date" in df.columns:

        df["signup_date"] = pd.to_datetime(
            df["signup_date"],
            errors="coerce",
            dayfirst=True
        )

        display_df["signup_date"] = (
            df["signup_date"]
            .dt.strftime("%d-%m-%Y")
        )

    # ------------------------------------------------
    # DATASET PREVIEW
    # ------------------------------------------------

    st.subheader("Dataset Preview")
    st.dataframe(display_df.head(20))

    # ------------------------------------------------
    # DATASET INFORMATION
    # ------------------------------------------------

    st.subheader("Dataset Information")

    col1, col2 = st.columns(2)

    col1.metric("Rows", df.shape[0])
    col2.metric("Columns", df.shape[1])

    # ------------------------------------------------
    # VALIDATION
    # ------------------------------------------------

    errors = validate_data(df)

    st.subheader("Validation Results")

    if len(errors) == 0:
        st.success("No validation issues found.")
    else:
        for error in errors:
            st.error(error)

    st.download_button(
        "Download Validation Report",
        "\n".join(errors),
        "validation_report.txt",
        "text/plain"
    )

    # ------------------------------------------------
    # COUNTS
    # ------------------------------------------------

    duplicate_count = df.duplicated().sum()

    missing_cells = df.isnull().sum().sum()

    gmail_count = 0

    if "email" in df.columns:
        gmail_count = (
            df["email"]
            .astype(str)
            .str.contains("@gmail.com", na=False)
            .sum()
        )

    invalid_email_count = 0

    if "email" in df.columns:

        invalid_email_count = len(
            df[
                df["email"].notna()
                &
                ~df["email"].astype(str).str.contains(
                    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$",
                    regex=True
                )
            ]
        )

    invalid_phone_count = 0

    if "phone_number" in df.columns:

        invalid_phone_count = len(
            df[
                ~df["phone_number"]
                .astype(str)
                .str.fullmatch(r"\d{10}")
            ]
        )

    # ------------------------------------------------
    # DATA QUALITY SUMMARY
    # ------------------------------------------------

    st.subheader("Data Quality Summary")

    missing_count = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values
    })

    st.dataframe(
        missing_count,
        use_container_width=True
    )

    # ------------------------------------------------
    # MISSING VALUES CHART
    # ------------------------------------------------

    st.subheader("Missing Values Chart")

    missing_values = (
        df.isnull()
        .sum()
        .sort_values(ascending=False)
    )

    missing_values = missing_values[
        missing_values > 0
    ]

    if len(missing_values) > 0:

        fig, ax = plt.subplots(figsize=(6, 3))

        ax.bar(
            missing_values.index,
            missing_values.values,
            color="steelblue"

        )

        ax.set_title(
            "Missing Values Per Column"
        )

        ax.set_ylabel(
            "Missing Count"
        )

        plt.xticks(rotation=45)
        plt.tight_layout()

        st.pyplot(fig)

    else:

        st.success(
            "No missing values found."
        )

    # ------------------------------------------------
    # KPI METRICS
    # ------------------------------------------------

    st.subheader("Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Records",
        len(df)
    )

    col2.metric(
        "Missing Emails",
        df["email"].isnull().sum()
        if "email" in df.columns else 0
    )

    col3.metric(
        "Duplicate Rows",
        duplicate_count
    )

    col4.metric(
        "Gmail Users",
        gmail_count
    )

    col5, col6 = st.columns(2)

    col5.metric(
        "Invalid Emails",
        invalid_email_count
    )

    col6.metric(
        "Invalid Phones",
        invalid_phone_count
    )

    # ------------------------------------------------
    # COMPLETENESS
    # ------------------------------------------------

    total_cells = (
        df.shape[0] * df.shape[1]
    )

    completeness = (
        (total_cells - missing_cells)
        / total_cells
    ) * 100

    st.metric(
        "Data Completeness %",
        f"{completeness:.2f}%"
    )

    # ------------------------------------------------
    # VALIDATION SUMMARY
    # ------------------------------------------------

    st.subheader("Validation Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Missing Values",
        int(missing_cells)
    )

    col2.metric(
        "Duplicate Rows",
        duplicate_count
    )

    col3.metric(
        "Validation Errors",
        len(errors)
    )

    # ------------------------------------------------
    # DATA QUALITY SCORE
    # ------------------------------------------------

    st.subheader("Data Quality Score")

    quality_score = completeness

    st.progress(
        int(quality_score)
    )

    if quality_score >= 95:
        st.success(
            f"Excellent Data Quality (A): {quality_score:.2f}%"
        )
    elif quality_score >= 85:
        st.info(
            f"Good Data Quality (B): {quality_score:.2f}%"
        )
    elif quality_score >= 70:
        st.warning(
            f"Average Data Quality (C): {quality_score:.2f}%"
        )
    else:
        st.error(
            f"Poor Data Quality (F): {quality_score:.2f}%"
        )

    # ------------------------------------------------
    # PIE CHART
    # ------------------------------------------------

    st.subheader(
        "Data Completeness Pie Chart"
    )

    valid_cells = (
        total_cells - missing_cells
    )

    fig, ax = plt.subplots(
        figsize=(4, 4)
    )

    ax.pie(
        [valid_cells, missing_cells],
        labels=[
            "Valid Data",
            "Missing Data"
        ],
        autopct="%1.1f%%"
    )

    ax.set_title(
        "Data Quality Distribution"
    )
    
    plt.tight_layout()

    st.pyplot(fig)

    # ------------------------------------------------
    # CITY DISTRIBUTION
    # ------------------------------------------------

    if "city" in df.columns:

        st.subheader(
            "Customer Distribution by City"
        )

        city_counts = (
            df["city"]
            .value_counts()
        )

        fig, ax = plt.subplots(
            figsize=(8, 4)
        )

        ax.bar(
            city_counts.index,
            city_counts.values,
            color="steelblue"
        )

        ax.set_title(
            "Customers Per City"
        )

        plt.xticks(rotation=45)
        plt.tight_layout()

        st.pyplot(fig)

        st.subheader(
            "Top 5 Cities"
        )

        st.dataframe(
            city_counts.head(5)
            .reset_index()
        )

    # ------------------------------------------------
    # EMAIL DOMAIN ANALYSIS
    # ------------------------------------------------

    if "email" in df.columns:

        st.subheader(
            "Top Email Domains"
        )

        email_domains = (
            df["email"]
            .dropna()
            .astype(str)
            .str.split("@")
            .str[-1]
        )

        domain_counts = (
            email_domains
            .value_counts()
            .head(10)
        )

        fig, ax = plt.subplots(
            figsize=(10, 5)
        )

        ax.bar(
            domain_counts.index,
            domain_counts.values,
            color="steelblue"
        )

        plt.xticks(
            rotation=45,
            ha="right"
        )

        plt.tight_layout()

        st.pyplot(fig)

    # ------------------------------------------------
    # FILTERS
    # ------------------------------------------------

    st.subheader(
        "Customer Filters"
    )

    if "city" in df.columns:

        selected_city = st.selectbox(
            "Select City",
            ["All"] +
            sorted(
                df["city"]
                .dropna()
                .unique()
                .tolist()
            )
        )

    else:

        selected_city = "All"

    search_name = st.text_input(
        "Search Customer Name"
    )

    filtered_df = df.copy()

    if (
        selected_city != "All"
        and "city" in filtered_df.columns
    ):

        filtered_df = filtered_df[
            filtered_df["city"]
            == selected_city
        ]

    if (
        search_name
        and "full_name" in filtered_df.columns
    ):

        filtered_df = filtered_df[
            filtered_df["full_name"]
            .astype(str)
            .str.contains(
                search_name,
                case=False,
                na=False
            )
        ]

    st.write(
        f"Filtered Records: {len(filtered_df)}"
    )

    filtered_display = filtered_df.copy()

    if "signup_date" in filtered_display.columns:

        filtered_display["signup_date"] = (
            pd.to_datetime(
                filtered_display["signup_date"],
                errors="coerce"
            )
            .dt.strftime("%d-%m-%Y")
        )

    st.dataframe(
        filtered_display,
        use_container_width=True
    )

    # ------------------------------------------------
    # DOWNLOADS
    # ------------------------------------------------

    st.subheader("Downloads")

    st.download_button(
        "Download Filtered Data",
        filtered_df.to_csv(index=False),
        "filtered_customers.csv",
        "text/csv"
    )

    if "email" in df.columns:

        clean_df = df.dropna(
            subset=["email"]
        )

        st.download_button(
            "Download Clean Dataset",
            clean_df.to_csv(index=False),
            "clean_customers.csv",
            "text/csv"
        )

    st.download_button(
        "Download Original Dataset",
        df.to_csv(index=False),
        "original_dataset.csv",
        "text/csv"
    )

    # ------------------------------------------------
    # DATASET STATISTICS
    # ------------------------------------------------

    st.subheader(
        "Dataset Statistics"
    )

    numeric_df = df.select_dtypes(
        include=["number"]
    )

    if not numeric_df.empty:

        st.write(
            "Numeric Statistics"
        )

        st.dataframe(
            numeric_df.describe()
        )

    categorical_df = df.select_dtypes(
        include=["object"]
    )

    if not categorical_df.empty:

        st.write(
            "Categorical Statistics"
        )

        st.dataframe(
            categorical_df.describe()
        )

    datetime_df = df.select_dtypes(
        include=["datetime64[ns]"]
    )

    if not datetime_df.empty:

        st.write(
            "Date Statistics"
        )

        date_stats = pd.DataFrame({
            "Minimum Date":
                datetime_df.min(),
            "Maximum Date":
                datetime_df.max()
        })

        st.dataframe(
            date_stats
        )

    # ------------------------------------------------
    # DATASET SCHEMA
    # ------------------------------------------------

    st.subheader(
        "Dataset Schema"
    )

    schema_df = pd.DataFrame({
        "Column Name":
            df.columns,
        "Data Type":
            df.dtypes.astype(str)
    })

    st.dataframe(
        schema_df,
        use_container_width=True
    )
    # ------------------------------------------------
    # FOOTER
    # ------------------------------------------------

    st.markdown("---")
    st.caption(
        "Customer Data Validation Dashboard | Built with Streamlit"
   )

else:

    st.info(
        "Please upload a CSV or Excel file to begin validation."
    )
