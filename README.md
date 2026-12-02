# Consulta Adju



## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

* [Create](https://docs.gitlab.com/user/project/repository/web_editor/#create-a-file) or [upload](https://docs.gitlab.com/user/project/repository/web_editor/#upload-a-file) files
* [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://hub.unne.edu.ar/acorrea/consulta-adju.git
git branch -M main
git push -uf origin main
```

## Paso 1

```
Actualizar el archivo `adjudicacion.csv` correspondiente a la adjudicación.
Debe ser un CSV separado por comas con la columna `legajo`, además de los datos
de materia, comisión, estado y mérito.
```

## Paso 2

Ejecutar  python .\login.py

## Paso 3
Para probar la consulta y la búsqueda administrativa de códigos, seguir la
sección **Prueba local de administración** del [instructivo](INSTRUCTIVO.md).
El usuario y la contraseña del alumno son el legajo completo.

También se incluye una configuración con Docker Compose para una **prueba con
datos ficticios**. Consultá la sección de Docker del [instructivo](INSTRUCTIVO.md).

**Importante:** la página contiene datos en el navegador y la contraseña del
alumno coincide con el legajo; esto no protege la información. No publicar
datos reales ni usar esta versión como sistema de producción.
