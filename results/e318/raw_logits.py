"""Adapter for future raw, unprocessed outputs. No loader in this release."""

from common18 import blocked, require
from binary_scoring import score
import numpy as np


def positions(mask):
    m = np.asarray(mask)
    require(
        m.ndim == 2 and m.size and np.isin(m, [0, 1]).all() and m.any(axis=1).all(),
        "mask",
    )
    require(
        (np.abs(np.diff(m.astype(int), axis=1)).sum(axis=1) <= 1).all(), "fragmented"
    )
    return m.shape[1] - 1 - m[:, ::-1].argmax(axis=1)


def select(z, mask, ids=(32, 33)):
    idx = positions(mask)
    require(z.ndim == 3 and z.shape[:2] == np.shape(mask), "alignment")
    return [score(row, ids) for row in z[np.arange(len(idx)), idx]]


def capture(model, batch, mask, tok, prefixes):
    blocked()
    import torch

    require(
        not model.training
        and batch.shape == mask.shape
        and batch.device == mask.device == model.device
    )
    m = mask.detach().cpu().numpy()
    idx = positions(m)
    require(len(prefixes) == len(idx))
    for row, prefix, valid in zip(batch, prefixes, m):
        tok.verify(prefix)
        require(
            row.detach().cpu().numpy()[valid.astype(bool)].tolist() == tok.ids(prefix)
        )
    with torch.inference_mode():
        z = model(
            input_ids=batch, attention_mask=mask, use_cache=False, return_dict=True
        ).logits
        require(z.shape[:2] == batch.shape and z.shape[-1] == 151936)
        return [
            score(z[i, int(j)].detach().double().cpu().numpy())
            for i, j in enumerate(idx)
        ]
