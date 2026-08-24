from __future__ import annotations

import os
from datetime import datetime

DEFAULT_DATA_DIRECTORY = os.path.join(os.path.expanduser("~"), "Documents", "Document Manager")
DEFAULT_DATA_FILE = os.path.join(DEFAULT_DATA_DIRECTORY, "documents.txt")


class documents:
    document_list = {}
    VALID_CRITICALITY = ("High", "Moderate", "Low")
    RED = "\033[31m"
    RESET = "\033[0m"

    @staticmethod
    def parse_date(value):
        if hasattr(value, "year") and hasattr(value, "month") and hasattr(value, "day"):
            return value

        if value is None:
            raise ValueError("Date value cannot be empty.")

        normalized = str(value).strip()
        if not normalized or normalized.lower() == "n/a":
            return "n/a" if not normalized or normalized.lower() == "n/a" else "n/a"

        date_formats = (
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d/%m/%Y",
            "%d.%m.%Y",
            "%m/%d/%Y",
            "%m-%d-%Y",
        )

        for fmt in date_formats:
            try:
                return datetime.strptime(normalized, fmt).date()
            except ValueError:
                continue

        raise ValueError("Date must be in YYYY-MM-DD, DD-MM-YYYY, DD/MM/YYYY, or 'n/a'.")

    def __init__(self, document_name, document_type, issue_date, expiry_date, criticality):
        if document_name is None or not str(document_name).strip():
            raise ValueError("Document name cannot be blank.")

        self.document_name = str(document_name).strip()
        self.document_type = str(document_type).strip() or "Passport"
        self.issue_date = self.parse_date(issue_date)
        self.expiry_date = self.parse_date(expiry_date)

        if criticality not in self.VALID_CRITICALITY:
            allowed_values = ", ".join(self.VALID_CRITICALITY)
            raise ValueError(f"criticality must be one of: {allowed_values}")

        self.criticality = criticality

    def __str__(self):
        return (
            f"({self.document_name} {self.document_type}, "
            f"issue_date={self.issue_date}, expiry_date={self.expiry_date}, "
            f"renewal criticality={self.criticality})"
        )

    def __repr__(self):
        return self.__str__()

    def register_document(self):
        documents.document_list[self.document_name] = self
        return documents.document_list

    def verify_expiry_status(self):
        if self.expiry_date == "n/a":
            return "n/a"

        today = datetime.today().date()
        if self.expiry_date < today:
            return f"{self.RED}{self.expiry_date}{self.RESET} expired"
        if self.expiry_date == today:
            return f"{self.expiry_date} expires today"
        return f"{self.expiry_date} not expired yet"

    def remaining_time_until_expiry(self):
        if self.expiry_date == "n/a":
            return "n/a"

        today = datetime.today().date()
        if self.expiry_date < today:
            return "expired"

        days_remaining = (self.expiry_date - today).days
        months_remaining = days_remaining // 30
        days_left = days_remaining % 30

        if months_remaining and days_left:
            return f"{months_remaining} month(s), {days_left} day(s) remaining"
        if months_remaining:
            return f"{months_remaining} month(s) remaining"
        if days_left:
            return f"{days_left} day(s) remaining"
        return "expires today"

    def is_expired(self):
        if self.expiry_date == "n/a":
            return False
        return self.expiry_date < datetime.today().date()

    def group_expired_documents(self):
        return [name for name, doc in documents.document_list.items() if doc.is_expired()]

    @classmethod
    def expired_document_names(cls):
        return [name for name, doc in cls.document_list.items() if doc.is_expired()]

    @staticmethod
    def save_docs_to_file(file_path=DEFAULT_DATA_FILE):
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as file:
            for name in sorted(documents.document_list):
                doc = documents.document_list[name]
                file.write(
                    f"{name}: document_type={doc.document_type}, "
                    f"issue_date={doc.issue_date}, expiry_date={doc.expiry_date}, "
                    f"criticality={doc.criticality}\n"
                )
        return file_path

    @classmethod
    def load_from_file(cls, file_path=DEFAULT_DATA_FILE):
        if not os.path.exists(file_path):
            cls.document_list = {}
            return cls.document_list

        cls.document_list = {}
        with open(file_path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if not line or ": " not in line:
                    continue

                name, rest = line.split(": ", 1)
                values = {}
                for item in rest.split(", "):
                    if "=" not in item:
                        continue
                    key, value = item.split("=", 1)
                    values[key.strip()] = value.strip()

                if not values:
                    continue

                doc = cls(
                    document_name=name,
                    document_type=values.get("document_type", ""),
                    issue_date=values.get("issue_date", "n/a"),
                    expiry_date=values.get("expiry_date", "n/a"),
                    criticality=values.get("criticality", "High"),
                )
                cls.document_list[name] = doc

        return cls.document_list


if __name__ == "__main__":
    doc1 = documents("Salah", "ID", "2023-01-20", "2025-09-20", criticality="High")
    doc2 = documents("Khalid", "ID", "2023-01-20", "2028-08-23", criticality="Moderate")
    doc3 = documents("Said", "ID", "2023-01-20", "2028-09-23", criticality="Low")
    doc1.register_document()
    doc2.register_document()
    doc3.register_document()
    print(documents.save_docs_to_file("documents.txt"))
    print(documents.document_list["Khalid"].verify_expiry_status())
    print(documents.document_list["Said"].verify_expiry_status())
    print(documents.document_list["Salah"].verify_expiry_status())
    for name, doc in documents.document_list.items():
        print(f"\n{name}: {doc}")