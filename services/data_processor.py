import csv
import io
import pandas as pd
from pydantic import ValidationError
from schemas import StudentCreate

REQUIRED_COLUMNS = [
    "student_id",
    "attendance_percentage",
    "examination_marks",
    "assignment_completion"
]

MAX_ROWS = 1000
MAX_FILE_SIZE = 2 * 1024 * 1024

class CSVImportError(Exception):
    def __init__(self, status_code, message, errors=None):
        super().__init__(message)
        self.status_code = status_code
        self.detail = {
            "message": message,
            "errors": errors or []
        }

def process_csv(content, existing_ids):
    rows = []
    row_numbers = []
    errors = []
    duplicate_errors = []

    try:
        decoded = content.decode("utf-8-sig")

        reader = csv.reader(
            io.StringIO(decoded, newline=""),
            strict=True
        )

        headers = next(reader, [])

        if (
            len(headers) != len(REQUIRED_COLUMNS)
            or set(headers) != set(REQUIRED_COLUMNS)
        ):
            raise CSVImportError(
                400,
                "CSV headers must match the required columns."
            )

        for row_number, row in enumerate(reader, start=2):

            if row_number > MAX_ROWS + 1:
                raise CSVImportError(
                    422,
                    "CSV cannot contain more than 1000 student records."
                )

            if len(row) != len(headers):
                errors.append({
                    "row": row_number,
                    "field": "row",
                    "message": "Incorrect number of columns."
                })
                continue

            rows.append(row)
            row_numbers.append(row_number)

    except (UnicodeDecodeError, csv.Error):
        raise CSVImportError(
            400,
            "Unable to read CSV file. Use valid UTF-8 CSV data."
        )

    if not rows and not errors:
        raise CSVImportError(
            422,
            "CSV contains no student records."
        )

    dataframe = pd.DataFrame(
        rows,
        columns=headers,
        index=row_numbers
    )

    for column in REQUIRED_COLUMNS[1:]:
        dataframe[column] = pd.to_numeric(
            dataframe[column],
            errors="coerce"
        ).astype(float)

    validated_students = []
    seen_ids = set()

    for row_number, row in dataframe.iterrows():

        try:
            student = StudentCreate(
                student_id=row["student_id"],
                attendance_percentage=float(
                    row["attendance_percentage"]
                ),
                examination_marks=float(
                    row["examination_marks"]
                ),
                assignment_completion=float(
                    row["assignment_completion"]
                )
            ).model_dump()

        except ValidationError as error:
            for issue in error.errors():
                errors.append({
                    "row": int(row_number),
                    "field": str(issue["loc"][0]),
                    "message": issue["msg"]
                })
            continue

        student_id = student["student_id"]

        if student_id in seen_ids:
            duplicate_errors.append({
                "row": int(row_number),
                "field": "student_id",
                "message": f"Duplicate ID {student_id} within CSV."
            })

        elif student_id in existing_ids:
            duplicate_errors.append({
                "row": int(row_number),
                "field": "student_id",
                "message": f"Student ID {student_id} already exists."
            })

        else:
            validated_students.append(student)

        seen_ids.add(student_id)

    if errors:
        raise CSVImportError(
            422,
            "CSV validation failed.",
            errors + duplicate_errors
        )

    if duplicate_errors:
        raise CSVImportError(
            409,
            "Duplicate student identifiers detected.",
            duplicate_errors
        )

    return validated_students
