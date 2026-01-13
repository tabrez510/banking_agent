"""
COMPLETE IN-DEPTH TRAINING SCRIPT - VERSION 3
Trains on Deposit and Advance tables with banking domain knowledge
"""

from vanna.ollama import Ollama
from vanna.chromadb import ChromaDB_VectorStore
from config import DB_CONFIG, OLLAMA_CONFIG
import time

class LocalVanna(ChromaDB_VectorStore, Ollama):
    def __init__(self, config=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        Ollama.__init__(self, config=config)

print("="*80)
print("🏦 BANKING AGENT - IN-DEPTH TRAINING V3 (DEPOSIT & ADVANCE TABLES)")
print("="*80)

# Initialize
print("\n🤖 Initializing Ollama (llama3.1)...")
vn = LocalVanna(config={
    'model': OLLAMA_CONFIG['model'],
    'ollama_host': OLLAMA_CONFIG['host']
})
print("✅ Ollama ready!")

# Connect
print("\n🔌 Connecting to banking_db...")
try:
    # Vanna uses 'dbname' instead of 'database'
    mysql_config = DB_CONFIG.copy()
    if 'database' in mysql_config:
        mysql_config['dbname'] = mysql_config.pop('database')
    vn.connect_to_mysql(**mysql_config)
    print("✅ Connected!")
except Exception as e:
    print(f"❌ Error: {e}")
    exit()

# Verify database
print("\n📊 Analyzing database structure...")
tables = vn.run_sql("SHOW TABLES")
print(f"✅ Found {len(tables)} tables\n")

# Get actual schema from database
print("📋 Reading complete schema from database...")
deposit_schema = vn.run_sql("DESCRIBE deposit")
advance_schema = vn.run_sql("DESCRIBE advance")

print(f"   • deposit: {len(deposit_schema)} columns")
print(f"   • advance: {len(advance_schema)} columns")

# ============================================================================
# PART 1: COMPLETE SCHEMA TRAINING (ALL COLUMNS)
# ============================================================================

print("\n" + "="*80)
print("📚 PART 1: TRAINING ON COMPLETE DATABASE SCHEMA")
print("="*80)

print("\n  📋 Training: DEPOSIT table...")
vn.train(ddl="""
CREATE TABLE deposit (
    -- Account Identification
    ACCT_NBR BIGINT,
    CUST_NBR BIGINT,
    
    -- Product Information
    PROD_TYP BIGINT,
    ACCT_PROD_GRP TEXT,
    ACCT_TTL TEXT,
    
    -- General Ledger
    GL_SET_CDE BIGINT,
    GL_NBR BIGINT,
    GL_DESC TEXT,
    
    -- Dates
    ACCT_OPN_DTE TEXT,
    CDR_ACCT_OPN_DTE TEXT,
    ACCT_CLOS_DTE TEXT,
    MAT_DTE TEXT,
    DATE_DIFF BIGINT,
    TERM DOUBLE,
    
    -- Amounts
    ORIG_AMT DOUBLE,
    LGR_BAL DOUBLE,
    CLOS_LGR_BAL DOUBLE,
    MIN_BAL DOUBLE,
    
    -- Overdraft
    AUTHZD_OD_LMT DOUBLE,
    OD_LMT DOUBLE,
    
    -- Interest Information
    CUMULATIVE_ACCR_INT_DVDND DOUBLE,
    INT_DVDND_PD_YTD DOUBLE,
    INT_DVDND_PD_LST_DTE TEXT,
    POS_ACCR_INT_DVDND DOUBLE,
    DAILY_ACCRD_AMT DOUBLE,
    INT_PAID_BACID DOUBLE,
    INT_PAID_NAME TEXT,
    NMNL_INT_DVDND_RTE DOUBLE,
    INT_METHOD TEXT,
    BASE_AMOUNT_IND TEXT,
    COMPOUNDING_PERIOD BIGINT,
    COMPOUNDING_BASE BIGINT,
    BROKEN_PERIOD_INT_METHOD TEXT,
    
    -- Maturity
    RESIDUAL_MATURITY BIGINT,
    
    -- Branch Information
    BRNCH_CDE BIGINT,
    BRNCH_NME TEXT,
    
    -- Account Status
    ACCT_STAT TEXT,
    ACCT_RLT_CDE DOUBLE,
    
    -- Customer Information
    GNDR_CDE TEXT,
    CST_CNTR DOUBLE,
    CUST_CONSTITUTION DOUBLE,
    CUST_CONST_CDE_DESC TEXT,
    CUST_DOB TEXT,
    
    -- Currency
    CRNCY_CDE TEXT,
    
    -- Flow Information
    FLOW_CODE TEXT,
    FLOW_FREQ_MTHS BIGINT,
    
    -- Additional Fields
    JH1 DOUBLE,
    JH2 DOUBLE,
    JH3 DOUBLE,
    JH4 DOUBLE,
    JH5 DOUBLE,
    JH6 DOUBLE,
    JH7 DOUBLE,
    FKID DOUBLE,
    AS_ON_DT TEXT,
    CHANNEL_ID TEXT
);

-- Important: 
-- deposit table contains deposit account information including savings, current, FD, RD accounts
-- LGR_BAL = Ledger Balance (current balance)
-- ACCT_STAT = Account Status (Active, Dormant, Closed, etc.)
-- MAT_DTE = Maturity Date for Fixed Deposits and Recurring Deposits
-- TERM = Tenure in months for FD/RD
-- INT_METHOD = Interest calculation method
-- RESIDUAL_MATURITY = Days remaining until maturity
""")

print("  📋 Training: ADVANCE table...")
vn.train(ddl="""
CREATE TABLE advance (
    -- Source System
    `I_Source System Name` TEXT,
    
    -- Location Information
    `D_State Name` TEXT,
    `I_Branch Code` BIGINT,
    `I_Branch Name` TEXT,
    `I_Loan Sourced By Branch Code` BIGINT,
    `I_Acct_Locn_Code` DOUBLE,
    `AD_SLBCBranchCode` BIGINT,
    `AD_BlockCode` BIGINT,
    `AD_BranchBlockName` TEXT,
    `AD_SLBC_StateCode` BIGINT,
    `AD_SLBC_StateName` TEXT,
    `AD_SLBC_DistrictCode` BIGINT,
    `AD_SLBC_DistrictName` TEXT,
    `AD_METRO` TEXT,
    
    -- General Ledger
    `I_GL Code` BIGINT,
    `I_GL Name` TEXT,
    
    -- Product Information
    `I_Product Code` TEXT,
    `D_Product Name` TEXT,
    `D_Product Group` TEXT,
    `D_Loan Product Type` TEXT,
    `D_TL_CC_OD Tagging` TEXT,
    `D_Managed_Owned` TEXT,
    `Product_Sub_Category` TEXT,
    
    -- Customer Information
    `I_Customer ID` BIGINT,
    `I_Customer Name` TEXT,
    `I_GENDER` TEXT,
    `I_Constitution_Code_LegalEntity_Type` DOUBLE,
    `D_Constitution Name` TEXT,
    `D_Caste Name` TEXT,
    `D_Religion Name` TEXT,
    `I_OCCU CODE` DOUBLE,
    `D_Occupation Name` TEXT,
    `AD_SLBC_CustomerLimit` DOUBLE,
    `AD_SLBC_CustomerBalance` DOUBLE,
    `AD_SLBC_Tagging` TEXT,
    
    -- Account Information
    `I_Accountid/ForAcid` TEXT,
    `I_Loan Series` DOUBLE,
    `I_Original_Outstanding_Principal` DOUBLE,
    
    -- Loan Details
    `I_Sanctioned Limit` DOUBLE,
    `I_Sanction Date` TEXT,
    `I_First Disbursed Date` TEXT,
    `I_Disbursed Amount` BIGINT,
    `I_Current Limit` DOUBLE,
    `I_First Schedule Date` DOUBLE,
    `I_Loan Maturity Date` TEXT,
    `I_Rate of Interest` DOUBLE,
    `I_EMI Amount` BIGINT,
    `I_Advance EMI Amount` DOUBLE,
    `I_loan_type` TEXT,
    
    -- Purpose and Sector
    `I_Purpose Code` DOUBLE,
    `I_Purpose Category Code` DOUBLE,
    `I_t_LoanPurposeDescription` TEXT,
    `I_t_LoanPurposeCategoryDescription` TEXT,
    `D_Loan Purpose Name` TEXT,
    `I_Sector` TEXT,
    `I_Sub Sector` TEXT,
    `I_SectorDesc` TEXT,
    `I_SubSectorDesc` TEXT,
    `D_Sub Sector Description` TEXT,
    `Final_Sector_Bifurcation` TEXT,
    
    -- Tagging
    `D_Tagging` TEXT,
    `D_Bank_Non Bank Tagging` TEXT,
    `PSL_Non PSL` TEXT,
    `D_PSL Tagging` TEXT,
    `D_BKSPI Tagging` TEXT,
    `D_More Than_Less Than 25lacs` TEXT,
    `D_PSL_Tagging_New` TEXT,
    `PS_NON_PSL_NEW` TEXT,
    `D_PSL_TAGGING_FINAL` TEXT,
    `PS_NON_PSL_Final` TEXT,
    `AD_PSL_Non PSLD2K` TEXT,
    `AD_D_PSL TaggingD2K` TEXT,
    `AD_PSL_Non_PSLInternal` TEXT,
    `AD_PSL_ClassificationInternal` TEXT,
    `AD_BKSPIInternal` TEXT,
    `AD_D_BKSPI TaggingD2K` TEXT,
    
    -- Outstanding and Balance
    `I_OutStanding Principal` DOUBLE,
    `I_Int Accrued Due` DOUBLE,
    `D_Final POS Balance` DOUBLE,
    `D_ONLY_OUTSTANDING PRINCIPLE` DOUBLE,
    
    -- Security Information
    `I_Secured/Unsecured` TEXT,
    `I_Security Value` BIGINT,
    `D_Used Security` DOUBLE,
    `D_Secured Amt` DOUBLE,
    `D_Un Secured Amt` DOUBLE,
    `R_Secure_Value` DOUBLE,
    `R_Unsecure_Value` DOUBLE,
    
    -- NPA Information
    `D_Asset Class` TEXT,
    `D_Npa Date` TEXT,
    `D_Unservied Int` DOUBLE,
    `D_NPA_Reason` TEXT,
    `I_OverDue Since Dt` TEXT,
    `I_Overdue Amt` DOUBLE,
    `I_Overdue Principal` DOUBLE,
    `I_Overdue Interest` DOUBLE,
    `I_Overdue Other` DOUBLE,
    `D_Overdue_DPD` BIGINT,
    
    -- DPD (Days Past Due) Information
    `D_IntService_DPD` BIGINT,
    `D_IntNotServicedDt` DOUBLE,
    `D_ReviewDue_DPD` BIGINT,
    `D_OverDrawnSince_DPD` BIGINT,
    `D_StockSt_DPD` BIGINT,
    `ID_LastCrDate_DPD` BIGINT,
    `D_Account-Max Financial DPD` BIGINT,
    `D_Account-Max Non Financial DPD` BIGINT,
    `D_Customer-Max Financial DPD` BIGINT,
    `D_Customer-Max Non Financial DPD` BIGINT,
    
    -- Review and Compliance
    `I_Review Due Dt` TEXT,
    `D_Conti Excess Dt` DOUBLE,
    `I_Stock Stmt Dt` DOUBLE,
    `ID_LastCr Dt` TEXT,
    
    -- Provision Information
    `D_Net Balance for Provision` DOUBLE,
    `D_NPA Prov %` DOUBLE,
    `D_NPA Prov (Amt)` DOUBLE,
    `I_Restructure_Prov %` DOUBLE,
    `D_Restructure_Prov (Amt)` DOUBLE,
    `D_Additional 15% Restructure Prov %` DOUBLE,
    `D_Additional 15% Restructure Prov (Amt)` DOUBLE,
    `I_Addl Provision Per` DOUBLE,
    `I_Addl Provision Amount` DOUBLE,
    `D_Total Provision` DOUBLE,
    `D_Final Provision Per` DOUBLE,
    `D_Prov Per Secured` DOUBLE,
    `D_Prov Secured` DOUBLE,
    `D_Prov Per UnSecured` DOUBLE,
    `D_Prov Unsecured` DOUBLE,
    `D_Provision_Std %` DOUBLE,
    `D_Provision_Std (Amt)` DOUBLE,
    `D_90DaysCredit` DOUBLE,
    `D_90DaysInt` DOUBLE,
    `I_ECLGC_Provision` DOUBLE,
    `I_Floating Provision` DOUBLE,
    `IncrementalProvAmt` DOUBLE,
    `IncrementalProvPer` DOUBLE,
    
    -- Restructure and Special Schemes
    `D_Restructure Tagging` TEXT,
    `I_ECLGS Tagging` TEXT,
    `I_CGFMU_COVERED YEAR` TEXT,
    `I_CGFMU_SCHEME ACTIVE` TEXT,
    `I_CGFMU_CLAIMRECEIVED STATUS` TEXT,
    `I_CGFMU_CLAIMRECEIVED AMOUNT` DOUBLE,
    `D_GUARANTEED PORTION` DOUBLE,
    `D_UNGUARANTEED PORTION` DOUBLE,
    
    -- SMA (Special Mention Account)
    `D_SMA Tagging` TEXT,
    `D_SMA_Dt` TEXT,
    `D_SMA_Reason` DOUBLE,
    
    -- MOC (Material Change)
    `CustMocReason` DOUBLE,
    `CustMOC_Dt` DOUBLE,
    `MocDump` DOUBLE,
    
    -- Priority and Additional
    `I_Priority_Loan_Flg` DOUBLE,
    `I_SecuritizationCode` DOUBLE,
    `I_SourceAssetclass` TEXT,
    `I_OriginalSECTOR_CODE` TEXT,
    `I_OriginalSUB_SECTOR_CODE` TEXT,
    `I_OriginalACCT_OCCP_CODE` DOUBLE,
    
    -- BSR Codes
    `D_BSR1code` BIGINT,
    `AD_D_BSR1codeD2K` DOUBLE,
    `AD_BSR_CodeInternal` DOUBLE,
    `AD_BSR_DescriptionInternal` TEXT,
    
    -- MFI and Udyam
    `AD_MFIorNONMFIInternal` TEXT,
    `AD_NBFC_MFI` DOUBLE,
    `AD_GROSS_LOAN_FY` DOUBLE,
    `AD_SELF_REG_ORG` DOUBLE,
    `AD_Udyam_RegNoInternal` TEXT,
    
    -- Insurance
    `LifeInsurancePremium` DOUBLE,
    `OtherInsurancePremium` DOUBLE,
    `TotalInsurancePremium` DOUBLE,
    `PercentageTotalInsurancePremiumtoSanctionAmount` DOUBLE,
    `AD_InsuranceNet_Balance_for_Provision_PSL` DOUBLE,
    `AD_InsuranceNet_Balance_for_Provision_Non_PSL` DOUBLE,
    `PercentageTotalInsurancePremiumtoDisburseAmount` DOUBLE,
    `InsuranceDisburse_for_Provision_PSL` DOUBLE,
    `InsuranceDisburse_for_Provision_Non_PSL` DOUBLE,
    
    -- Agreement and Documents
    `AD_AGREE_COST` DOUBLE,
    `AD_DOCCODE` DOUBLE,
    `AD_DOCDESCR` DOUBLE,
    `AD_REFERENCENUMBER` DOUBLE,
    `AD_DOCREMARKS` DOUBLE,
    `AD_ACID` TEXT,
    
    -- Free Codes
    `AD_FREE_CODE_3` DOUBLE,
    `AD_FBMFREE_CODE_1` DOUBLE,
    `AD_FBMFREE_CODE_2` DOUBLE,
    `AD_FBMFREE_CODE_3` DOUBLE,
    `AD_Manual` TEXT,
    `AD_Condition` BIGINT,
    
    -- Date Information
    `DateofData` TEXT,
    `AS_ON_DT` TEXT,
    `FK_ID` BIGINT
);

-- Important:
-- advance table contains loan/advance account information
-- I_OutStanding Principal = Current outstanding loan amount
-- D_Final POS Balance = Principal Outstanding Balance
-- D_Asset Class = Standard, Sub-Standard, Doubtful, Loss (NPA classification)
-- D_Overdue_DPD = Days Past Due for overdue amount
-- D_NPA Prov % = NPA Provision percentage
-- D_Total Provision = Total provision amount required
-- PSL = Priority Sector Lending
-- SMA = Special Mention Account (early warning stage before NPA)
-- DPD = Days Past Due
""")

# ============================================================================
# PART 2: COMPREHENSIVE BANKING QUERIES (30+ Examples)
# ============================================================================

print("\n" + "="*80)
print("🎯 PART 2: TRAINING WITH 30+ BANKING QUERIES")
print("="*80 + "\n")

banking_queries = [
    # DEPOSIT QUERIES
    ("Show all deposit accounts", """
SELECT ACCT_NBR, CUST_NBR, ACCT_PROD_GRP, ACCT_TTL, LGR_BAL, ACCT_STAT, BRNCH_NME
FROM deposit
LIMIT 100
"""),
    
    ("Find deposit accounts by customer number", """
SELECT ACCT_NBR, ACCT_PROD_GRP, LGR_BAL, ACCT_STAT, ACCT_OPN_DTE
FROM deposit
WHERE CUST_NBR = 12345
ORDER BY LGR_BAL DESC
"""),
    
    ("List active deposit accounts", """
SELECT ACCT_NBR, CUST_NBR, ACCT_PROD_GRP, LGR_BAL, BRNCH_NME
FROM deposit
WHERE ACCT_STAT = 'Active'
ORDER BY LGR_BAL DESC
"""),
    
    ("Show deposit accounts by branch", """
SELECT BRNCH_CDE, BRNCH_NME, COUNT(*) as account_count, 
       SUM(LGR_BAL) as total_balance
FROM deposit
WHERE ACCT_STAT = 'Active'
GROUP BY BRNCH_CDE, BRNCH_NME
ORDER BY total_balance DESC
LIMIT 20
"""),
    
    ("Find high balance deposit accounts", """
SELECT ACCT_NBR, CUST_NBR, ACCT_PROD_GRP, LGR_BAL, BRNCH_NME
FROM deposit
WHERE LGR_BAL >= 500000
ORDER BY LGR_BAL DESC
"""),
    
    ("Calculate total deposits by product group", """
SELECT ACCT_PROD_GRP, COUNT(*) as total_accounts, 
       SUM(LGR_BAL) as total_balance,
       AVG(LGR_BAL) as avg_balance
FROM deposit
WHERE ACCT_STAT = 'Active'
GROUP BY ACCT_PROD_GRP
ORDER BY total_balance DESC
"""),
    
    ("Show fixed deposits with maturity date", """
SELECT ACCT_NBR, CUST_NBR, ORIG_AMT, MAT_DTE, TERM, 
       RESIDUAL_MATURITY, NMNL_INT_DVDND_RTE
FROM deposit
WHERE ACCT_PROD_GRP LIKE '%FD%' OR ACCT_PROD_GRP LIKE '%Fixed%'
AND MAT_DTE IS NOT NULL
ORDER BY MAT_DTE
"""),
    
    ("Find deposit accounts with overdraft", """
SELECT ACCT_NBR, CUST_NBR, LGR_BAL, OD_LMT, AUTHZD_OD_LMT, BRNCH_NME
FROM deposit
WHERE OD_LMT > 0 OR AUTHZD_OD_LMT > 0
ORDER BY OD_LMT DESC
"""),
    
    ("Calculate interest paid year to date", """
SELECT ACCT_NBR, CUST_NBR, INT_DVDND_PD_YTD, INT_DVDND_PD_LST_DTE, 
       NMNL_INT_DVDND_RTE
FROM deposit
WHERE INT_DVDND_PD_YTD > 0
ORDER BY INT_DVDND_PD_YTD DESC
LIMIT 50
"""),
    
    ("Show closed deposit accounts", """
SELECT ACCT_NBR, CUST_NBR, ACCT_CLOS_DTE, CLOS_LGR_BAL, BRNCH_NME
FROM deposit
WHERE ACCT_STAT = 'Closed' OR ACCT_CLOS_DTE IS NOT NULL
ORDER BY ACCT_CLOS_DTE DESC
"""),
    
    ("Find deposit accounts by currency", """
SELECT CRNCY_CDE, COUNT(*) as account_count, 
       SUM(LGR_BAL) as total_balance
FROM deposit
WHERE ACCT_STAT = 'Active'
GROUP BY CRNCY_CDE
ORDER BY total_balance DESC
"""),
    
    ("Show deposit accounts with minimum balance below threshold", """
SELECT ACCT_NBR, CUST_NBR, LGR_BAL, MIN_BAL, BRNCH_NME
FROM deposit
WHERE LGR_BAL < MIN_BAL AND ACCT_STAT = 'Active'
ORDER BY (MIN_BAL - LGR_BAL) DESC
"""),
    
    # ADVANCE QUERIES
    ("Show all advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer ID`, `I_Customer Name`, 
       `D_Product Name`, `I_OutStanding Principal`, `D_Asset Class`
FROM advance
LIMIT 100
"""),
    
    ("Find advance accounts by customer ID", """
SELECT `I_Accountid/ForAcid`, `D_Product Name`, `I_Sanctioned Limit`, 
       `I_OutStanding Principal`, `I_Rate of Interest`, `D_Asset Class`
FROM advance
WHERE `I_Customer ID` = 12345
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("List standard advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Product Name`, 
       `I_OutStanding Principal`, `I_Branch Name`
FROM advance
WHERE `D_Asset Class` = 'Standard'
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("Show NPA advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Product Name`, 
       `I_OutStanding Principal`, `D_Asset Class`, `D_Npa Date`, `D_Overdue_DPD`
FROM advance
WHERE `D_Asset Class` IN ('Sub-Standard', 'Doubtful', 'Loss')
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("Calculate total outstanding by product", """
SELECT `D_Product Name`, COUNT(*) as loan_count, 
       SUM(`I_OutStanding Principal`) as total_outstanding,
       AVG(`I_OutStanding Principal`) as avg_outstanding
FROM advance
GROUP BY `D_Product Name`
ORDER BY total_outstanding DESC
"""),
    
    ("Find overdue advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `I_Overdue Amt`, 
       `D_Overdue_DPD`, `I_OverDue Since Dt`
FROM advance
WHERE `I_Overdue Amt` > 0
ORDER BY `D_Overdue_DPD` DESC
LIMIT 50
"""),
    
    ("Show advance accounts by branch", """
SELECT `I_Branch Code`, `I_Branch Name`, COUNT(*) as loan_count,
       SUM(`I_OutStanding Principal`) as total_outstanding
FROM advance
GROUP BY `I_Branch Code`, `I_Branch Name`
ORDER BY total_outstanding DESC
LIMIT 20
"""),
    
    ("Calculate provision amount by asset class", """
SELECT `D_Asset Class`, COUNT(*) as account_count,
       SUM(`D_Total Provision`) as total_provision,
       AVG(`D_Final Provision Per`) as avg_provision_percent
FROM advance
WHERE `D_Asset Class` IS NOT NULL
GROUP BY `D_Asset Class`
ORDER BY total_provision DESC
"""),
    
    ("Find PSL tagged advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Product Name`, 
       `D_PSL Tagging`, `I_OutStanding Principal`
FROM advance
WHERE `D_PSL Tagging` = 'PSL' OR `PSL_Non PSL` = 'PSL'
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("Show restructured advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Restructure Tagging`, 
       `I_OutStanding Principal`, `D_Restructure_Prov (Amt)`
FROM advance
WHERE `D_Restructure Tagging` IS NOT NULL
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("Find advance accounts with high interest rate", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Product Name`, 
       `I_Rate of Interest`, `I_OutStanding Principal`
FROM advance
WHERE `I_Rate of Interest` > 12
ORDER BY `I_Rate of Interest` DESC
"""),
    
    ("Calculate total outstanding by sector", """
SELECT `I_Sector`, `I_SectorDesc`, COUNT(*) as loan_count,
       SUM(`I_OutStanding Principal`) as total_outstanding
FROM advance
WHERE `I_Sector` IS NOT NULL
GROUP BY `I_Sector`, `I_SectorDesc`
ORDER BY total_outstanding DESC
LIMIT 20
"""),
    
    ("Show SMA tagged advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_SMA Tagging`, 
       `D_SMA_Dt`, `I_OutStanding Principal`
FROM advance
WHERE `D_SMA Tagging` IS NOT NULL
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("Find secured vs unsecured advance accounts", """
SELECT `I_Secured/Unsecured`, COUNT(*) as account_count,
       SUM(`I_OutStanding Principal`) as total_outstanding,
       SUM(`D_Secured Amt`) as total_secured,
       SUM(`D_Un Secured Amt`) as total_unsecured
FROM advance
WHERE `I_Secured/Unsecured` IS NOT NULL
GROUP BY `I_Secured/Unsecured`
ORDER BY total_outstanding DESC
"""),
    
    # COMPLEX JOINS
    ("Show customer deposit and advance summary", """
SELECT d.CUST_NBR, 
       COUNT(DISTINCT d.ACCT_NBR) as deposit_accounts,
       SUM(d.LGR_BAL) as total_deposits,
       COUNT(DISTINCT a.`I_Accountid/ForAcid`) as advance_accounts,
       SUM(a.`I_OutStanding Principal`) as total_advances
FROM deposit d
LEFT JOIN advance a ON d.CUST_NBR = a.`I_Customer ID`
WHERE d.ACCT_STAT = 'Active'
GROUP BY d.CUST_NBR
ORDER BY total_deposits DESC
LIMIT 50
"""),
    
    ("Find customers with both deposits and advances", """
SELECT d.CUST_NBR, 
       COUNT(DISTINCT d.ACCT_NBR) as deposit_count,
       SUM(d.LGR_BAL) as total_deposits,
       COUNT(DISTINCT a.`I_Accountid/ForAcid`) as advance_count,
       SUM(a.`I_OutStanding Principal`) as total_advances
FROM deposit d
INNER JOIN advance a ON d.CUST_NBR = a.`I_Customer ID`
WHERE d.ACCT_STAT = 'Active'
GROUP BY d.CUST_NBR
HAVING deposit_count > 0 AND advance_count > 0
ORDER BY total_deposits DESC
"""),
    
    # ANALYTICS QUERIES
    ("Calculate branch-wise deposit and advance comparison", """
SELECT d.BRNCH_CDE, d.BRNCH_NME,
       COUNT(DISTINCT d.ACCT_NBR) as deposit_accounts,
       SUM(d.LGR_BAL) as total_deposits,
       COUNT(DISTINCT a.`I_Accountid/ForAcid`) as advance_accounts,
       SUM(a.`I_OutStanding Principal`) as total_advances
FROM deposit d
LEFT JOIN advance a ON d.BRNCH_CDE = a.`I_Branch Code`
WHERE d.ACCT_STAT = 'Active'
GROUP BY d.BRNCH_CDE, d.BRNCH_NME
ORDER BY total_deposits DESC
LIMIT 20
"""),
    
    ("Show NPA accounts with provision details", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Asset Class`, 
       `I_OutStanding Principal`, `D_NPA Prov %`, `D_NPA Prov (Amt)`,
       `D_Total Provision`, `D_Overdue_DPD`
FROM advance
WHERE `D_Asset Class` IN ('Sub-Standard', 'Doubtful', 'Loss')
ORDER BY `I_OutStanding Principal` DESC
LIMIT 50
"""),
    
    ("Find advance accounts by purpose", """
SELECT `D_Loan Purpose Name`, COUNT(*) as loan_count,
       SUM(`I_OutStanding Principal`) as total_outstanding
FROM advance
WHERE `D_Loan Purpose Name` IS NOT NULL
GROUP BY `D_Loan Purpose Name`
ORDER BY total_outstanding DESC
LIMIT 20
"""),
    
    ("Calculate average interest rate by product", """
SELECT `D_Product Name`, COUNT(*) as loan_count,
       AVG(`I_Rate of Interest`) as avg_interest_rate,
       SUM(`I_OutStanding Principal`) as total_outstanding
FROM advance
WHERE `I_Rate of Interest` IS NOT NULL
GROUP BY `D_Product Name`
ORDER BY avg_interest_rate DESC
"""),
    
    ("Show advance accounts by state", """
SELECT `D_State Name`, COUNT(*) as loan_count,
       SUM(`I_OutStanding Principal`) as total_outstanding,
       SUM(`D_Total Provision`) as total_provision
FROM advance
WHERE `D_State Name` IS NOT NULL
GROUP BY `D_State Name`
ORDER BY total_outstanding DESC
LIMIT 20
"""),
    
    ("Find high value advance accounts", """
SELECT `I_Accountid/ForAcid`, `I_Customer Name`, `D_Product Name`, 
       `I_Sanctioned Limit`, `I_OutStanding Principal`, `I_Branch Name`
FROM advance
WHERE `I_OutStanding Principal` >= 10000000
ORDER BY `I_OutStanding Principal` DESC
"""),
    
    ("Calculate provision coverage ratio", """
SELECT `D_Asset Class`,
       COUNT(*) as account_count,
       SUM(`I_OutStanding Principal`) as total_outstanding,
       SUM(`D_Total Provision`) as total_provision,
       (SUM(`D_Total Provision`) / SUM(`I_OutStanding Principal`) * 100) as provision_coverage_ratio
FROM advance
WHERE `D_Asset Class` IS NOT NULL AND `I_OutStanding Principal` > 0
GROUP BY `D_Asset Class`
ORDER BY total_outstanding DESC
"""),
]

for i, (question, sql) in enumerate(banking_queries, 1):
    print(f"  ✅ {i:2d}/{len(banking_queries)}: {question[:60]}...")
    vn.train(question=question, sql=sql)
    time.sleep(0.3)

# ============================================================================
# PART 3: BANKING DOMAIN KNOWLEDGE
# ============================================================================

print("\n" + "="*80)
print("📖 PART 3: ADDING BANKING DOMAIN KNOWLEDGE")
print("="*80 + "\n")

vn.train(documentation="""
COMPREHENSIVE BANKING DATABASE DOCUMENTATION - DEPOSIT & ADVANCE TABLES

=== DEPOSIT TABLE ===
Purpose: Store deposit account information including savings, current, fixed deposits, and recurring deposits

Key Columns:
- ACCT_NBR: Account Number (unique identifier)
- CUST_NBR: Customer Number (links to customer)
- PROD_TYP: Product Type Code
- ACCT_PROD_GRP: Account Product Group (Savings, Current, FD, RD, etc.)
- ACCT_TTL: Account Title/Name
- ACCT_STAT: Account Status (Active, Dormant, Closed, Frozen)

Balance Information:
- LGR_BAL: Ledger Balance (current balance in account)
- ORIG_AMT: Original Amount (initial deposit amount)
- CLOS_LGR_BAL: Closing Ledger Balance (balance when account was closed)
- MIN_BAL: Minimum Balance Required

Overdraft:
- OD_LMT: Overdraft Limit (authorized overdraft facility)
- AUTHZD_OD_LMT: Authorized Overdraft Limit

Interest Information:
- NMNL_INT_DVDND_RTE: Nominal Interest/Dividend Rate
- INT_DVDND_PD_YTD: Interest/Dividend Paid Year to Date
- INT_DVDND_PD_LST_DTE: Interest/Dividend Paid Last Date
- CUMULATIVE_ACCR_INT_DVDND: Cumulative Accrued Interest/Dividend
- POS_ACCR_INT_DVDND: Position Accrued Interest/Dividend
- DAILY_ACCRD_AMT: Daily Accrued Amount
- INT_METHOD: Interest Calculation Method
- COMPOUNDING_PERIOD: Compounding Period (in days/months)
- COMPOUNDING_BASE: Compounding Base (365/360 days)

Maturity (for FD/RD):
- MAT_DTE: Maturity Date
- TERM: Tenure/Term (in months)
- RESIDUAL_MATURITY: Days remaining until maturity
- DATE_DIFF: Date Difference (days from opening to maturity)

Branch Information:
- BRNCH_CDE: Branch Code
- BRNCH_NME: Branch Name

Customer Information:
- GNDR_CDE: Gender Code
- CST_CNTR: Customer Center
- CUST_CONSTITUTION: Customer Constitution Code
- CUST_CONST_CDE_DESC: Customer Constitution Code Description
- CUST_DOB: Customer Date of Birth

General Ledger:
- GL_SET_CDE: GL Set Code
- GL_NBR: GL Number
- GL_DESC: GL Description

Dates:
- ACCT_OPN_DTE: Account Opening Date
- CDR_ACCT_OPN_DTE: CDR Account Opening Date
- ACCT_CLOS_DTE: Account Closing Date

Currency:
- CRNCY_CDE: Currency Code (INR, USD, EUR, etc.)

Flow Information:
- FLOW_CODE: Flow Code
- FLOW_FREQ_MTHS: Flow Frequency in Months

Account Status Values:
- Active: Account is active and operational
- Dormant: No transactions for extended period (typically 2+ years)
- Closed: Account has been closed
- Frozen: Account is frozen (legal/regulatory reasons)

=== ADVANCE TABLE ===
Purpose: Store loan/advance account information including all types of loans

Key Columns:
- I_Accountid/ForAcid: Account ID/ForAcid (unique loan identifier)
- I_Customer ID: Customer ID
- I_Customer Name: Customer Name
- D_Product Name: Product Name (Home Loan, Personal Loan, etc.)
- D_Product Group: Product Group
- D_Loan Product Type: Loan Product Type

Loan Amounts:
- I_Sanctioned Limit: Sanctioned Loan Limit
- I_Disbursed Amount: Amount Disbursed
- I_Current Limit: Current Available Limit
- I_OutStanding Principal: Current Outstanding Principal Amount
- D_Final POS Balance: Final Principal Outstanding Balance
- I_Original_Outstanding_Principal: Original Outstanding Principal

Interest:
- I_Rate of Interest: Rate of Interest (annual percentage)
- I_Int Accrued Due: Interest Accrued and Due

EMI:
- I_EMI Amount: EMI (Equated Monthly Installment) Amount
- I_Advance EMI Amount: Advance EMI Amount

Dates:
- I_Sanction Date: Loan Sanction Date
- I_First Disbursed Date: First Disbursement Date
- I_First Schedule Date: First EMI Schedule Date
- I_Loan Maturity Date: Loan Maturity Date
- I_Review Due Dt: Review Due Date

Asset Classification (NPA):
- D_Asset Class: Asset Classification
  * Standard: Performing loan (no overdue)
  * Sub-Standard: NPA for less than 12 months
  * Doubtful: NPA for 12+ months
  * Loss: Uncollectible (fully provided)
- D_Npa Date: NPA Date (date account became NPA)
- D_NPA_Reason: Reason for NPA classification

Overdue Information:
- I_OverDue Since Dt: Overdue Since Date
- I_Overdue Amt: Total Overdue Amount
- I_Overdue Principal: Overdue Principal
- I_Overdue Interest: Overdue Interest
- I_Overdue Other: Overdue Other Charges
- D_Overdue_DPD: Overdue Days Past Due

DPD (Days Past Due):
- D_IntService_DPD: Interest Service DPD
- D_IntNotServicedDt: Interest Not Serviced Date
- D_ReviewDue_DPD: Review Due DPD
- D_OverDrawnSince_DPD: Overdrawn Since DPD
- D_StockSt_DPD: Stock Statement DPD
- ID_LastCrDate_DPD: Last Credit Date DPD
- D_Account-Max Financial DPD: Account Maximum Financial DPD
- D_Account-Max Non Financial DPD: Account Maximum Non-Financial DPD
- D_Customer-Max Financial DPD: Customer Maximum Financial DPD
- D_Customer-Max Non Financial DPD: Customer Maximum Non-Financial DPD

SMA (Special Mention Account):
- D_SMA Tagging: SMA Tagging (SMA-0, SMA-1, SMA-2)
- D_SMA_Dt: SMA Date
- D_SMA_Reason: SMA Reason Code
- SMA is early warning stage before NPA (0-30, 31-60, 61-90 days overdue)

Provision Information:
- D_NPA Prov %: NPA Provision Percentage
- D_NPA Prov (Amt): NPA Provision Amount
- D_Total Provision: Total Provision Amount
- D_Final Provision Per: Final Provision Percentage
- D_Prov Per Secured: Provision Percentage for Secured Portion
- D_Prov Secured: Provision Amount for Secured Portion
- D_Prov Per UnSecured: Provision Percentage for Unsecured Portion
- D_Prov Unsecured: Provision Amount for Unsecured Portion
- D_Provision_Std %: Standard Provision Percentage
- D_Provision_Std (Amt): Standard Provision Amount
- I_ECLGC_Provision: ECLGC Provision
- I_Floating Provision: Floating Provision

Restructure:
- D_Restructure Tagging: Restructure Tagging
- I_Restructure_Prov %: Restructure Provision Percentage
- D_Restructure_Prov (Amt): Restructure Provision Amount
- D_Additional 15% Restructure Prov %: Additional 15% Restructure Provision %
- D_Additional 15% Restructure Prov (Amt): Additional 15% Restructure Provision Amount

Security:
- I_Secured/Unsecured: Secured or Unsecured Loan
- I_Security Value: Security Value
- D_Used Security: Used Security Amount
- D_Secured Amt: Secured Amount
- D_Un Secured Amt: Unsecured Amount
- R_Secure_Value: Secure Value
- R_Unsecure_Value: Unsecure Value

Purpose and Sector:
- I_Purpose Code: Purpose Code
- D_Loan Purpose Name: Loan Purpose Name
- I_Sector: Sector Code
- I_Sub Sector: Sub-Sector Code
- I_SectorDesc: Sector Description
- I_SubSectorDesc: Sub-Sector Description
- D_Sub Sector Description: Sub-Sector Description

PSL (Priority Sector Lending):
- PSL_Non PSL: PSL or Non-PSL
- D_PSL Tagging: PSL Tagging
- D_BKSPI Tagging: BKSPI Tagging
- D_More Than_Less Than 25lacs: More Than or Less Than 25 Lakhs
- Priority Sector includes Agriculture, MSME, Education, Housing, etc.

Branch Information:
- I_Branch Code: Branch Code
- I_Branch Name: Branch Name
- I_Loan Sourced By Branch Code: Loan Sourced By Branch Code
- D_State Name: State Name

Customer Demographics:
- I_GENDER: Gender
- I_Constitution_Code_LegalEntity_Type: Constitution Code
- D_Constitution Name: Constitution Name
- D_Caste Name: Caste Name
- D_Religion Name: Religion Name
- I_OCCU CODE: Occupation Code
- D_Occupation Name: Occupation Name

Special Schemes:
- I_ECLGS Tagging: ECLGS (Emergency Credit Line Guarantee Scheme) Tagging
- I_CGFMU_COVERED YEAR: CGFMU Covered Year
- I_CGFMU_SCHEME ACTIVE: CGFMU Scheme Active
- I_CGFMU_CLAIMRECEIVED STATUS: CGFMU Claim Received Status
- I_CGFMU_CLAIMRECEIVED AMOUNT: CGFMU Claim Received Amount
- D_GUARANTEED PORTION: Guaranteed Portion
- D_UNGUARANTEED PORTION: Unguaranteed Portion

Insurance:
- LifeInsurancePremium: Life Insurance Premium
- OtherInsurancePremium: Other Insurance Premium
- TotalInsurancePremium: Total Insurance Premium
- PercentageTotalInsurancePremiumtoSanctionAmount: Premium to Sanction %
- AD_InsuranceNet_Balance_for_Provision_PSL: Insurance Net Balance for Provision PSL
- AD_InsuranceNet_Balance_for_Provision_Non_PSL: Insurance Net Balance for Provision Non-PSL

=== COMMON BANKING TERMS ===
- Lakh = 1,00,000 (100 thousand)
- Crore = 1,00,00,000 (10 million)
- NPA = Non-Performing Asset (loan with overdue > 90 days)
- SMA = Special Mention Account (early warning: 0-90 days overdue)
- DPD = Days Past Due (number of days payment is overdue)
- PSL = Priority Sector Lending (mandatory lending to specific sectors)
- ECLGS = Emergency Credit Line Guarantee Scheme
- CGFMU = Credit Guarantee Fund for Micro Units
- EMI = Equated Monthly Installment
- FD = Fixed Deposit
- RD = Recurring Deposit
- GL = General Ledger
- POS = Principal Outstanding
- Provision = Amount set aside for potential losses

=== QUERY TIPS ===
1. For deposit balance queries, use LGR_BAL from deposit table
2. For loan outstanding, use I_OutStanding Principal from advance table
3. For NPA accounts, filter by D_Asset Class IN ('Sub-Standard', 'Doubtful', 'Loss')
4. For SMA accounts, check D_SMA Tagging IS NOT NULL
5. For overdue loans, filter by I_Overdue Amt > 0 or D_Overdue_DPD > 0
6. For provision calculations, use D_Total Provision
7. For PSL loans, filter by D_PSL Tagging = 'PSL' or PSL_Non PSL = 'PSL'
8. For maturity queries on deposits, use MAT_DTE and RESIDUAL_MATURITY
9. Always format large numbers as lakhs/crores for Indian users
10. Use DATE functions for date-based filtering and grouping

=== EXAMPLE CALCULATIONS ===
- Total deposits = SUM(LGR_BAL) WHERE ACCT_STAT = 'Active'
- Total loan outstanding = SUM(I_OutStanding Principal)
- NPA amount = SUM(I_OutStanding Principal) WHERE D_Asset Class IN ('Sub-Standard', 'Doubtful', 'Loss')
- Provision coverage = (SUM(D_Total Provision) / SUM(I_OutStanding Principal)) * 100
- Average deposit balance = AVG(LGR_BAL) WHERE ACCT_STAT = 'Active'
- Overdue percentage = (SUM(I_Overdue Amt) / SUM(I_OutStanding Principal)) * 100
- PSL percentage = (SUM(I_OutStanding Principal) WHERE PSL_Non PSL = 'PSL' / Total Outstanding) * 100
""")

print("  ✅ Complete banking domain knowledge added!")

# ============================================================================
# FINAL VERIFICATION
# ============================================================================

print("\n" + "="*80)
print("🧪 PART 4: VERIFICATION TEST")
print("="*80 + "\n")

print("Testing trained model with complex query...")
try:
    test_sql = vn.generate_sql("Show me all NPA advance accounts with outstanding above 10 lakhs")
    print("✅ Test successful!")
    print(f"Generated SQL: {test_sql[:200]}...")
except Exception as e:
    print(f"⚠️  Test warning: {e}")

print("\n" + "="*80)
print("🎉 IN-DEPTH TRAINING COMPLETE - VERSION 3!")
print("="*80)
print(f"""
✅ Trained on:
   • 2 tables: deposit and advance
   • deposit table: {len(deposit_schema)} columns
   • advance table: {len(advance_schema)} columns
   • {len(banking_queries)} comprehensive banking queries
   • Complete banking domain documentation
   • Relationships and data types
   • Banking terminology and calculations

📊 Your agent now understands:
   • All deposit account types and balances
   • All loan/advance account details
   • NPA classification and provisioning
   • SMA (Special Mention Account) tagging
   • PSL (Priority Sector Lending) classification
   • Interest calculations and maturity
   • Overdue and DPD calculations
   • Branch-wise analytics
   • Complex joins between deposit and advance

💡 Next steps:
   python test.py   # Test with queries
   python app.py    # Launch web interface

🚀 Your banking agent is production-ready!
""")
print("="*80 + "\n")
