
import re
from html import unescape

from backend.document_loader import load_documents


def clean_text(text):
    text = re.sub(r"\*+", "", text)
    text = text.replace("\\.", ".")
    return unescape(text).strip()


def extract_schemes():
    documents = load_documents()
    schemes = []

    for doc in documents:

        source = doc.metadata["source"]
        is_central = "central" in source.lower()

        region = "Central Government" if is_central else "Unknown"

        current_name = None
        current_content = []

        def save_scheme():
            if not current_name:
                return

            description = "\n".join(current_content).strip()

            if description:
                schemes.append({
                    "name": current_name,
                    "description": description,
                    "source": source,
                    "government": (
                        "Central Government"
                        if is_central
                        else "State Government"
                    ),
                    "region": region,
                    "category": "Agriculture"
                })

        for line in doc.page_content.splitlines():

            original = line.strip()
            cleaned = clean_text(original)

            # Identify geographical sections
            if cleaned in ["Tamil Nadu", "Kerala", "Karnataka"]:
                save_scheme()
                current_name = None
                current_content = []
                region = cleaned
                continue

            if not original or "|" in original and "**" not in original:
                if current_name:
                    current_content.append(cleaned)
                continue

            # Only inspect explicitly bold headings
            if "**" not in original:
                if current_name:
                    current_content.append(cleaned)
                continue

            heading_found = None

            # Check individual bold sections in table rows
            for part in original.split("|"):

                if "**" not in part:
                    continue

                candidate = clean_text(part)

                # Numbered scheme titles
                match = re.match(
                    r"^(\d+)\s*\.\s*(.+)$",
                    candidate
                )

                # Uppercase lettered scheme titles
                if not match:
                    match = re.match(
                        r"^([A-H])\s*\.\s*(.+)$",
                        candidate
                    )

                if match:
                    name = match.group(2).strip()

                    if len(name) > 5:
                        heading_found = name
                        break

            if heading_found:
                save_scheme()
                current_name = heading_found
                current_content = []
            elif current_name:
                current_content.append(cleaned)

        save_scheme()

    return schemes


if __name__ == "__main__":

    schemes = extract_schemes()

    print(f"\nTotal extracted schemes: {len(schemes)}")

    for index, scheme in enumerate(schemes, start=1):
        print(
            f"{index}. [{scheme['region']}] "
            f"{scheme['name']}"
        )

    print("\nExtraction completed.")
