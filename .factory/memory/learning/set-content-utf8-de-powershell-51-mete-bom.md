---
type: learning
title: "set-content-utf8-de-powershell-51-mete-bom"
id: learning-set-content-utf8-de-powershell-51-mete-bom
date: 2026-12-08
status: accepted
---

`Set-Content -Encoding UTF8` de PowerShell 5.1 mete BOM (3 bytes `EF BB BF`) al principio del fichero.

Al escribir con eso un fichero de texto, el BOM se queda pegado al contenido. Si el BOM cae justo delante de una linea que importa (`repo:` en un brief, un `import` en un .py, el titulo de una card), rompe lo que pretendia: el orquestador no ve la linea `repo:` y cree que el encargo no dice donde esta el repo.

Escribir con `[System.IO.File]::WriteAllText($ruta, $texto, (New-Object System.Text.UTF8Encoding($false)))`, o con Python.

Comprobacion: leer los tres primeros bytes del fichero y ver si son `239,187,191`.

Por que importa: es la trampa que mas veces ha mordido en esta sesion, y ocurre en cualquier repo nuevo: el learning es por proyecto, y este es del toolchain, no de un proyecto.
