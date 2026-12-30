
def parse_key_value_rows(rows: list) -> list:
    """
    Convert OCR key-value rows into structured records.
    A new record begins whenever Customer ID is encountered.
    """

    records = []
    current_record = {}

    for row in rows:

        line = " ".join(
            word["text"] for word in row
        ).strip()

        if ":" not in line:
            continue

        key, value = line.split(":", 1)

        key = key.strip()
        value = value.strip()

        if key.lower() == "customer id":

            if current_record:
                records.append(current_record)

            current_record = {}

        if current_record or key.lower() == "customer id":
            current_record[key] = value

    if current_record:
        records.append(current_record)

    return records
