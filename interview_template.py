# Canadian personal income tax interview.
#
# Answer each question below, save this file, and run `python3 taxes.py` again.
# Your answers decide which forms, schedules and input lines you will be asked for.

# Which tax year is this return for?
tax_year = 2026

# In which province or territory did you live on December 31 of the tax year?
# Use one of: "AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE",
# "QC", "SK", "YT".
province = None

# What year were you born?
birth_year = None

# Did you have a spouse or common-law partner on December 31?
has_spouse = False

# How many dependants lived with you?
dependants = 0

# Did you have employment income (T4 slips)?
employed = True

# Were you self-employed (business, professional, commission, farming or fishing income)?
self_employed = False

# Did you receive a pension: OAS, CPP/QPP or another pension?
pension_income = False

# Did you receive EI, workers' compensation or social assistance?
government_benefits = False

# Did you pay or receive spousal or child support?
support_payments = False

# Did you pay child care expenses?
child_care_expenses = False

# Did you move for work or school?
moving_expenses = False

# Did you have interest, dividends or other investment income (T5, T3 slips)?
investment_income = False

# Did you sell capital property (shares, funds, real estate other than your home)?
capital_gains = False

# Did you receive rental income?
rental_income = False

# Did you contribute to, or withdraw from, an RRSP, PRPP, SPP or FHSA?
rrsp_fhsa = False

# Did you pay tuition, or have medical expenses or charitable donations to claim?
tuition = False
medical_expenses = False
donations = False

# Do you have any other income or deductions, such as RDSP income, scholarships,
# losses from other years or the northern residents deduction? Setting this to
# True asks for every remaining line.
other_items = False

### Options for this program

# Print lines that are zero and may be left blank?
show_optional_zeros = False

# Print debugging information?
debug = False
