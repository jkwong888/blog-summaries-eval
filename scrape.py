import os
import scrapy
from google.cloud import storage
from scrapy.spiders import CrawlSpider, Rule
from scrapy.linkextractors import LinkExtractor
from scrapy.crawler import CrawlerProcess
import threading
import base64
import struct
import google_crc32c
from scrapy import signals

from markdownify import markdownify

START_URL = "https://cloud.google.com/blog/products/ai-machine-learning/what-google-cloud-announced-in-ai-this-month"
DOWNLOAD_REGEX = r'blog/products/ai-machine-learning/.*'
ALLOWED_DOMAINS = 'cloud.google.com'
SAVE_DIRECTORY = 'downloaded_files_async/blog_articles'

BUCKET_NAME = "jkwng-vertex-experiments"
BUCKET_PREFIX = "google_cloud_blog"

class WebSpider(CrawlSpider):
    name = "blog_articles"
    start_urls = [
        START_URL,
    ]

    rules = (
        Rule(
            LinkExtractor(
                allow=DOWNLOAD_REGEX, 
                allow_domains=ALLOWED_DOMAINS,
            ),
            callback="parse", 
            follow=True
        ),
    )

    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3',
        'DEPTH_LIMIT': 2,
    }

    def __init__(self, *args, **kwargs):
        super(WebSpider, self).__init__(*args, **kwargs)
        self.storage_client = storage.Client()
        self.bucket = self.storage_client.bucket(BUCKET_NAME)
        self.upload_threads = []

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super(WebSpider, cls).from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.spider_closed, signal=signals.spider_closed)
        return spider

    def spider_closed(self, spider):
        for thread in self.upload_threads:
            thread.join()

    def parse(self, response):
        page = response.url.split("/")[-1].split("?")[0]
        filename = f"{SAVE_DIRECTORY}/{page}.md"
        response_bytes = response.body
        md = markdownify(response_bytes)

        with open(filename, 'wb') as f:
            f.write(md.encode('utf-8'))
        self.log(f"Saved file {filename}")

        upload_thread = threading.Thread(target=self.upload_to_gcs, args=(filename,))
        upload_thread.start()
        self.upload_threads.append(upload_thread)

    def upload_to_gcs(self, source_file_name):
        """Uploads a file to the bucket, checking for existence and checksum."""
        destination_blob_name = f"{BUCKET_PREFIX}/{os.path.basename(source_file_name)}"
        blob = self.bucket.blob(destination_blob_name)

        if blob.exists():
            blob.reload()
            remote_crc32c_b64 = blob.crc32c
            
            # Decode remote checksum
            remote_crc32c_bytes = base64.b64decode(remote_crc32c_b64)
            remote_crc32c_int = struct.unpack('>I', remote_crc32c_bytes)[0]

            # Calculate local checksum
            with open(source_file_name, 'rb') as f:
                local_crc32c_int = int.from_bytes(google_crc32c.Checksum(f.read()).digest(), 'big')

            if remote_crc32c_int == local_crc32c_int:
                self.log(f"File {source_file_name} already exists in GCS with same checksum. Skipping upload.")
                os.remove(source_file_name)
                self.log(f"Deleted local file {source_file_name}.")
                return

        blob.upload_from_filename(source_file_name)
        self.log(f"File {source_file_name} uploaded to {destination_blob_name}.")
        os.remove(source_file_name)
        self.log(f"Deleted local file {source_file_name}.")


if __name__ == "__main__":
    os.makedirs(SAVE_DIRECTORY, exist_ok=True)

    process = CrawlerProcess()
    process.crawl(WebSpider)
    process.start()