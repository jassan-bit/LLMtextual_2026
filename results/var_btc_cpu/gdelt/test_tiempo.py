import tempfile
from validar_tiempo import fecha_mc, objetivo, entrada_mc, Path
def probar():
    assert fecha_mc('2025-01-01') is None
    assert fecha_mc('2025-01-01 12:00') is None
    assert fecha_mc('invalid') is None
    t=fecha_mc('2024-12-31T18:30:00-05:00')
    assert objetivo(t).strftime('%F')=='2025-01-01'
    assert objetivo(t,30).strftime('%F')=='2025-01-02'
    assert objetivo(fecha_mc('2025-01-01T00:00:00Z')).strftime('%F')=='2025-01-02'
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'prueba.csv'
        f.write_text('url,title,publish_date,indexed_date\nhttps://example.org/a,Bitcoin,2023-01-01,2024-12-31T18:30:00-05:00\nhttps://example.org/b,BTC,2023-01-01,\n')
        assert list(entrada_mc(f))==[(t,'example.org/a','bitcoin'),None]
    print('7 pruebas correctas')
if __name__=='__main__':probar()
