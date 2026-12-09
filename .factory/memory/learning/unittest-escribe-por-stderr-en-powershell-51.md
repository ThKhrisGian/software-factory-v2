---
type: learning
title: "unittest-escribe-por-stderr-en-powershell-51"
id: learning-unittest-escribe-por-stderr-en-powershell-51
date: 2026-12-08
status: accepted
---

`python -m unittest` escribe su salida por stderr. En PowerShell 5.1 eso sale envuelto en `System.Management.Automation.RemoteException` (o `NativeCommandError`), aunque la suite pase.

Comprobacion: `python -m unittest -v; echo $LASTEXITCODE` -> el exit code es 0 y la linea `OK` esta ahi, pero la consola muestra un error.

Por que importa: un script que mire el texto de error creera que la suite fallo cuando ha pasado. Hay que mirar el exit code y la linea `OK`.
