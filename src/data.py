import kagglehub

# Download latest version
path = kagglehub.dataset_download("ahmedradalla/seismic-waveforms-mseed")

print("Path to dataset files:", path)