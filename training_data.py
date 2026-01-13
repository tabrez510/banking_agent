"""
Shared training data and functions for Vanna 2.0 agent
This module contains all training data that can be loaded into agent memory
"""

# DDL Statements
CUSTOMERS_DDL = """
CREATE TABLE customers (
    -- Primary Key
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    
    -- Customer Identification
    customer_number VARCHAR(20) UNIQUE NOT NULL,
    
    -- Personal Information
    first_name VARCHAR(100) NOT NULL,
    middle_name VARCHAR(100),
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(10),
    nationality VARCHAR(50),
    marital_status VARCHAR(20),
    
    -- Contact Details
    email VARCHAR(150) UNIQUE,
    phone_primary VARCHAR(20) NOT NULL,
    phone_secondary VARCHAR(20),
    
    -- KYC Documents
    pan_number VARCHAR(10) UNIQUE,
    aadhaar_number VARCHAR(12) UNIQUE,
    passport_number VARCHAR(20),
    
    -- Employment & Financial
    occupation VARCHAR(100),
    annual_income DECIMAL(15,2),
    employer_name VARCHAR(200),
    
    -- Address Information
    address_line1 VARCHAR(200) NOT NULL,
    address_line2 VARCHAR(200),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    country VARCHAR(50) DEFAULT 'India',
    
    -- Banking Classification
    customer_type VARCHAR(50),        -- Individual, Joint, Senior Citizen, NRI
    customer_segment VARCHAR(50),     -- Premium, Wealth, Classic, Regular
    
    -- KYC Status
    kyc_status VARCHAR(20),
    kyc_verification_date DATE,
    
    -- Risk & Credit
    risk_category VARCHAR(20),        -- Low, Medium, High
    credit_score INT,
    
    -- Banking Relationship
    account_opening_date DATE NOT NULL,
    relationship_manager VARCHAR(100),
    branch_code VARCHAR(20),
    customer_status VARCHAR(20) DEFAULT 'Active',
    
    -- Timestamps
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);
"""

ACCOUNTS_DDL = """
CREATE TABLE accounts (
    -- Primary Key
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    
    -- Account Identification
    account_number VARCHAR(20) UNIQUE NOT NULL,
    customer_id INT,
    
    -- Account Type
    account_type VARCHAR(50) NOT NULL,    -- Savings, Current, FD, RD, Salary
    account_subtype VARCHAR(50),          -- Regular, Premium, Zero Balance
    
    -- Currency & Status
    currency VARCHAR(3) DEFAULT 'INR',
    account_status VARCHAR(20) DEFAULT 'Active', -- Active, Dormant, Frozen, Closed
    
    -- Dates
    opening_date DATE NOT NULL,
    closing_date DATE,
    
    -- Balance Information (in rupees)
    current_balance DECIMAL(18,2) DEFAULT 0.00,
    available_balance DECIMAL(18,2) DEFAULT 0.00,
    hold_amount DECIMAL(18,2) DEFAULT 0.00,
    overdraft_limit DECIMAL(15,2) DEFAULT 0.00,
    
    -- Interest & Maturity (for FD/RD)
    interest_rate DECIMAL(5,2),
    maturity_date DATE,
    maturity_amount DECIMAL(18,2),
    
    -- Account Rules
    minimum_balance DECIMAL(10,2),
    
    -- Nomination
    nomination_registered BOOLEAN DEFAULT FALSE,
    nominee_name VARCHAR(200),
    nominee_relationship VARCHAR(50),
    
    -- Banking Codes
    branch_code VARCHAR(20) NOT NULL,
    ifsc_code VARCHAR(11) NOT NULL,       -- Indian Financial System Code
    micr_code VARCHAR(9),                 -- Magnetic Ink Character Recognition
    
    -- Account Mode
    account_mode VARCHAR(20),             -- Single, Joint, Either or Survivor
    scheme_code VARCHAR(50),
    
    -- Transaction Summary
    last_transaction_date DATE,
    last_credit_date DATE,
    last_debit_date DATE,
    total_credits DECIMAL(18,2) DEFAULT 0.00,
    total_debits DECIMAL(18,2) DEFAULT 0.00,
    
    -- Features
    statement_frequency VARCHAR(20),      -- Monthly, Quarterly, Half-Yearly
    debit_card_issued BOOLEAN DEFAULT FALSE,
    internet_banking_enabled BOOLEAN DEFAULT FALSE,
    mobile_banking_enabled BOOLEAN DEFAULT FALSE,
    
    -- Timestamp
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Key
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);
"""

TRANSACTIONS_DDL = """
CREATE TABLE transactions (
    -- Primary Key
    transaction_id INT AUTO_INCREMENT PRIMARY KEY,
    
    -- Transaction Identification
    transaction_reference VARCHAR(50) UNIQUE NOT NULL,
    account_id INT,
    
    -- Transaction Timing
    transaction_date DATE NOT NULL,
    transaction_time TIME NOT NULL,
    transaction_timestamp TIMESTAMP NOT NULL,
    value_date DATE NOT NULL,
    
    -- Transaction Details
    transaction_type VARCHAR(50) NOT NULL,    -- Deposit, Withdrawal, Transfer, UPI, NEFT, RTGS
    transaction_mode VARCHAR(50) NOT NULL,    -- Cash, Cheque, Online, ATM, UPI
    debit_credit VARCHAR(10) NOT NULL,        -- Debit or Credit
    
    -- Amount Details
    transaction_amount DECIMAL(18,2) NOT NULL,
    currency VARCHAR(3) DEFAULT 'INR',
    exchange_rate DECIMAL(10,4) DEFAULT 1.0000,
    balance_after_transaction DECIMAL(18,2),
    
    -- Counterparty Information
    counterparty_account VARCHAR(20),
    counterparty_name VARCHAR(200),
    counterparty_ifsc VARCHAR(11),
    counterparty_bank VARCHAR(200),
    
    -- Instrument Details
    instrument_type VARCHAR(50),              -- Cheque, DD, Pay Order
    instrument_number VARCHAR(50),
    instrument_date DATE,
    
    -- Payment Reference
    utr_number VARCHAR(50),                   -- Unique Transaction Reference
    transaction_description TEXT,
    purpose_code VARCHAR(10),                 -- P0101, P0201, P1401 (RBI codes)
    
    -- Charges & Tax
    charges DECIMAL(10,2) DEFAULT 0.00,
    tax_amount DECIMAL(10,2) DEFAULT 0.00,
    
    -- Banking Details
    branch_code VARCHAR(20),
    channel VARCHAR(50),                      -- Branch, ATM, Mobile App, UPI
    
    -- Device & Location
    device_id VARCHAR(100),
    ip_address VARCHAR(45),
    location VARCHAR(200),
    
    -- Status
    status VARCHAR(20) DEFAULT 'Success',     -- Success, Pending, Failed, Reversed
    
    -- Timestamp
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Foreign Key
    FOREIGN KEY (account_id) REFERENCES accounts(account_id)
);
"""

# Banking Domain Documentation
BANKING_DOCUMENTATION = """
COMPREHENSIVE BANKING DATABASE DOCUMENTATION

=== CUSTOMERS TABLE (35 columns) ===
Purpose: Store complete customer profile and KYC information

Key Columns:
- customer_id: Unique internal ID (primary key)
- customer_number: External customer reference (CUST0000000001)
- first_name, middle_name, last_name: Full name
- date_of_birth: For age verification and senior citizen benefits
- gender: Male, Female, Other
- nationality: Usually Indian, but includes NRI, OCI
- marital_status: Single, Married, Divorced, Widowed

Contact Information:
- email: Unique email for digital banking
- phone_primary: Primary contact number
- phone_secondary: Alternate number (optional)

KYC Documents (Mandatory in India):
- pan_number: 10-character PAN (AAAAA1234A format)
- aadhaar_number: 12-digit Aadhaar number
- passport_number: For international customers/NRI

Financial Profile:
- occupation: Salaried, Self-Employed, Business, Professional, Retired
- annual_income: Yearly income in rupees
- employer_name: Company name for salaried customers

Address:
- address_line1, address_line2: Street address
- city, state, pincode: Location details
- country: Usually India

Banking Classification:
- customer_type: Individual, Joint, Minor, Senior Citizen, NRI
- customer_segment: Premium (10%), Wealth (15%), Classic (25%), Regular (45%), Pensioner (5%)

Risk Assessment:
- kyc_status: Verified, Pending, Expired, Under Review
- kyc_verification_date: Last KYC update
- risk_category: Low (90%), Medium (8%), High (2%)
- credit_score: 300-900 range (CIBIL score)

Banking Relationship:
- account_opening_date: First account date
- relationship_manager: Assigned RM for premium customers
- branch_code: Home branch (BR1000-BR9999)
- customer_status: Active (90%), Dormant (8%), Suspended (2%)

=== ACCOUNTS TABLE (33 columns) ===
Purpose: Store account details, balances, and banking features

Key Columns:
- account_id: Unique internal ID (primary key)
- account_number: 15-digit account number (ACC000000000000001)
- customer_id: Links to customers table (foreign key)

Account Classification:
- account_type: 
  * Savings (60%): Regular savings with interest
  * Current (25%): For businesses, no interest, higher charges
  * Fixed Deposit (10%): Locked amount with high interest
  * Recurring Deposit (3%): Monthly savings
  * Salary (2%): Zero balance salary accounts

Balance Information:
- current_balance: Total money in account
- available_balance: current_balance - hold_amount
- hold_amount: Frozen amount (cheques clearing, disputes)
- overdraft_limit: Extra credit allowed (Current accounts only)

Account Status:
- Active: Regular use (85%)
- Dormant: No transactions in 2+ years (10%)
- Frozen: Blocked by bank/court order (3%)
- Closed: Permanently closed (2%)

=== TRANSACTIONS TABLE (32 columns) ===
Purpose: Record every banking transaction with complete audit trail

Transaction Types:
- Deposit: Cash/cheque deposit at branch
- Withdrawal: Cash withdrawal from branch
- Salary Credit: Monthly salary received
- Interest Credit: Interest earned
- ATM Withdrawal: Cash from ATM
- UPI Payment: Unified Payments Interface
- NEFT: National Electronic Funds Transfer (batch, 2-hour settlement)
- RTGS: Real Time Gross Settlement (instant, >₹2 lakh)
- IMPS: Immediate Payment Service (instant, any amount)

Debit vs Credit:
- Debit: Money going OUT of account (withdrawals, payments)
- Credit: Money coming INTO account (deposits, salary)

Transaction Status:
- Success (92%): Completed successfully
- Pending (5%): Processing (inter-bank delay)
- Failed (3%): Rejected (insufficient balance, technical error)

=== COMMON BANKING TERMS ===
- Lakh = 1,00,000 (100 thousand)
- Crore = 1,00,00,000 (10 million)
- Dormant Account = No transactions in 2+ years
- NRI = Non-Resident Indian
- KYC = Know Your Customer (identity verification)
- CIBIL = Credit Information Bureau (credit score agency)

=== QUERY TIPS ===
1. For balance queries, always use current_balance from accounts table
2. For transaction totals, filter by status = 'Success'
3. For date ranges, use transaction_date (not transaction_timestamp)
4. For customer analysis, JOIN customers with accounts
5. For transaction analysis, JOIN transactions with accounts and customers
6. Dormant accounts have account_status = 'Dormant'
7. Active accounts have account_status = 'Active'
8. Credits increase balance, debits decrease balance
9. Always format large numbers as lakhs/crores for Indian users
10. Use DATE_FORMAT for grouping by month/quarter/year
"""

# Example Q&A pairs (subset - full list in train_v2.py)
EXAMPLE_QA_PAIRS = [
    ("Show all customer details", """
SELECT customer_id, customer_number, first_name, last_name, email, phone_primary, 
       city, state, customer_type, customer_segment, annual_income, credit_score
FROM customers
LIMIT 100
"""),
    ("Show top customers by balance", """
SELECT c.customer_id, c.first_name, c.last_name, a.account_number, 
       a.account_type, a.current_balance
FROM customers c
JOIN accounts a ON c.customer_id = a.customer_id
ORDER BY a.current_balance DESC
LIMIT 10
"""),
    ("List all savings accounts", """
SELECT account_number, customer_id, account_type, account_subtype, 
       current_balance, account_status, ifsc_code, branch_code
FROM accounts
WHERE account_type = 'Savings'
ORDER BY current_balance DESC
"""),
    ("Show recent transactions", """
SELECT transaction_reference, transaction_date, transaction_type, 
       transaction_mode, transaction_amount, debit_credit, status
FROM transactions
ORDER BY transaction_timestamp DESC
LIMIT 50
"""),
]
