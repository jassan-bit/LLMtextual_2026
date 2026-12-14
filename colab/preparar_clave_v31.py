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
  <button id="probe" type="button">Probar copia</button>
  <button id="create" type="button" style="background:#164d83;color:white;border:0;border-radius:6px;padding:9px 14px">Crear y copiar clave</button>
  <button id="clear" type="button">Reemplazar copia con texto neutro</button>
  <p role="status" id="notice">Preparando el control local…</p>
  <small>La copia pasa por el portapapeles. Guárdala en Secretos y en tu gestor privado. Evita el historial compartido.</small>
</section>
<script>
;(() => {
  const root = document.getElementById("e1init")
  const by = id => root.querySelector("#" + id)
  const status = message => { by("notice").textContent = message }
  async function copy(value) {
    let handled = false
    const transfer = event => {
      if (!event.isTrusted || !event.clipboardData) return
      event.preventDefault()
      event.clipboardData.setData("text/plain", value)
      handled = true
    }
    document.addEventListener("copy", transfer, {capture:true, once:true})
    try {
      if (document.execCommand("copy") && handled) return
    } catch (_) {
      // El navegador puede exigir la interfaz asíncrona.
    } finally {
      document.removeEventListener("copy", transfer, true)
    }
    await navigator.clipboard.writeText(value)
  }
  let made = false, busy = false
  async function act(id, event) {
    if (!event.isTrusted || busy || (made && id !== "clear")) return
    busy = true
    try {
      if (id === "create") {
        if (!window.isSecureContext) throw new Error()
        const b = new Uint8Array(32)
        try {
          crypto.getRandomValues(b)
          if (new Set(b).size < 16) throw new Error()
          await copy(Array.from(b, x => x.toString(16).padStart(2,"0")).join(""))
        } finally {
          b.fill(0)
        }
        made = true
        by("create").disabled = by("probe").disabled = true
        status("Copia lista. Pega en Value de E1_ARCHIVE_KEY y activa el acceso. Conserva una copia privada.")
      } else if (id === "probe") {
        await copy("E1-PRUEBA-SIN-CLAVE")
        status("Copia de prueba completada. Aún no se creó ninguna clave.")
      } else {
        await copy("E1")
        status("Se reemplazó la copia actual. Revisa el historial del portapapeles si está activo.")
      }
    } catch (_) {
      status("No se pudo confirmar la copia. No pegues nada.")
    } finally {
      busy = false
    }
  }
  for (const id of ["probe","create","clear"]) {
    by(id).addEventListener("click", e => act(id, e))
  }
  status("Listo para crear la clave una sola vez en este control.")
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
