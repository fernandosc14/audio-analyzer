import pyloudnorm as pyln

def compute_lufs(y, sr):
    meter = pyln.Meter(sr)
    return meter.integrated_loudness(y)
