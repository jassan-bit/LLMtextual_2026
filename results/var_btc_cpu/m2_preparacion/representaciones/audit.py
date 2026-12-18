"""Inspección local de cabecera y huellas. No importa torch ni carga un modelo."""
from pathlib import Path
import hashlib, json, struct, sys

def inspect(folder):
    root = Path(folder)
    config = root / 'config.json'
    weights = root / 'model.safetensors'
    cfg = json.loads(config.read_bytes())
    checksums = {}
    for path, expected in [
        (config, '98d2ff8cc47488d08a2b0b3acf4eb99ef210779b42bd48605f6b8e36acdbf670'),
        (weights, 'dd924a11b4c220f385b51ffa522daea7c9f3d850e31b162bb5661df483c6d3ee')
    ]:
        with path.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        if digest != expected:
            raise ValueError(path.name)
        checksums[path.name] = digest
    with weights.open('rb') as f:
        size, = struct.unpack('<Q', f.read(8))
        tensors = json.loads(f.read(size))
    tensors.pop('__metadata__', None)
    layers = {int(k.split('.')[2]) for k in tensors if k.startswith('model.layers.')}
    d = cfg['hidden_size']
    if (layers != set(range(cfg['num_hidden_layers'])) or
        tensors['model.embed_tokens.weight']['shape'] != [cfg['vocab_size'], d] or
        tensors['model.norm.weight']['shape'] != [d]):
        raise ValueError('Incompatibilidad de dimensiones')
    return dict(sha256=checksums, tensors=len(tensors), blocks=len(layers), width=d,
                dtype=tensors['model.embed_tokens.weight']['dtype'],
                heads=cfg['num_attention_heads'], kv_heads=cfg['num_key_value_heads'],
                vocab=cfg['vocab_size'], architecture=cfg['architectures'][0])

if __name__ == '__main__':
    print(json.dumps(inspect(sys.argv[1]), indent=2))
