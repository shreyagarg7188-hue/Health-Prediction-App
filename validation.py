
import re
from datetime import datetime, date


# 1. Email Validation
def validate_email(email):

    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    return bool(re.match(email_pattern, email))


# 2. Date of Birth Validation
def validate_dob(dob):

    try:
        birth_date = datetime.strptime(dob, "%d/%m/%Y").date()

        if birth_date > date.today():
            return False

        return True

    except ValueError:
        return False


# 3. Blood Values Validation
def validate_blood_values(glucose, haemoglobin, cholesterol):

    try:
        glucose = float(glucose)
        haemoglobin = float(haemoglobin)
        cholesterol = float(cholesterol)

        if glucose <= 0 or haemoglobin <= 0 or cholesterol <= 0:
            return False

        return True

    except (ValueError, TypeError):
        return False


# 4. Full Patient Validation
def validate_patient(email, dob, glucose, haemoglobin, cholesterol):

    if not validate_email(email):
        return False, "Invalid email format."

    if not validate_dob(dob):
        return False, "Invalid DOB. Use dd/mm/yyyy and do not enter a future date."

    if not validate_blood_values(glucose, haemoglobin, cholesterol):
        return False, "Blood values must be valid positive numbers."

    return True, "Patient data is valid."
