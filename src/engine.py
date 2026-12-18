import os
import gc
import cv2
import numpy as np

os.environ["OMP_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"

_SESSION = None
_PROVIDERS = []

def load_model():
    global _SESSION, _PROVIDERS
    if _SESSION is None:
        import onnxruntime as ort
        from rembg import new_session

        avail = ort.get_available_providers()
        provs = [p for p in ("CUDAExecutionProvider", "ROCMExecutionProvider", "CPUExecutionProvider") if p in avail]
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 4
        opts.inter_op_num_threads = 1

        _SESSION = new_session("birefnet-general", providers=provs or ["CPUExecutionProvider"], sess_options=opts)
        _PROVIDERS = _SESSION.inner_session.get_providers()
    return _SESSION, _PROVIDERS

def unload_model():
    global _SESSION, _PROVIDERS
    _SESSION = None
    _PROVIDERS = []
    gc.collect()

def infer_mask(img_bgr: np.ndarray, max_side: int = 1536) -> bytes:
    from rembg import remove

    session, _ = load_model()
    h, w = img_bgr.shape[:2]
    scale = min(1.0, float(max_side) / max(w, h))
    small = cv2.resize(img_bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    alpha = remove(rgb, session=session, only_mask=True, post_process_mask=False)
    if alpha.ndim == 3:
        alpha = alpha[:, :, 0]

    _, png = cv2.imencode(".png", alpha)
    return png.tobytes()
