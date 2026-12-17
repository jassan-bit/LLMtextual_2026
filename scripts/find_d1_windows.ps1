# Local metadata search only. No file contents, network calls or key exports.
param([string[]]$Folders = @("$HOME\Downloads","$HOME\Documents","$HOME\Desktop","$HOME\.local\share\llmtextual"))
$keys = @('A.key','B.key','link.key')
$errorsFound = @()
$found = foreach ($folder in $Folders) {
    if (Test-Path -LiteralPath $folder -PathType Container) {
        Get-ChildItem -LiteralPath $folder -File -Force -Recurse -ErrorAction SilentlyContinue -ErrorVariable +errorsFound |
          Where-Object { ($keys -contains $_.Name) -or ($_.Name -match '(?i)(d1.*(recuper|recover|respaldo|wrap|custod)|(recuper|recover|respaldo|wrap|custod).*d1)') }
    }
}
foreach ($name in $keys) {
    $number = @($found | Where-Object { $_.Name -eq $name }).Count
    Write-Output "$name = $number"
}
Write-Output ("Otros posibles respaldos = " + @($found | Where-Object { $keys -notcontains $_.Name }).Count)
Write-Output ("Errores de acceso = " + $errorsFound.Count)
Write-Output "Solo nombres. No enviar archivos, rutas, contrasenas ni claves."
