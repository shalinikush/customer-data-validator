import pandas as pd

def validate_data(df):

    errors = []

    # Missing values
    missing_rows = df[df.isnull().any(axis=1)]

    if len(missing_rows) > 0:
        errors.append(
            f"Found {len(missing_rows)} rows with missing values"
        )

    # Duplicate customer IDs
    if "customer_id" in df.columns:

        duplicate_ids = df[
            df.duplicated("customer_id")
        ]

        if len(duplicate_ids) > 0:
            errors.append(
                f"Found {len(duplicate_ids)} duplicate customer IDs"
            )

    # Invalid phone numbers
    if "phone_number" in df.columns:

        invalid_phone = df[
            ~df["phone_number"]
            .astype(str)
            .str.fullmatch(r"\d{10}")
        ]

        if len(invalid_phone) > 0:
            errors.append(
                f"Found {len(invalid_phone)} invalid phone numbers"
            )

    # Invalid emails
    if "email" in df.columns:

        email_pattern = (
            r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
        )

        invalid_email = df[
            df["email"].notna()
            &
            ~df["email"]
            .astype(str)
            .str.match(email_pattern)
        ]

        if len(invalid_email) > 0:
            errors.append(
                f"Found {len(invalid_email)} invalid emails"
            )

    return errors