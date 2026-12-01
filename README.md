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
Abrir `consulta.html` o publicar `index.html`. El usuario y la contraseña son el
legajo completo, tal como figura en el archivo.

**Importante:** la página es estática y contiene los datos de las consultas en
el navegador. Como la contraseña coincide con el legajo, este acceso no protege
la información frente a otras personas. Para garantizar la privacidad se necesita
autenticación y consultas en un servidor.
