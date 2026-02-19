import kagglehub

# Download latest version
path = kagglehub.dataset_download(
    "aniket0712/delhi-ncr-hourly-air-quality-dataset-20192024")

print("Path to dataset files:", path)
