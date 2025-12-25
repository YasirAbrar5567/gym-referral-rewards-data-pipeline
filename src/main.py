import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def profile_table(df: pd.DataFrame, name: str) -> pd.DataFrame:
    profile = pd.DataFrame({
        "column_name": df.columns,
        "null_count": df.isna().sum().values,
        "distinct_count": df.nunique().values,
    })
    profile_path = os.path.join(OUTPUT_DIR, f"{name}_profile.csv")
    profile.to_csv(profile_path, index=False)
    print(f"Saved profile for {name} -> {profile_path}")
    return profile

def profile_all(dfs: dict):
    for name, df in dfs.items():
        profile_table(df, name)

def load_tables():
    files = {
        "user_referrals": "user_referrals.csv",
        "user_referral_logs": "user_referral_logs.csv",
        "user_logs": "user_logs.csv",
        "user_referral_statuses": "user_referral_statuses.csv",
        "referral_rewards": "referral_rewards.csv",
        "paid_transactions": "paid_transactions.csv",
        "lead_logs": "lead_log.csv",
    }
    dfs = {}
    for name, fname in files.items():
        path = os.path.join(DATA_DIR, fname)
        dfs[name] = pd.read_csv(path)
        print(f"{name}: {dfs[name].shape}")
    return dfs

def build_referral_details(dfs: dict) -> pd.DataFrame:
    ur = dfs["user_referrals"]
    url = dfs["user_referral_logs"]
    ul = dfs["user_logs"]
    urs = dfs["user_referral_statuses"]
    rr = dfs["referral_rewards"]
    pt = dfs["paid_transactions"]
    ll = dfs["lead_logs"]

    df = ur.merge(
        url,
        left_on="referral_id",
        right_on="user_referral_id",
        how="left",
        suffixes=("", "_log"),
    )

    df = df.merge(
        urs,
        left_on="user_referral_status_id",
        right_on="id",
        how="left",
        suffixes=("", "_status"),
    )

    df = df.merge(
        rr,
        left_on="referral_reward_id",
        right_on="id",
        how="left",
        suffixes=("", "_reward"),
    )

    df = df.merge(
        pt,
        on="transaction_id",
        how="left",
        suffixes=("", "_txn"),
    )

    ref = ul.add_prefix("referrer_")
    df = df.merge(
        ref,
        left_on="referrer_id",
        right_on="referrer_user_id",
        how="left",
    )
    print("Columns after joins:", df.columns.tolist())

        # Cast timestamps to datetime
    df["referral_at"] = pd.to_datetime(df["referral_at"])
    df["updated_at"] = pd.to_datetime(df["updated_at"])
    df["created_at"] = pd.to_datetime(df["created_at"])
    df["transaction_at"] = pd.to_datetime(df["transaction_at"])
    df["created_at_reward"] = pd.to_datetime(df["created_at_reward"])


    # Cast numeric
    df["reward_value"] = pd.to_numeric(df["reward_value"], errors="coerce")
        # Valid condition 1
    cond_valid1 = (
    (df["reward_value"] > 0) &
    (df["description"] == "Berhasil") &
    df["transaction_id"].notna() &
    (df["transaction_status"] == "PAID") &
    (df["transaction_type"] == "NEW") &
    (df["transaction_at"] > df["referral_at"])
    )

    cond_valid2 = (
        df["description"].isin(["Menunggu", "Tidak Berhasil"]) &
        (df["reward_value"].isna() | (df["reward_value"] == 0))
    )

    df["is_business_logic_valid"] = cond_valid1 | cond_valid2
    df["referral_source_category"] = df["referral_source"].map({
    "User Sign Up": "Online",
    "Draft Transaction": "Offline",
    }).fillna("Other")


    print("Joined referral_details shape:", df.shape)
    df = df.rename(columns={"referrer_id_x": "referrer_id"})
    return df

def main():
    dfs = load_tables()
    profile_all(dfs)
    referral_details = build_referral_details(dfs)
    output_cols = [
    "referral_id",
    "referral_source",
    "referral_at",
    "referrer_id",  
    "referee_id",
    "transaction_id",
    "transaction_status",
    "transaction_at",
    "transaction_location",
    "transaction_type",
    "reward_value",
    "is_business_logic_valid",
    "referral_source_category"
    ]
    final = referral_details[output_cols].dropna()
    final.to_csv(os.path.join(OUTPUT_DIR, "referral_rewards_report.csv"), index=False)
    print("Saved final report")

    print(referral_details.head())

if __name__ == "__main__":
    main()
