@echo off
rem Compila el parcheador con el .NET Framework que trae Windows. No hay que instalar nada.
cd /d "%~dp0"
"%WINDIR%\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /codepage:65001 /optimize /target:winexe /platform:anycpu /win32icon:icono.ico /resource:fondo.png,fondo.png /resource:icono.ico,icono.ico /r:System.IO.Compression.dll /r:System.IO.Compression.FileSystem.dll "/out:..\Parchear (Windows).exe" Parcheador.cs
