import pandas as pd
from pydantic import BaseModel, ValidationError
import anthropic 
from typing import Literal

CATEGORIES = ["School", "Work", "Finances", "Personal", "Screenshots", "Media", "Other"]

# Writing the prompt (prompt engineering)
SYSTEM_PROMPT = """
You are an assistant that organizes files on a university student's computer.

For each file name you recieve, suggest one category and a folder name where the file should go.

Use only these categories:
- School: lecture slides, assignments, lab reports, syllabi, course readings
- Work: resumes, cover letters, job applications, internship documents
- Finances: invoices, receipts, bank statements, tax forms
- Personal: personal documents, travel, health, hobbies
- Screenshots: screenshots and screen recordings
- Media: photos and videos that are not screenshots
- Other: anything that does not clearly fit above

Folder names should be short (1-3 words) and in Title Case. Be specific when the file names gives a clue,
for example "CHEM 201" rather than "Chemistry"

If a files name gives no clear clue (for example "IMG_4821.png" or "document(3).pdf"),
use the category "Other" and the folder "Unsorted". Do not guess.

Return a suggestion fro every file, using its exact file name.

Examples:
- "CHEM201_Lecture4.pdf" -> School / CHEM 201
- "Screenshot 2026-11-14 at 10.32.png" -> Screenshots / Screenshots
- "invoice_Dec2025.pdf" -> Finances / Invoices

"""

# Defining the answer format
class FileSuggestion(BaseModel):
    name: str
    category: Literal["School", "Work", "Finances", "Personal", "Screenshots", "Media", "Other"]
    course: str | None
    year: str | None
    folder: str

class Suggestions(BaseModel):
    items: list[FileSuggestion]

client = anthropic.Anthropic()

def get_suggestions(names: list[str]) -> Suggestions:
    """Send file names to Claude and return a suggested category and folder for each."""
    user_message = "Suggest a category and folder for each of these files:\n" + "\n".join(names)

    try:
        response = client.messages.parse(
            model="claude-haiku-5-5",
            max_tokens=8000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
            output_format=Suggestions,
            )
    except ValidationError:
        print("The reply was cut off or invalid. Try fewer files or a higher max_tokens.")
        return Suggestions(items=[])
    if response.stop_reason != "end_turn":
        print(f"Warning: the reply stopped early ({response.stop_reason}).")

    print(f"Tokens used: {response.usage.input_tokens} in, {response.usage.output_tokens} out")
    return response.parsed_output

def main() -> None:
    inv = pd.read_csv('data/inventory.csv')

    # Choosing a safe sample of file names (names only)
    safe_types = ['.pdf', '.png', '.docx', '.pptx']
    safe_files = inv[inv['extension'].isin(safe_types)]
    names = list(safe_files['name'].drop_duplicates().sample(20, random_state=1))

    print("Sending these names:")
    for n in names:
        print(" ", n)

    result = get_suggestions(names)
    for item in result.items:
        print(f"{item.name} -> {item.category} / {item.folder}")

if __name__ == '__main__':
    main()