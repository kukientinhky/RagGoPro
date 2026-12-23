from huggingface_hub import snapshot_download

snapshot_download(
    repo_id="DevLCodes/permission-aware-enterprise-rag-benchmark",
    repo_type="dataset",
    local_dir="./data/rag_benchmark",
)