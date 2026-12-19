"""Reducción de estados finales. Sin modelo, datos financieros ni acceso de red."""
import numpy as np

def pool(hidden, mask):
    x = np.asarray(hidden, dtype=np.float32)
    m = np.asarray(mask)
    if x.ndim != 3 or m.shape != x.shape[:2] or not x.size:
        raise ValueError('Se espera lote por secuencia por dimensión y máscara compatible')
    if not np.isin(m, [0, 1]).all() or not m.any(axis=1).all():
        raise ValueError('Máscara inválida o titular vacío')
    valid = m.astype(bool)
    if not np.isfinite(x[valid]).all():
        raise ValueError('Estados no finitos')
    last = m.shape[1] - 1 - valid[:, ::-1].argmax(axis=1)
    end = x[np.arange(len(x)), last]
    mean = np.where(valid[..., None], x, 0).sum(axis=1) / valid.sum(axis=1, keepdims=True).astype('float32')
    def norm(v):
        n = np.linalg.norm(v, axis=1, keepdims=True)
        if not np.isfinite(n).all() or (n == 0).any():
            raise ValueError('Norma inválida')
        return v / n
    return norm(end), norm(mean)
