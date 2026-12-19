from pathlib import Path
def native(source,name):
    if name=='M2-LL':
        import base64,tiktoken
        from transformers.convert_slow_tokenizer import TikTokenConverter
        ranks={base64.b64decode(k):int(v) for k,v in (s.split() for s in (Path(source)/'tokenizer.model').read_bytes().splitlines())}
        assert set(ranks.values())==set(range(128000))
        tok=tiktoken.Encoding(name='llama3',mergeable_ranks=ranks,special_tokens={},pat_str=TikTokenConverter().pattern)
        return tok.encode_ordinary,128009
    from sentencepiece import SentencePieceProcessor
    tok=SentencePieceProcessor(model_file=str(Path(source)/'tokenizer.model'))
    return tok.encode,0
