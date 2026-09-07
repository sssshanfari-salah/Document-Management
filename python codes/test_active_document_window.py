from registeration import documents
from document_management_ui import DocumentManagementApp


def setup_function():
    documents.document_list = {}
    documents.document_list["Active Passport"] = documents(
        "Active Passport",
        "Passport",
        "2024-01-15",
        "2030-05-20",
        "High",
    )
    documents.document_list["Expired ID"] = documents(
        "Expired ID",
        "ID",
        "2020-01-01",
        "2020-02-01",
        "Low",
    )


def test_get_active_document_rows_excludes_expired_documents():
    documents.document_list["Sooner Passport"] = documents(
        "Sooner Passport",
        "Passport",
        "2024-02-10",
        "2028-01-01",
        "Moderate",
    )

    rows = DocumentManagementApp.get_active_document_rows()

    assert [row["name"] for row in rows] == ["Sooner Passport", "Active Passport"]
    assert rows[0]["document_type"] == "Passport"
    assert str(rows[0]["issue_date"]) == "2024-02-10"
    assert str(rows[0]["expiry_date"]) == "2028-01-01"
