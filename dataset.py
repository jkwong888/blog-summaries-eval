import json
import os
from prompt import PROMPT_TEMPLATE
from google.cloud import storage
from datetime import datetime

BUCKET_NAME = "jkwng-vertex-experiments"
SOURCE_PREFIX = "google_cloud_blog/"
DESTINATION_PREFIX = "datasets/"

def main():
    """
    Reads markdown files from a GCS bucket, creates a dataset in JSONL format,
    and writes it back to the same GCS bucket.
    """
    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)

    blobs = bucket.list_blobs(prefix=SOURCE_PREFIX)
    
    dataset_content = ""
    for blob in blobs:
        if not blob.name.endswith('.md'):
            continue

        print(f"Processing {blob.name}")
        article_content = blob.download_as_text(encoding='utf-8')
        prompt = PROMPT_TEMPLATE.format(article=article_content)
        
        record = {"prompt": prompt}
        dataset_content += json.dumps(record) + '\n'

    date_str = datetime.now().strftime("%Y%m%d-%H%M%S")
    output_filename = f"{date_str}_dataset.jsonl"
    output_blob_name = f"{DESTINATION_PREFIX}{output_filename}"
    
    output_blob = bucket.blob(output_blob_name)
    output_blob.upload_from_string(dataset_content, content_type='application/jsonl')

    print(f"Dataset written to gs://{BUCKET_NAME}/{output_blob_name}")

if __name__ == '__main__':
    main()