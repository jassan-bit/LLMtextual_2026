"""Control local de primer uso para Colab. Ninguna clave en el código ni en la salida.

Antes del primer uso, verificar que no hay índice ni historial de la campaña.
Si hay un índice, recuperar la clave original desde la copia de seguridad.
Ejecutar en la misma sesión que el cuaderno oficial de V3.1 con GENERAR en False.
"""

KEY_NAME = 'E1_ARCHIVE_KEY'

_WIDGET = r"""
<section id="e1init" style="padding:14px;border:1px solid #8b9aab;border-radius:12px;font:15px/1.45 system-ui">
  <b>V3.1 · Primera configuración de E1_ARCHIVE_KEY</b>
  <p>Usa este control solo si todavía no hay un índice. Si ya existe, recupera la clave original.</p>
  <button id="create" type="button" draggable="true" style="user-select:none;cursor:grab;background:#164d83;color:white;border:0;border-radius:6px;padding:12px 14px">Arrastrar clave a Value</button>
  <p role="status" id="notice">Preparando el control local…</p>
  <small>Arrastra solo al campo Value de E1_ARCHIVE_KEY. Activa su acceso y conserva una copia en tu gestor privado.</small>
</section>
<script>
;(() => {
  const root = document.getElementById("e1init")
  const button = root.querySelector("#create")
  const status = message => { root.querySelector("#notice").textContent = message }
  let used = false
  button.addEventListener("dragstart", e => {
    if (!e.isTrusted || !window.isSecureContext || !e.dataTransfer || used) {
      e.preventDefault()
      return
    }
    const b = new Uint8Array(32)
    try {
      crypto.getRandomValues(b)
      if (new Set(b).size < 16) throw new Error()
      e.dataTransfer.effectAllowed = "copy"
      e.dataTransfer.setData("text/plain", Array.from(b, x => x.toString(16).padStart(2,"0")).join(""))
      used = true
      status("Suelta solo en el campo privado. Comprueba el guardado antes de continuar.")
    } catch (_) {
      e.preventDefault()
      status("Transferencia cancelada. Verifica la fila de Secretos.")
    } finally {
      b.fill(0)
    }
  })
  button.addEventListener("dragend", () => {
    if (used) {
      button.disabled = true
      status("Confirma que Colab guardó el secreto y que su acceso está activo.")
    }
  })
  status("Listo. El arrastre genera una sola clave en el navegador.")
})()
</script>
"""


def preparar(userdata, *, archivo_nuevo=False, generar=True):
    """Solo muestra el generador para un archivo nuevo y un secreto ausente."""
    if archivo_nuevo is not True or generar is not False:
        raise RuntimeError('Confirma que el archivo es nuevo y desactiva la generación.')
    try:
        userdata.get(KEY_NAME)
    except userdata.SecretNotFoundError:
        return _WIDGET
    except Exception:
        raise RuntimeError('No se pudo verificar el secreto. Revisa el acceso sin sustituirlo.') from None
    raise RuntimeError('Ya existe E1_ARCHIVE_KEY. Conserva su valor original.')


def mostrar(*, archivo_nuevo=False, generar=True):
    from google.colab import userdata
    from IPython.display import HTML, display
    display(HTML(preparar(userdata, archivo_nuevo=archivo_nuevo, generar=generar)))
