import csv
from collections import Counter
from google.cloud import storage
import functions_framework

@functions_framework.cloud_event
def book_genre_analyzer(cloud_event):
    data = cloud_event.data

    bucket_name = data["bucket"]
    file_name = data["name"]

    if not file_name.lower().endswith(".csv"):
        print("Not a CSV file. Skipping.")
        return

    print(f"Processing file: {file_name}")

    storage_client = storage.Client()
    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(file_name)

    content = blob.download_as_text()
    lines = content.splitlines()
    reader = csv.DictReader(lines)

    genres = []
    for row in reader:
        genre_value = row.get("genre", "").strip()
        if genre_value:
            genres.append(genre_value)

    total_books = len(genres)
    genre_counts = Counter(genres)

    print(f"Total number of rows (books): {total_books}")
    print(f"Distinct genres present: {sorted(genre_counts.keys())}")

    print("Histogram (books per genre):")
    for genre, count in sorted(genre_counts.items(), key=lambda x: (-x[1], x[0])):
        print(f"{genre}: {'*' * count} ({count})")

    if total_books > 0:
        most_common_genre, most_common_count = genre_counts.most_common(1)[0]
        print(f"Most frequent genre: {most_common_genre} ({most_common_count})")
    else:
        print("Most frequent genre: N/A (no rows found)")
