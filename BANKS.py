
import streamlit as st
import pandas as pd
import csv
import io
import os
import numpy as np
import re


# Ensure the 'temp' directory exists
if not os.path.exists("temp"):
    os.makedirs("temp")

# Initialize the file list and master file variable
file_list = []  # Will store text files
df_masterfile = None  # Will hold the master Excel file data



def process_standard_bank_files(file_list, df_masterfile):
    for file in file_list:
        try:
            # Read the text file with all 8 columns
            df = pd.read_csv(file, header=None)

            # Drop unnecessary columns (0, 2, 4, 6, 7)
            df.drop(columns=[0, 2, 4, 6, 7], inplace=True)

            # Rename remaining columns to 'DATE', 'AMOUNT', 'DESCRIPTION'
            df.columns = ['DATE', 'AMOUNT', 'DESCRIPTION']
            df['DESCRIPTION'] = df['DESCRIPTION'].str.strip()  # Remove leading/trailing spaces

            # Add an auxiliary column for the original index
            df['original_index'] = df.index

            #remove faulty first 7 chars
            df['First_Seven_Chars'] = df['DESCRIPTION'].str[:6]

            # Remove the first 6 characters from the original column
            df['DESCRIPTION'] = df['DESCRIPTION'].str[6:]

            def get_matching_code(line):
                line = str(line).strip()  # Ensure it's a string and remove any surrounding spaces

                # Pattern 13: 'DIV' followed by one or two numbers (anywhere in line, but not part of another word)
                match13 = re.search(r'\bDIV(\d{1,2})\b', line)
                if match13:
                    code = match13.group(1)  # Extract only the number part
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern13'

                # Pattern 6: 2 numbers, 3 letters, 4 numbers (start of line)
                match6 = re.search(r'^\d{2}[A-Z]{3}\d{4}\b', line)
                if match6:
                    code = match6.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern6'

                # Pattern 2: 2 numbers, 4 letters, 3 numbers (start of line)
                match2 = re.search(r'^\d{2}[A-Z]{4}\d{3}\b', line)
                if match2:
                    code = match2.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern2'

                # Pattern 1: 2 numbers, 3 letters, 3 numbers (start of line)
                match1 = re.search(r'^\d{2}[A-Z]{3}\d{3}\b', line)
                if match1:
                    code = match1.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern1'

                # Pattern 7: 3 letters, 4 numbers (start of line)
                match7 = re.search(r'^[A-Z]{3}\d{4}\b', line)
                if match7:
                    code = match7.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern7'

                # Pattern 8: 3 letters, 3 numbers (start of line)
                match8 = re.search(r'^[A-Z]{3}\d{3}\b', line)
                if match8:
                    code = match8.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern8'

                # Pattern 3: 1 number, 2 letters, 3 numbers (start of line)
                match3 = re.search(r'^\d[A-Z]{2}\d{3}\b', line)
                if match3:
                    code = match3.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern3'

                # Pattern 4: 1 number, 3 letters, 3 numbers (start of line)
                match4 = re.search(r'^\d[A-Z]{3}\d{3}\b', line)
                if match4:
                    code = match4.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern4'

                # Pattern 5: 2 letters, 4 numbers (start of line)
                match5 = re.search(r'^[A-Z]{2}\d{4}\b', line)
                if match5:
                    code = match5.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern5'

                # Pattern 9: 1 number, 4 letters, 2 numbers (start of line)
                match9 = re.search(r'^\d[A-Z]{4}\d{2}\b', line)
                if match9:
                    code = match9.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern9'

                # Pattern 10: 1 number, 4 letters (start of line)
                match10 = re.search(r'^\d[A-Z]{4}\b', line)
                if match10:
                    code = match10.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern10'

                # Pattern 11: 4 letters, 2 numbers (start of line)
                match11 = re.search(r'^[A-Z]{4}\d{2}\b', line)
                if match11:
                    code = match11.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern11'

                # Pattern 14: 4 letters, 4 numbers (start of line)
                match14 = re.search(r'^\d[A-Z]{4}\d{4}\b', line)
                if match14:
                    code = match14.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern14'

                # Pattern 12: 3 letters, 3 numbers (start of line)
                match12 = re.search(r'^[A-Z]{3}\d{3}\b', line)
                if match12:
                    code = match12.group(0)
                    if code + ':' in line:  # Check if code is followed by ':'
                        return None, None
                    return code, 'pattern12'

                return None, None

            # Apply regex and extract matching codes
            df['CODE'], df['PATTERN'] = zip(*df['DESCRIPTION'].apply(get_matching_code))

            #ADD back extracted letters
            df['DESCRIPTION'] = df['First_Seven_Chars'] + df['DESCRIPTION']

            # Split rows based on whether a code was matched
            df_with_codes = df[df['CODE'].notnull()].copy()
            df_without_codes = df[df['CODE'].isnull()].copy()

            # Process columns for df_with_codes
            df_with_codes = pd.merge(
                df_with_codes,
                df_masterfile[['CODE1', 'DESCRIPTION']],
                left_on='CODE',
                right_on='CODE1',
                how='left'
            )

            # Access the correct 'DESCRIPTION_x' column from df_with_codes
            df_with_codes['DESCRIPTION_CODE'] = df_with_codes['DESCRIPTION_y'].fillna('') + ' ' + df_with_codes[
                'CODE'].fillna('')
            df_with_codes.drop(columns=['DESCRIPTION_x', 'DESCRIPTION_y'], inplace=True)

            # Handle rows without codes
            df_without_codes['DESCRIPTION_CODE'] = df_without_codes['DESCRIPTION'].fillna('')
            df_without_codes['CODE1'] = None

            # Ensure numeric amount
            df_with_codes['AMOUNT'] = pd.to_numeric(df_with_codes['AMOUNT'], errors='coerce').fillna(0)
            df_without_codes['AMOUNT'] = pd.to_numeric(df_without_codes['AMOUNT'], errors='coerce').fillna(0)

            # Date formatting function
            def format_date(date):
                try:
                    return pd.to_datetime(date, format='%Y%m%d').strftime('%d/%m/%Y')
                except Exception:
                    return date

            df_with_codes['DATE'] = df_with_codes['DATE'].apply(format_date)
            df_without_codes['DATE'] = df_without_codes['DATE'].apply(format_date)

            # Process amounts
            for df_part in [df_with_codes, df_without_codes]:
                df_part['CREDIT'] = np.where(df_part['AMOUNT'] > 0, df_part['AMOUNT'], 0)
                df_part['DEBIT'] = np.where(df_part['AMOUNT'] < 0, -df_part['AMOUNT'], 0)
                df_part.drop('AMOUNT', axis=1, inplace=True)

            # Final ordering
            final_order = ['DATE', 'DESCRIPTION_CODE', 'CODE1', 'DEBIT', 'CREDIT', 'original_index']
            df_with_codes = df_with_codes[final_order]
            df_without_codes = df_without_codes[final_order]

            # Concatenate and return
            df_combined = pd.concat([df_without_codes, df_with_codes]).sort_values(by='original_index').reset_index(
                drop=True)
            df_combined.drop('original_index', axis=1, inplace=True)

            output_path = os.path.join("temp", "final_output_standard.xlsx")
            df_combined.to_excel(output_path, index=False)

            with open(output_path, "rb") as file:
                st.download_button(
                    label="Download Standard Bank Processed File",
                    data=file,
                    file_name="final_output_standard.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

        except Exception as e:
            st.error(f"Failed to save the file: {e}")

    st.write("Standard Bank files have been processed successfully.")
    file_list.clear()
# Define your file processing function for ABSA Bank
def process_absa_bank_files(file_list, df_masterfile):
    #declare removable strings
    remove_list = ['ACB DEBIT:EXTERNALSL-DEBITS', 'ACB DEBIT:EXTERNAL', 'DEBIT TRANSFER', 'ACB CREDIT']
    debit_pattern = r'^DEBIT TRANSFER\d{6}'

    for file in file_list:
        try:
            df_absa = pd.read_csv(file, header=None)

            # Expected column indices
            expected_columns = [2, 4, 5, 6]

            # Ensure the DataFrame has enough columns
            if df_absa.shape[1] < max(expected_columns) + 1:
                raise ValueError(
                    f"File does not have enough columns. Expected at least {max(expected_columns) + 1} columns.")

            # Select only the relevant columns
            df_absa = df_absa.iloc[:, expected_columns]

            # Rename columns
            df_absa.columns = ['DATE', 'DESCRIPTION', 'CODE', 'AMOUNT']
            df_absa['original_index'] = df_absa.index

            #remove debit_transfer followed by numbers first
            def remove_debit_transfer(line):
                return re.sub(debit_pattern, '', line).strip()  # Removes the match and strips extra spaces

            df_absa['DESCRIPTION'] = df_absa['DESCRIPTION'].apply(remove_debit_transfer)

            #remove unnecessary description
            def remove_starting_strings(line, remove_list):
                for string in remove_list:
                    if line.startswith(string):
                        return line[len(string):].lstrip()  # Remove string and leading spaces
                return line
            # Apply the function to the column
            df_absa['DESCRIPTION'] = df_absa['DESCRIPTION'].apply(lambda x: remove_starting_strings(x, remove_list))

            #find codes
            def get_matching_code(line):
                line = str(line).strip()  # Ensure it's a string and remove any surrounding spaces

                # Pattern 12: 'DIV' followed by one or two numbers (anywhere in line, but not part of another word)
                match13 = re.search(r'\bDIV(\d{1,2})\b', line)
                if match13:
                    code = match13.group(1)  # Extract only the number part
                    return code
                # Pattern 6: 2 numbers, 3 letters, 4 numbers (anywhere in line, but not part of another word)
                match6 = re.search(r'(?<!\w)\d{2}[A-Z]{3}\d{4}(?!\w)', line)
                if match6:
                    code = match6.group(0)
                    return code

                # Pattern 2: 2 numbers, 4 letters, 3 numbers (anywhere in line, but not part of another word)
                match2 = re.search(r'(?<!\w)\d{2}[A-Z]{4}\d{3}(?!\w)', line)
                if match2:
                    code = match2.group(0)
                    return code

                # Pattern 1: 2 numbers, 3 letters, 3 numbers (anywhere in line, but not part of another word)
                match1 = re.search(r'(?<!\w)\d{2}[A-Z]{3}\d{3}(?!\w)', line)
                if match1:
                    code = match1.group(0)
                    return code

                # Pattern 7: 3 letters, 4 numbers (anywhere in line, but not part of another word)
                match7 = re.search(r'(?<!\w)[A-Z]{3}\d{4}(?!\w)', line)
                if match7:
                    code = match7.group(0)
                    return code

                # Pattern 8: 3 letters, 3 numbers (anywhere in line, but not part of another word)
                match8 = re.search(r'(?<!\w)[A-Z]{3}\d{3}(?!\w)', line)
                if match8:
                    code = match8.group(0)
                    return code

                # Pattern 3: 1 number, 2 letters, 3 numbers (anywhere in line, but not part of another word)
                match3 = re.search(r'(?<!\w)\d[A-Z]{2}\d{3}(?!\w)', line)
                if match3:
                    code = match3.group(0)
                    return code

                # Pattern 4: 1 number, 3 letters, 3 numbers (anywhere in line, but not part of another word)
                match4 = re.search(r'(?<!\w)\d[A-Z]{3}\d{3}(?!\w)', line)
                if match4:
                    code = match4.group(0)
                    return code

                # Pattern 5: 2 letters, 4 numbers (anywhere in line, but not part of another word)
                match5 = re.search(r'(?<!\w)[A-Z]{2}\d{4}(?!\w)', line)
                if match5:
                    code = match5.group(0)
                    return code

                # Pattern 9: 1 number, 4 letters, 2 numbers (anywhere in line, but not part of another word)
                match9 = re.search(r'(?<!\w)\d[A-Z]{4}\d{2}(?!\w)', line)
                if match9:
                    code = match9.group(0)
                    return code

                # Pattern 10: 1 number, 4 letters (anywhere in line, but not part of another word)
                match10 = re.search(r'(?<!\w)\d[A-Z]{4}(?!\w)', line)
                if match10:
                    code = match10.group(0)
                    return code

                # Pattern 11: 4 letters, 2 numbers (anywhere in line, but not part of another word)
                match11 = re.search(r'(?<!\w)[A-Z]{4}\d{2}(?!\w)', line)
                if match11:
                    code = match11.group(0)
                    return code

                # Pattern 14: 4 letters, 4 numbers (start of line)
                match14 = re.search(r'^\d[A-Z]{4}\d{4}\b', line)
                if match14:
                    code = match14.group(0)
                    return code

                # Pattern 12: 3 letters, 3 numbers (anywhere in line, but not part of another word)
                match12 = re.search(r'(?<!\w)[A-Z]{3}\d{3}(?!\w)', line)
                if match12:
                    code = match12.group(0)
                    return code

                return None

            # Apply regex to extract codes and add them to a new 'CODE' column
            df_absa['CODE'] = df_absa['DESCRIPTION'].apply(get_matching_code)

            # Fix df_absa
            final_order = ['DATE', 'DESCRIPTION', 'CODE', 'AMOUNT', 'original_index']
            df_absa = df_absa[final_order]

            # DEBIT and CREDIT
            df_absa['DEBIT'] = np.where(df_absa['AMOUNT'] < 0, -df_absa['AMOUNT'], 0)
            df_absa['CREDIT'] = np.where(df_absa['AMOUNT'] > 0, df_absa['AMOUNT'], 0)
            df_absa.drop('AMOUNT', axis='columns', inplace=True)
            df_absa.drop('original_index', axis='columns', inplace=True)

            # FIX DATE
            df_absa['DATE'] = df_absa['DATE'].astype(str)  # Convert the column to string
            df_absa['DATE'] = pd.to_datetime(df_absa['DATE'], format='%y%m%d', errors='coerce').dt.strftime(
                '%d/%m/%Y').fillna(df_absa['DATE'])

            try:
                output_path = os.path.join("temp", "final_output_ABSA.xlsx")
                df_absa.to_excel(output_path, index=False)

                with open(output_path, "rb") as file:
                    st.download_button(
                        label="Download ABSA Bank Processed File",
                        data=file,
                        file_name="final_output_standard.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            except Exception as e:
                st.error(f"Failed to save the file: {e}")

        except Exception as e:
            st.error(f"Error processing file {file}: {e}")
    file_list.clear()


CAPITEC_COLUMNS = ['Posting Date', 'Original Description', 'Parent Category', 'Amount']


def read_capitec(path):
    """Read the bank's CSV export (Excel also accepted), starting at the header row."""
    if path.lower().endswith(('.xlsx', '.xls')):
        return pd.read_excel(path, dtype={'Original Description': str})
    with open(path, encoding='utf-8-sig', errors='replace') as f:
        # Skip any account-summary lines the bank puts above the headers
        skip = next((i for i, line in enumerate(f) if 'Posting Date' in line), 0)
    return pd.read_csv(path, skiprows=skip, dtype={'Original Description': str},
                       encoding='utf-8-sig', encoding_errors='replace')


def convert_capitec(df):
    """Capitec/Mercantile export (Nr | Account | Posting Date | ... | Amount | Balance) -> converter layout."""
    df.columns = df.columns.astype(str).str.strip()
    missing = [c for c in CAPITEC_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}. Found: {', '.join(df.columns)}")

    amount = pd.to_numeric(df['Amount'], errors='coerce')
    bad = df['Amount'].notna() & amount.isna()
    if bad.any():
        st.warning(f"{bad.sum()} row(s) have an unreadable amount and were left out: rows {list(df.index[bad] + 2)}")
    df = df[amount.notna()]  # drops blank and summary rows
    amount = amount[amount.notna()]

    # All bank fees are booked as one line at the end of the month
    is_fee = df['Parent Category'].astype(str).str.strip().eq('Fees')
    fee_total = -amount[is_fee].sum()
    last_date = df['Posting Date'].iloc[-1] if len(df) else ''
    df, amount = df[~is_fee], amount[~is_fee]

    if fee_total:
        df = pd.concat([df, pd.DataFrame({'Posting Date': [last_date], 'Original Description': ['MONTHLY SERVICE FEE']})],
                       ignore_index=True)
        amount = pd.concat([amount, pd.Series([-fee_total])], ignore_index=True)
        df.index = amount.index

    ref = df['Original Description'].fillna('').astype(str).str.strip()
    raw_date = df['Posting Date'].astype(str).str.strip()
    # Bank sends 2026-10-05 (ISO); dayfirst only for dd/mm/yyyy, else ISO dates flip day and month
    date = pd.to_datetime(raw_date, format='ISO8601', errors='coerce').fillna(
        pd.to_datetime(raw_date, format='%d/%m/%Y', errors='coerce'))
    out = pd.DataFrame({
        'DATE': date.dt.strftime('%d/%m/%Y').fillna(raw_date),
        'REFERENCE': ref,
        # Reference looks like "D579 B 31DES24": site code, then activity letter
        'SITE': ref.str.extract(r'(D\d{3})', expand=False).fillna(''),
        'ACTIVITY': ref.str.extract(r'D\d{3}\s+([BC])\b', expand=False).map({'B': 'B8200', 'C': 'C1200'}).fillna(''),
        'DEBIT': np.where(amount < 0, -amount, 0),
        'CREDIT': np.where(amount > 0, amount, 0),
    })
    # A reference without the letter (e.g. "SEEL D647 31OCT2026") takes the activity its site has elsewhere
    known = out[out['ACTIVITY'] != ''].drop_duplicates('SITE').set_index('SITE')['ACTIVITY']
    gap = (out['ACTIVITY'] == '') & (out['SITE'] != '')
    out.loc[gap, 'ACTIVITY'] = out.loc[gap, 'SITE'].map(known).fillna('')

    wages = out['DEBIT'] > 0
    if fee_total:
        wages.iloc[-1] = False  # the fee line keeps its own name
    out.loc[wages, 'REFERENCE'] = "EFT WAGES " + out.loc[wages, 'REFERENCE']
    return out.reset_index(drop=True)


# Journal import layout, copied from "Mercantile Oct 2026.csv"
JOURNAL_ORG_ID = '1'
JOURNAL_USER_ID = '368'
BANK_LEDGER = '171330'
SITE_LEDGER = '532020'
# (text in reference, ledger code, division, VAT) — first match wins
LEDGER_RULES = [
    ('MONTHLY SERVICE FEE', '720070', '7', '0'),
    ('HEAD CORR', '750010', '7', 'Z'),
    ('PIET', '123501', '', 'Z'),
    ('RUWACON', '380000', '', 'Z'),
]
MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']


def _num(x):
    return f"{x:.2f}".rstrip('0').rstrip('.')  # 5366.50 -> 5366.5, 3000000.00 -> 3000000


def capitec_journal(out, first_ref, created):
    """Converter output -> journal CSV text: one line per transaction, then the bank (171330) side."""
    month = pd.to_datetime(out['DATE'], format='%d/%m/%Y', errors='coerce').max()
    if pd.isna(month):
        raise ValueError("No valid dates in the statement.")
    period = (month.month - 3) % 12 + 1          # financial year starts in March
    year = month.year + 1 if month.month >= 3 else month.year

    buf = io.StringIO()
    w = csv.writer(buf, lineterminator='\n')
    pad = lambda row: row + [''] * (20 - len(row))
    w.writerow(pad(['Journal']))
    w.writerow(pad(['T', 'Org ID', 'User ID', 'Date', 'Currency', 'Post to Period', 'Year', 'Exchange Rate',
                    'Header Information', 'Journal Type', 'Is Fixed Asset Journal',
                    'Default Fixed Asset Transaction Type']))
    w.writerow(['T', 'Receiving Org ID', 'Date', 'Ledger Code', 'Trans Ref', 'Description', 'Contract Code',
                'Activity', 'Division ID', 'C/D/S Code', 'Plant No', 'VAT', 'WHT', 'Debit', 'Credit', 'Age',
                'Sub Type', 'Fixed Asset Transaction Type', 'Asset Number', 'Classification ID'])
    w.writerow(pad(['H', JOURNAL_ORG_ID, JOURNAL_USER_ID, created.strftime('%d/%m/%Y'), 'ZAR', str(period),
                    str(year), '1', f"MERCANTILE {MONTHS[month.month - 1]} {month.year}", '', '0']))

    unmatched = []
    refs = range(first_ref, first_ref + len(out))
    for ref_no, r in zip(refs, out.itertuples()):
        rule = next((rule for rule in LEDGER_RULES if rule[0] in r.REFERENCE), None)
        if rule:
            ledger, contract, activity, division, vat = rule[1], '', '', rule[2], rule[3]
        elif r.SITE:
            ledger, contract, activity, division, vat = SITE_LEDGER, r.SITE, r.ACTIVITY, '', 'Z'
        else:
            ledger, contract, activity, division, vat = '', '', '', '', 'Z'
            unmatched.append(r.REFERENCE)
        w.writerow(pad(['D', JOURNAL_ORG_ID, r.DATE, ledger, ref_no, r.REFERENCE, contract, activity, division,
                        '', '', vat, '', _num(r.DEBIT), _num(r.CREDIT), '0']))
    for ref_no, r in zip(refs, out.itertuples()):
        w.writerow(pad(['D', JOURNAL_ORG_ID, r.DATE, BANK_LEDGER, ref_no, r.REFERENCE, '', '', '', '', '', 'Z', '',
                        _num(r.CREDIT), _num(r.DEBIT), '0']))
    return buf.getvalue(), unmatched, f"Mercantile {MONTHS[month.month - 1].title()} {month.year}.csv"


def process_capitec_bank_files(file_list, first_ref):
    for file in file_list:
        try:
            journal, unmatched, name = capitec_journal(convert_capitec(read_capitec(file)), first_ref,
                                                       pd.Timestamp.today())
        except Exception as e:
            st.error(f"Error processing file {file}: {e}")
            continue

        if unmatched:
            st.warning("No ledger code for these lines — fill it in before importing:\n\n- " + "\n- ".join(unmatched))
        st.download_button(
            label="Download Mercantile Journal",
            data=journal.encode('utf-8'),
            file_name=name,
            mime="text/csv"
        )

    # Clear the file list after processing all files
    file_list.clear()


# Add navigation sidebar
def main():

    st.markdown("""
        <style>
        .stApp {
            background-image: url('https://images.unsplash.com/photo-1490093158370-1a6be674437b?q=80&w=1314&auto=format&fit=crop&ixlib=rb-4.0.3&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D');
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
        }
        .stApp::before {
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: inherit;
            filter: grayscale(100%);
            z-index: -1;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("""
        <style>
        .heading {
            font-size: 36px;
            font-weight: bold;
            text-align: center;
            color: #00008B;
        }
        </style>

        <div class="heading">BANK STATEMENT CONVERTER</div>
    """, unsafe_allow_html=True)

    std_bank = 'STANDARD BANK'
    abs_bank = "ABSA BANK"
    cpt_bank = 'CAPITEC BANK'

    # Select Bank Type
    bank_type = st.radio("", (std_bank, abs_bank, cpt_bank))

    file_list = []

    # Upload Text File button
    uploaded_text_file = st.file_uploader("Upload Bank Statement", type=["txt", "csv", "xlsx"])
    if uploaded_text_file is not None:
        # Save the text file in file_list
        file_path = os.path.join("temp", uploaded_text_file.name)  # Save temporarily
        with open(file_path, "wb") as f:
            f.write(uploaded_text_file.getbuffer())
        file_list.append(file_path)

    # Upload Master File button (only if Standard Bank is selected)
    if bank_type == std_bank:
        uploaded_master_file = st.file_uploader("Upload Master File (Excel)", type=["xlsx", "xls"])
        if uploaded_master_file is not None:
            # Save and load the master file into df_masterfile
            file_path = os.path.join("temp", uploaded_master_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_master_file.getbuffer())
            global df_masterfile
            try:
                df_masterfile = pd.read_excel(file_path)
                df_masterfile.columns = ['CODE1', 'DESCRIPTION']
            except Exception as e:
                st.error(f"Failed to load the master file: {e}")

    if bank_type == cpt_bank:
        first_ref = st.number_input("First Trans Ref (last month's last ref + 1)", min_value=1, value=7301, step=1)

    # 'Go' button to process files
    if st.button("Go"):
        if bank_type == std_bank:
            if df_masterfile is None:
                st.error("Please upload the master file for Standard Bank.")
            elif df_masterfile is not None and file_list:
                process_standard_bank_files(file_list, df_masterfile)
            else:
                st.error("Please upload the correct files before processing.")
        elif bank_type == abs_bank:
            if file_list:
                process_absa_bank_files(file_list, df_masterfile)  # No need to check master file for ABSA
            else:
                st.error("Please upload the correct files before processing.")
        elif bank_type == cpt_bank:
            if file_list:
                process_capitec_bank_files(file_list, int(first_ref))
            else:
                st.error("Please upload the Capitec/Mercantile CSV export before processing.")


if __name__ == "__main__":
    main()