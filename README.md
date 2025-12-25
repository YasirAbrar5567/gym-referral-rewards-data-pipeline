# Referral Rewards ETL Pipeline
<img width="365" height="468" alt="Screenshot 2025-12-06 005618" src="https://github.com/user-attachments/assets/0dc4f5da-e78e-4001-bd76-2c89efb4acb1" />

## Overview

This project is a small data engineering ETL pipeline that processes a gym referral program dataset.  
It reads multiple CSV files, joins them into a unified referral-level table, applies business rules to validate rewards, and outputs a final clean report for analysis.

## Data & Business Context

- Each row in `user_referrals` represents a referral created by a referrer for a referee.
- Logs, rewards, transactions, and user info are spread across several tables.
- The goal is to:
  - Join all related tables into a single view.
  - Compute whether each referral is **business-logic valid**.
  - Categorize the **referral source** (Online/Offline).

## Project Structure
referral_project/
├─ data/ # Input CSV files
│ ├─ user_referrals.csv
│ ├─ user_referral_logs.csv
│ ├─ user_logs.csv
│ ├─ user_referral_statuses.csv
│ ├─ referral_rewards.csv
│ ├─ paid_transactions.csv
│ └─ lead_log.csv
├─ src/
│ └─ main.py # Main ETL pipeline script
├─ output/ # Generated profiles + final report
│ ├─ *_profile.csv
│ └─ referral_rewards_report.csv
└─ README.md


## What the Pipeline Does

### 1. Load

Reads all 7 input CSVs into Pandas DataFrames from the `data/` folder.

### 2. Profile

For each table, computes:

- `null_count` per column  
- `distinct_count` per column  

and writes `*_profile.csv` files to the `output/` folder.  
This helps understand data quality (missing values, uniqueness, etc.).

### 3. Transform & Join

Builds a unified referral-level DataFrame by:

- Joining:
  - `user_referrals` + `user_referral_logs`
  - + `user_referral_statuses`
  - + `referral_rewards`
  - + `paid_transactions`
  - + referrer info from `user_logs`
- Converting date/time columns to `datetime`.
- Converting `reward_value` to numeric.

### 4. Business Logic

Adds a boolean column: `is_business_logic_valid`.

A referral is considered **valid** if one of these holds:

- **Valid condition 1 (successful rewarded referral)**  
  - `reward_value > 0`  
  - status (`description`) == `"Berhasil"`  
  - has a `transaction_id`  
  - `transaction_status == "PAID"`  
  - `transaction_type == "NEW"`  
  - `transaction_at > referral_at`

- **Valid condition 2 (no reward expected)**  
  - status (`description`) in `["Menunggu", "Tidak Berhasil"]`  
  - `reward_value` is null or zero  

The final column is:

- `is_business_logic_valid = cond_valid1 OR cond_valid2`

### 5. Derived Fields

Adds:

- `referral_source_category`:
  - `"User Sign Up"` → `"Online"`
  - `"Draft Transaction"` → `"Offline"`
  - otherwise → `"Other"`

### 6. Output

Writes `output/referral_rewards_report.csv` with selected columns, for example:

- `referral_id`
- `referral_source`
- `referral_source_category`
- `referral_at`
- `referrer_id`
- `referee_id`
- `transaction_id`
- `transaction_status`
- `transaction_at`
- `transaction_location`
- `transaction_type`
- `reward_value`
- `is_business_logic_valid`

## How to Run

### 1. Install dependencies

From the project root:
`pip install -r requirements.txt`

### 2. Place input data

Make sure all CSV files are in the `data/` folder with the expected filenames:

- `user_referrals.csv`
- `user_referral_logs.csv`
- `user_logs.csv`
- `user_referral_statuses.csv`
- `referral_rewards.csv`
- `paid_transactions.csv`
- `lead_log.csv`

### 3. Run the pipeline

From the project root:
`python src/main.py`

