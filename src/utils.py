from pathlib import Path

from config import POLICY_DIR


def save_uploaded_pdf(uploaded_file):
    """
    Save uploaded PDF into the policy directory.
    """

    filename = Path(uploaded_file.name).name

    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are supported.")

    if not uploaded_file.getvalue().startswith(b"%PDF-"):
        raise ValueError("The uploaded file does not appear to be a valid PDF.")

    save_path = POLICY_DIR / filename

    with open(save_path, "wb") as file:

        file.write(uploaded_file.getvalue())

    return save_path


def get_uploaded_policies():
    """
    Return all available PDF policy files.
    """

    return sorted(POLICY_DIR.glob("*.pdf"))


def delete_policy(filename):
    """
    Delete a policy PDF from local storage.
    """

    safe_name = Path(filename).name

    if not safe_name.lower().endswith(".pdf"):
        raise ValueError("Invalid policy filename.")

    file_path = POLICY_DIR / safe_name

    if file_path.exists():

        file_path.unlink()

        return True

    return False


def format_source(source):
    """
    Format citation information.
    """

    return (
        f"{source['document']} - "
        f"Page {source['page']}"
    )


def get_confidence_color(level):

    colors = {
        "High": "green",
        "Moderate": "orange",
        "Low": "red"
    }

    return colors.get(level, "gray")