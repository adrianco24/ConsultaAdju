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
el mismo promedio que el último adjudicado de la comisión, el sistema guarda la
consulta y muestra un **código único de consulta**.

1. Anotá el código o usá el botón **Copiar**, si está disponible en tu navegador.
2. Enviá **solo el código** al personal responsable por el canal oficial
   informado por la facultad.

**Importante:** generar o copiar el código no envía automáticamente un reclamo.
Para guardar un código, la página debe abrirse desde el servidor; al abrir
directamente el archivo HTML esta función no estará disponible y mostrará un
mensaje de error. Los códigos de la versión anterior no pueden recuperarse
porque no se guardaban.

## 8. Cerrar sesión

Al finalizar, seleccioná **Cerrar sesión**, especialmente si usás una computadora
compartida.

## 9. Actualización para el personal responsable

El archivo debe ser un CSV separado por comas y contener al menos estas columnas:
   `legajo`, `actividades`, `comision`, `estado`, `apellido_y_nombre`,
   `cant_aprobadas`, `promedio` y `anio_ingreso`.
Si está disponible, incluí `descripcion_rechazo` para mostrar el motivo
informado en el archivo. Usá el legajo completo, incluidos los ceros iniciales.

Para actualizar desde la vista administrativa:

1. Iniciá el servidor local y accedé como administrador, como se explica en la
   sección siguiente.
2. En **Actualizar adjudicación**, seleccioná el CSV y presioná **Cargar y
   actualizar**. Confirmá que querés reemplazar el archivo anterior.
3. Esperá el mensaje de confirmación. El sistema valida los datos, reemplaza el
   CSV anterior y regenera las páginas de consulta sin reiniciar el servidor.
4. Probá algunas consultas con datos autorizados. Las personas que ya tenían la
   página abierta deben recargarla para ver los nuevos datos.

Si el CSV está vacío o contiene errores, el sistema informa el problema y
conserva el archivo y los resultados anteriores. Los códigos de revisión ya
guardados se mantienen, con los datos que tenían al generarse.

Como alternativa, podés reemplazar `adjudicacion.csv` manualmente y ejecutar
`python .\login.py` desde la carpeta del sistema. En ese caso, reiniciá el
servidor para que cargue los nuevos resultados. La generación sobrescribe
`consulta.html` e `index.html`.

### Privacidad y publicación

El DNI no se utiliza para ingresar, pero la página contiene los datos de
consulta en el navegador. Además, el usuario y la contraseña del alumno son el
mismo legajo. Por lo tanto, **el acceso actual no garantiza la privacidad de los
datos**: otras personas pueden inspeccionar la información o ingresar con un
legajo que conozcan. La configuración de Docker es solo para una prueba con
datos ficticios y no debe usarse como solución de producción. Antes de publicar datos sensibles se necesita
autenticación segura, consultas protegidas en el servidor, HTTPS y una revisión
de seguridad.

## 10. Prueba local de administración

Esta versión funciona **solo en la misma computadora** donde se ejecuta el
servidor. No permite todavía que alumnos remotos accedan por internet.

1. Abrí PowerShell en la carpeta del sistema. Con Python instalado, prepará el
   entorno e instalá las dependencias:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

2. Configurá la contraseña administrativa de forma privada en esa terminal,
   sin escribirla en los archivos del proyecto:

   ```powershell
   $env:ADMIN_PASSWORD = Read-Host "Contraseña de administrador"
   ```

   El texto ingresado se verá en esa consola. Para una instalación real,
   establecé una contraseña nueva y segura por un mecanismo de configuración
   secreto; una contraseña compartida previamente no debe considerarse privada.
3. Iniciá el servidor y mantené abierta la terminal:

   ```powershell
   .\.venv\Scripts\python.exe .\servidor.py
   ```

4. Abrí `http://127.0.0.1:5000/` para consultar como alumno. Para generar un
   código, consultá una comisión con igual cantidad de materias aprobadas y
   promedio que el último adjudicado.
5. Abrí `http://127.0.0.1:5000/admin`, ingresá con el usuario `admin` y la
   contraseña configurada en el paso 2, pegá el código y seleccioná **Buscar**.
   Se muestran los datos guardados al generar el código, incluidos los del
   último adjudicado. En esa misma pantalla podés actualizar el CSV.
   Cerrá la sesión al terminar.
6. Para detener el servidor, presioná `Ctrl+C` en la terminal.

Los códigos nuevos se guardan en `revisiones.sqlite3` y permanecen disponibles
tras reiniciar el servidor. Protegé y respaldá ese archivo: contiene datos
personales. No lo compartas ni lo subas al repositorio. Si se pierde, no podrán
recuperarse los códigos guardados allí. Los códigos emitidos antes de esta
funcionalidad no están en la base.

## 11. Prueba pública con Docker Compose

**Solo para pruebas con datos ficticios.** No cargues el CSV real ni datos
personales, aunque el sitio use HTTPS: la información del alumno sigue estando
disponible en el navegador y el legajo es su propia contraseña. Esta imagen no
está lista para producción. La contraseña administrativa compartida
anteriormente debe considerarse comprometida; utilizá una nueva y exclusiva para
la prueba.

### Requisitos

- Un servidor Linux con Docker y Docker Compose.
- Un dominio propio apuntando a la IP pública del servidor, con los puertos
  TCP 80 y 443 accesibles. Caddy obtiene y renueva el certificado HTTPS.
- Los archivos del proyecto en el servidor. El contexto de construcción excluye
  el CSV real, la base y las páginas generadas; la imagen incluye únicamente
  `datos_prueba.csv`, con alumnos ficticios.

### Iniciar

1. En el servidor, dentro de la carpeta del proyecto, creá un archivo `.env`
   privado con estas dos variables. Usá un dominio real y una contraseña nueva,
   larga y aleatoria; no copies estas palabras como valores reales:

   ```text
   APP_DOMAIN=ejemplo.tu-dominio.edu
   ADMIN_PASSWORD=REEMPLAZAR_POR_UNA_CONTRASENA_ALEATORIA
   ```

   Restringí el acceso al archivo (por ejemplo, `chmod 600 .env`) y no lo
   compartas ni lo subas al repositorio. La contraseña también está disponible
   para administradores del servidor mediante la configuración del contenedor.
2. Construí e iniciá los servicios:

   ```sh
   docker compose up -d --build
   docker compose ps
   docker compose logs --tail=50
   ```

3. Abrí `https://TU-DOMINIO/` y probá con usuario y contraseña `000002`, la
   materia **Materia de prueba** y la comisión **A1**. Es un caso ficticio de
   igual mérito que debe generar un código.
4. Abrí `https://TU-DOMINIO/admin`, ingresá con el usuario `admin` y la
   contraseña definida en `.env`; buscá el código. Desde allí también podés
   cargar otro CSV **exclusivamente ficticio**.

El servidor de aplicación no expone su puerto al exterior: recibe tráfico
mediante Caddy. La configuración usa una sola instancia de la aplicación; no
escales el servicio ni agregues otro proxy sin adaptar las sesiones, los datos
en memoria y la configuración de confianza del proxy. El dominio y HTTPS deben
estar operativos para poder acceder correctamente.

El volumen `datos` guarda el último CSV, las páginas generadas y los códigos.
Los volúmenes de Caddy conservan sus certificados. Reiniciar o recrear los
contenedores no borra los volúmenes; eliminarlos sí puede destruir los datos.
Si se sube un CSV de prueba desde administración, la página abierta por los
alumnos debe recargarse. Respaldá los volúmenes antes de cualquier operación
que pudiera eliminarlos. Si modificás los archivos del proyecto, volvé a
ejecutar `docker compose up -d --build`.

Para detener los contenedores sin eliminar los volúmenes:

```sh
docker compose down
```
