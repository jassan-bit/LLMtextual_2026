# Cambios con relación a E3.17

- Se cotejaron los commits, fuentes históricas y manifiesto de E3.17. Se conserva su carpeta completa.
- Se verificaron los tres artefactos oficiales mínimos. Se añadió renderizado local y comprobación de la envoltura completa. Una prueba detectó que el texto libre «hello» podía admitir el sufijo A/B. Se corrigió el validador y se mantuvo la prueba.
- Se añadió selección de la última posición válida por máscara, control del prefijo y registro de masa logarítmica.
- Se añadieron un diario local con autenticación, recuperación, simulador de gasto, bloqueo independiente del JSON y pruebas integrales.
- Las pruebas previas que escribían tablas ahora se ejecutan mediante un adaptador de pruebas con un directorio temporal.
- Se calcularon de nuevo las proyecciones de gasto con las entradas observables. No se ha autorizado presupuesto.
- Se ejecutaron todas las celdas de los dos notebooks en procesos separados de IPython. El intento inicial con nbclient no logró iniciar el kernel local. Los archivos publicados no guardan salidas.
