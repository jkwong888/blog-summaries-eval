# Blog Summary Evaluation

This project scrapes blog articles, creates a dataset for summarization, and can be used to evaluate the quality of generated summaries.

## About the Project

This project contains a set of scripts to:

*   Scrape blog articles from the Google Cloud blog using Scrapy.
*   Process the scraped articles into a dataset for training or evaluating summarization models.
*   Define a prompt template for generating summaries.

The project is designed to be used with Google Cloud Storage for storing the scraped articles and the generated dataset.

## Getting Started

To get started with this project, you'll need to have Python 3 installed. You can then install the required dependencies using pip:

```bash
pip install -r requirements.txt
```

You will also need to have a Google Cloud project and a Google Cloud Storage bucket. You will need to update the `BUCKET_NAME` variable in `scrape.py` and `dataset.py` to match the name of your bucket.

## Usage

The project contains three main scripts:

*   `scrape.py`: This script will crawl the Google Cloud blog and download articles. To run the script, use the following command:

    ```bash
    python scrape.py
    ```

*   `dataset.py`: This script will process the downloaded articles and create a dataset in JSONL format. To run the script, use the following command:

    ```bash
    python dataset.py
    ```

*   `prompt.py`: This script defines the prompt template used for summarization. It is not meant to be run directly, but is used by `dataset.py`.

The Jupyter notebooks `eval_adaptive_rubrics.ipynb` and `zero_shot_prompt_optimizer.ipynb` are for evaluating the summaries and optimizing the prompts.

## File Descriptions

*   `scrape.py`: A Scrapy spider that crawls the Google Cloud blog and downloads articles.
*   `dataset.py`: A script that processes the downloaded articles and creates a dataset.
*   `prompt.py`: A script that defines the prompt template for summarization.
*   `requirements.txt`: A list of the Python dependencies required for this project.
*   `eval_adaptive_rubrics.ipynb`: A Jupyter notebook for evaluating the generated summaries.
*   `zero_shot_prompt_optimizer.ipynb`: A Jupyter notebook for optimizing the prompts.
*   `.gitignore`: A file that specifies which files and directories to ignore in a Git repository.
*   `downloaded_files_async/`: A directory where the downloaded articles are temporarily stored.
