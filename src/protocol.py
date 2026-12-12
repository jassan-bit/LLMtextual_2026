"""Emit the same design in three formats. Run after locking input manifests."""
from .common import *
import yaml
if __name__=='__main__':
    mods=read(PRO/'models.csv')
    plan={
     'id':'BTC-E1-EXTRACT-20261212-v1','fecha':'2026-12-12','version':'1.0 · propuesta anterior a inferencia',
     'autor':'Jassan Alberto Arteta Chavarro','tutor':'Lihki Rubio Ortega, sin atribución de aprobación',
     'base_git':'652a874a28561a88ae99ff8011daed72632c2c89',
     'estado':'Registro interno de diseño. Falta revisión del instrumento, acceso a dos referentes, adjudicación independiente y cierre de revisiones de inferencia.',
     'exposicion_previa':'Se examinaron metadatos y cobertura 2025–2026 y el diagnóstico histórico 2013–2022. El EDA de 2023–2024, los tiempos y la potencia son exploratorios. No existe puntuación de LLM de la reserva.',
     'pregunta':'¿Cuánto difiere la extracción de cinco grados con evidencia suficiente entre tres referentes congelados en familias nuevas?',
     'alcance':'Documentos financieros BTC completos en inglés. Muestra temporal disponible de Bitcoin Optech, 2023–2024 para desarrollo, 2025 principal y enero a agosto de 2026 adicional. Otros géneros separados.',
     'riesgo_critico':'Impago o cierre omitido y solvencia inventada. Revisar por separado C3 y L3.',
     'unidades':'Versión por dimensión. La misma versión se evalúa con cada método. Emparejar por familia de evento, con historia como agrupación provisional.',
     'tarea':'6.3 extracción de eventos y relaciones con 6.1, 6.4 y 6.5 auxiliares.',
     'referencias':dict(zip(mods.id[:3],mods.model_id[:3])),
     'candidatos_E2':dict(zip(mods.id[3:],mods.model_id[3:])),
     'primaria':'Maximizar media de S, de 0 a 1, según sección 6 del artículo. Igual peso a NE válido y a grado exacto con cita literal y respaldo ciego. Cada dimensión pesa 1/5. Si falta un estrato no es estimable.',
     'secundarias':['F1 de tuplas y evaluabilidad','MAE ordinal condicionado y cobertura','kappa lineal','exactitud conjunta','validez, contradicción y fidelidad de cita','latencia p95 y costo por mil'],
     'empate':'Costo por documento, latencia p95, identificador en orden natural.',
     'delta':0.02,'sensibilidad':[.01,.02,.03,.05],
     'justificacion':'Dos puntos de S son dos puntos medios de éxito balanceado. No equivalen a dinero ni a dos aciertos brutos por cada cien noticias. Validar con costo de revisión y error de severidad antes del cierre.',
     'pares_E1':['B1-B2','B1-B3','B2-B3'],'hipotesis':'Bilateral por par. H0 diferencia poblacional de S igual a cero. H1 diferencia distinta de cero. Comunicar dirección y diferencia absoluta en puntos, y diferencia firmada.',
     'inferencia':'10.000 remuestreos emparejados de familias, recalcular razones. IC percentil bilateral 95 % por contraste. Prueba centrada bilateral, Holm sobre los tres p. Si hay una réplica sin soporte, informar la frecuencia y dejar el contraste sin confirmar.',
     'sensibilidad_dependencia':'Con dependencia temporal usar familias ordenadas en bloques circulares de cuatro historias y sensibilidad 2 y 8. Si no hay soporte o bloques suficientes declarar resultado exploratorio. Permutar sistemas dentro de familia solo bajo intercambiabilidad y sin dependencia entre familias.',
     'etapas':'E2 selecciona en validación, sin abrir reservas. E3 contrasta separadamente contra 14 rivales según sección 8. Abrir un conjunto para E1 exige retirar su carácter independiente para iteraciones. Conservar la reserva conjunta hasta congelar las tres etapas o captar muestra nueva.',
     'alpha':.05,'nivel_IC':.95,'replicas':10000,'semilla':1701,
     'potencia':'Meta 80 %. Simulación ilustrativa con 25 % de familias numéricas, cinco dimensiones dependientes y discordancia 20 %. Para dos puntos, aproximación de 6.976 familias y comprobación de 7.325. Reestimar tras piloto independiente, sin consultar prueba. No es tamaño definitivo.',
     'particion':'Primera versión admisible inglesa. Fit hasta junio de 2024 para ajuste, julio a octubre de 2024 para validación, Cal original en noviembre y diciembre para calibración. Excluir fechas fuera de cohorte. Familia previa nunca vuelve a entrar. Si se descubre un evento compartido excluirlo del contraste independiente, registrar impacto y no introducir versiones futuras en ajuste.',
     'reserva':'Los cinco archivos en protocol/splits fijan listas documentales. Mantener cerrados los juicios de 2025 y 2026. Revisar identidad de eventos antes de abrirlos.',
     'exclusiones':'Sin permiso, sin cuerpo íntegro, sin primera disponibilidad UTC, idioma distinto, revisiones o grupo ya visto. No excluir errores de predicción.',
     'anotacion':'Cinco casos de práctica y cuarenta de doble lectura con juicios separados, adjudicación ciega y archivo del desacuerdo. Fuera de la prueba final.',
     'abstencion':'NE exige motivo. 0 exige respaldo positivo. Sin noticias no hay observación. Un fallo estructural local puntúa cero en su dimensión, fallo global en las cinco. Conservar salida sin reparar.',
     'configuracion':'Prompt v2 sin ejemplos ni recuperación. Plantilla propia, Granite con sistema fijo. Pesos congelados y decodificación voraz, EOS o reserva de 1.024. Una corrida principal. Sensibilidad de repetición separada. Ventanas comunes por oración con una de solapamiento, deduplicación por ID. Sin reintentos selectivos.',
     'software':'Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, transformers 4.57.3. Ver requirements-eda.txt.',
     'hardware':'EDA en CPU AMD EPYC 9V74, Linux x86_64. Acelerador y precisión de inferencia por fijar. No se cargaron pesos.',
     'presupuesto':'Cero llamadas de pago. Como escenario, 172 ventanas de desarrollo para 100 cuerpos y 1.024 tokens de salida por ventana y modelo. Revalidar al disponer de los cinco tokenizadores pendientes. Registrar tokens, tiempo de acelerador, memoria y revisión humana.',
     'cambios':'Toda modificación posterior exige fecha, responsable, causa, etapa afectada y repetición de las comparaciones alteradas. Ver methodology_log.md.',
     'sha256':{str(p.relative_to(ROOT)):digest(p) for p in [PRO/x for x in ['input_hashes.sha256','models.csv','rubrica_v2.md','prompt_v2.txt','extraction.schema.json','tokenizers.csv','split_manifest.csv']]+sorted(SPL.glob('*.csv'))}
    }
    js(PRO/'preregistration.json',plan)
    (PRO/'preregistration.yaml').write_text(yaml.safe_dump(plan,allow_unicode=True,sort_keys=False,width=114))
    md='# Prerregistro interno de la extracción textual\n\n'
    for k,v in plan.items():
        md+='## '+k.replace('_',' ').capitalize()+'\n\n'
        if isinstance(v,dict):md+='\n'.join('- **'+str(j)+'** · '+str(t) for j,t in v.items())
        else:md+=', '.join(map(str,v)) if isinstance(v,list) else str(v)
        md+='\n\n'
    (PRO/'preregistration.md').write_text(md)

