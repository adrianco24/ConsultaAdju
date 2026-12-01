# Instructivo del sistema de consulta de adjudicación

## 1. ¿Para qué sirve?

El sistema permite consultar el resultado de las inscripciones a materias y
comisiones incluidas en la última publicación. También muestra estadísticas
personales y, cuando hay información disponible, los datos de mérito del último
alumno adjudicado en una comisión.

El sistema **muestra resultados previamente cargados**: no realiza inscripciones
ni modifica adjudicaciones.

## 2. Ingreso al sistema

1. Abrí el enlace de consulta provisto por la facultad o el archivo
   `consulta.html` en un navegador.
2. En **Legajo (usuario)**, ingresá tu legajo completo.
3. En **Contraseña (legajo)**, ingresá nuevamente tu legajo completo.
4. Seleccioná **Ingresar**.

Si tu legajo comienza con ceros, ingresalos también. No es necesario ingresar el DNI.
Si el sistema indica que el legajo no está registrado, verificá que esté escrito
correctamente y consultá con el Departamento de Alumnos si el problema continúa.

## 3. Pantalla principal

Después de ingresar, vas a ver tu nombre y legajo, junto con **Mis estadísticas**:

- **Materias inscriptas:** cantidad de materias distintas en las que tenés registros.
- **Materias adjudicadas:** cantidad de materias distintas con al menos una
  comisión adjudicada.
- **Tasa de éxito:** porcentaje de materias adjudicadas sobre materias inscriptas.

La fecha y hora que aparecen en la página corresponden al momento en que se
generó la publicación, no necesariamente al momento en que se actualizaron los
datos originales.

## 4. Buscar una materia

En **Filtrar materias**, podés elegir:

- **Inscripto:** muestra las materias con registros de inscripción, incluidas
  adjudicadas, rechazadas y otras que aparecen como pendientes.
- **Adjudicada:** muestra las materias con al menos una comisión adjudicada.
- **Rechazada:** muestra las materias con registros rechazados y sin una
  comisión adjudicada.

Seleccioná una materia de la lista para cargarla en el formulario de consulta.
Si tenés una comisión adjudicada para esa materia, se selecciona automáticamente.
También podés buscar una materia por su código o nombre y elegirla entre las
opciones.

## 5. Consultar una comisión

1. En la sección **Consulta**, seleccioná una materia válida.
2. Elegí la **Comisión** que querés consultar.
3. Presioná **Consultar**. El botón se habilita cuando se seleccionan una
   materia válida y una comisión.
4. Leé el resultado que aparece debajo del formulario.

## 6. Interpretar el resultado

- **Adjudicada:** se informa que obtuviste lugar en la comisión consultada y se
  muestran tus materias aprobadas y tu promedio.
- **Rechazada:** se muestra el motivo disponible. Cuando existe un último
  adjudicado para esa comisión, también se comparan las materias aprobadas y el
  promedio. Si ambos tienen la misma cantidad de materias y tu promedio es
  menor, la comparación lo indica.
- **Adjudicada en otra comisión:** aparece cuando no tenés inscripción en la
  comisión consultada y obtuviste lugar en otra comisión de la misma materia.
- **Sin inscripción:** el sistema puede indicar que no registra una inscripción
  para la materia o la comisión seleccionada.

Cuando está disponible, el botón **Ver detalle del último adjudicado** muestra
su nombre, materias aprobadas, promedio y año de ingreso. Para cerrar la ventana
de detalle, usá **Cerrar**, la cruz o la tecla Escape.

La página informa como criterios la cantidad de materias aprobadas y el promedio.
El detalle también menciona el año de ingreso como criterio de desempate. La
sección **Límite de adjudicación por alumno** indica un máximo de cuatro materias.
Ante dudas sobre los criterios o el resultado, consultá con el Departamento de
Alumnos.

## 7. Solicitar una revisión

Si una inscripción no aceptada tiene la misma cantidad de materias aprobadas y
el mismo promedio que el último adjudicado de la comisión, el resultado muestra
un **código único de consulta** y la opción **Solicitar revisión del caso**.

1. Anotá el código o usá el botón **Copiar**, si está disponible en tu navegador.
2. Seleccioná **Solicitar revisión del caso**. Se intentará abrir la aplicación
   de correo con un mensaje preparado.
3. Revisá el destinatario y el contenido antes de enviar el correo. Si no se abre
   una aplicación de correo, comunicá el código, tu legajo, materia y comisión
   por el canal oficial informado por la facultad.

**Importante:** generar o copiar el código no envía automáticamente un reclamo.
En la versión actual el destinatario configurado es una dirección de ejemplo;
debe verificarse y corregirse antes de usar esta función.

## 8. Cerrar sesión

Al finalizar, seleccioná **Cerrar sesión**, especialmente si usás una computadora
compartida.

## 9. Actualización para el personal responsable

1. Colocá el nuevo archivo `adjudicacion.csv` en la carpeta del sistema. Debe ser
   un CSV separado por comas y contener al menos estas columnas:
   `legajo`, `actividades`, `comision`, `estado`, `apellido_y_nombre`,
   `cant_aprobadas`, `promedio` y `anio_ingreso`.
2. Si está disponible, incluí `descripcion_rechazo` para mostrar el motivo
   informado en el archivo. Usá el legajo completo, incluidos los ceros iniciales.
3. Con Python instalado, abrí una terminal en la carpeta del sistema y ejecutá:

   ```powershell
   python .\login.py
   ```

4. Comprobá que el programa finalice correctamente y revisá los totales
   informados. Se generan `consulta.html` e `index.html`; si existe `logo.png`,
   también se actualiza `logo_unne.png`.
5. Abrí `consulta.html` y probá el ingreso y algunas consultas con datos
   autorizados. Para publicar la página, utilizá `index.html` junto con
   `logo_unne.png`.

Si el programa informa que falta el archivo, que faltan columnas o que hay un
error en una línea, corregí el CSV y volvé a ejecutar el generador. La
generación sobrescribe las páginas existentes.

### Privacidad y publicación

El DNI no se utiliza para ingresar, pero la página es estática y contiene los
datos de consulta en el navegador. Además, el usuario y la contraseña son el
mismo legajo. Por lo tanto, **el acceso actual no garantiza la privacidad de los
datos**: otras personas pueden inspeccionar la información o ingresar con un
legajo que conozcan. Antes de publicar información sensible, evaluá implementar
autenticación segura y consultas en un servidor.

El botón de revisión está configurado en `login.py` con la dirección de ejemplo
`departamento.alumnos@facultad.edu.ar`. El personal responsable debe reemplazarla
por la dirección oficial y regenerar las páginas antes de ofrecer esa función.
