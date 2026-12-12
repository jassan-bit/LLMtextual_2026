"""Field dictionary for all five source tables, without exporting individual texts."""
from .common import *
specs={
'corpus_btc_v1.csv':('versión','Clave de historia|Clave de versión|Colección|Tipo editorial|Medio que publicó|Plataforma agregadora|Distribuidor de la copia|Dirección de origen|Registro del agregador|Idioma declarado|Método de identificación lingüística|Título de referencia|Cuerpo conservado si procede|Contenido en el origen|Cuerpo íntegro verificado|Código de condiciones|Uso admisible según ficha|Fecha sin transformación|Día de publicación declarado|Publicación con hora UTC conocida|Zona de origen|Primer acceso comprobable a la versión|Tipo de prueba horaria|Calidad de la fecha|Localizador de la versión|Fuente de la traza|Primera medianoche posterior al acceso|Corte de la primera historia admisible|Vínculo con BTC|Identificador externo|Notas auxiliares|Longitud reportada en origen|Huella textual archivada|Familia entre periodos|Advertencias de uso'),
'cobertura_diaria_btc.csv':('día','Fecha objetivo|Cohorte original de pronóstico|Etapa temporal|Día anterior al objetivo|Frontera UTC excluida|Registro en inventario inicial|Registro en archivo v1|Historias publicadas según fecha declarada|Versiones por fecha declarada|Historias con fecha UTC verificada|Historias publicadas completas|Historias publicadas con permiso|Fuentes por día|Fuentes añadidas a día vacío|Hueco previo|Hueco restante|Cobertura recuperada tras filtros|Versiones con disponibilidad|Versiones con permiso y disponibilidad|Historias nuevas con traza|Historias nuevas admisibles|Historias con versión vista|Historias con permiso en ventana|Hay algún texto admisible|Hay primera historia admisible|Fuentes de historias nuevas con traza|Fuentes de historias nuevas con permiso'),
'fuentes_y_condiciones.csv':('colección','Identificador de colección|Editor de origen|Agregador|Distribuidor|Ruta de adquisición|Condiciones de uso|Resumen de restricciones|Contenido entregado|Criterio de corte|Modo de acceso|Nombre del archivo o localizador|Huella de descarga|Atribución requerida|Filas fuente|Versiones en el inventario|Historias representadas|Historias con cuerpo|Primer día declarado|Último día declarado'),
'anclas_historicas_btc.csv':('familia × señal','Familia histórica|Versión del pasaje|Grupo histórico|Fecha de fuente|Medio|Distribuidor|Descripción del hecho|Sujeto|Nexo con el activo|Localizador web|Idioma|Alcance de versión|Ubicación en la fuente|Ventana de evidencia|Tipo de recorte|Huella del recorte|Código M C L R U|Señal evaluada|Grado provisional|Fundamento de la lectura|Procedencia del juicio'),
'Noticias_Bitcoin_CryptoPanic.csv':('registro externo','Identificador de la captura|Hora sin convertir a UTC|Titular de referencia|Dominio del medio|Localizador original|Página de agregación|Activos identificados')}
def run():
    rows=[]
    for file,(unit,desc) in specs.items():
        d=read(RAW/file);assert len(d.columns)==len(desc.split('|'))
        for name,meaning in zip(d.columns,desc.split('|')):
            s=d[name];z=s[s.ne('')]; unique=sorted(z.astype(str).unique()) if z.nunique()<16 else []
            numeric=pd.api.types.is_numeric_dtype(z)
            kind='entero' if numeric else 'categoría' if unique else 'cadena'
            vals=', '.join(unique) if unique and max(map(len,unique),default=0)<40 and sum(map(len,unique))<130 and not name.startswith('url') else 'texto o identificador'
            if numeric and not unique:vals=f'{z.min()} a {z.max()}'
            if 'sha256' in name:kind='huella';vals='SHA-256 según proveedor'
            if name.startswith(('fecha','desde_','hasta_','corte_','primera_disponibilidad','publicado_en','objetivo_nueva','dia_publicacion','dia_informacion')):
                kind='fecha/hora';vals='marca de origen o UTC explícito'
            use='trazabilidad'
            tx='Conservar original'
            if 'texto_entregado'==name:use='longitud y NLP autorizado';tx='vista normalizada separada'
            if name=='titular':use='referencia, entrada solo si autorizada'
            if 'id_' in name or name=='idioma':use='agrupación y control'
            if name=='nivel':use='diagnóstico anterior';tx='ordinal con NE separado'
            if name.startswith('primera_disponibilidad'):use='elegibilidad';tx='día UTC siguiente'
            if unit=='día':use='auditoría temporal'
            rows.append(dict(tabla=file,variable=name,tipo=kind,dimension=f'{len(s)} × 1',descripcion=meaning,unidad=unit,
                dominio=vals,faltantes=s.eq('').sum(),transformacion=tx,uso=use))
    save(rows,PRO/'data_dictionary.csv')
if __name__=='__main__':run()

