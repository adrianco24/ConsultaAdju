import csv
import json
import os
from datetime import datetime

print("=" * 60)
print("CONVERTIDOR DE CSVs - MODO OSCURO INCLUIDO")
print("=" * 60)

def detectar_codificacion(archivo):
    codificaciones = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    for codif in codificaciones:
        try:
            with open(archivo, 'r', encoding=codif) as f:
                f.read()
                return codif
        except:
            continue
    return 'utf-8'

def es_menor_merito(candidato, actual):
    if candidato['cant_aprobadas'] < actual['cant_aprobadas']:
        return True
    if candidato['cant_aprobadas'] > actual['cant_aprobadas']:
        return False
    if candidato['promedio'] < actual['promedio'] - 0.005:
        return True
    if candidato['promedio'] > actual['promedio'] + 0.005:
        return False
    return candidato['anio_ingreso'] > actual['anio_ingreso']

def calcular_ultimos_adjudicados(inscripciones_data):
    ultimos = {}
    for insc in inscripciones_data:
        if insc['estado'] != 'Aceptada':
            continue
        clave = f"{insc['actividades']}|{insc['comision']}"
        candidato = {
            'dni': insc['dni'],
            'apellido_nombre': insc['apellido_nombre'],
            'cant_aprobadas': insc['cant_aprobadas'],
            'promedio': insc['promedio'],
            'anio_ingreso': insc['anio_ingreso']
        }
        if clave not in ultimos or es_menor_merito(candidato, ultimos[clave]):
            ultimos[clave] = candidato
    return ultimos

# Leer inscripciones.csv
print("\n1. Leyendo inscripciones.csv...")
inscripciones_data = []
inscripciones_por_alumno = {}
materias_comisiones = {}

if os.path.exists('inscripciones.csv'):
    codif2 = detectar_codificacion('inscripciones.csv')
    with open('inscripciones.csv', 'r', encoding=codif2) as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            try:
                dni = int(row['dni'])
                materia = row['actividades'].strip()
                comision = row['comision'].strip()
                estado = row.get('estado', '').strip()
                
                if materia not in materias_comisiones:
                    materias_comisiones[materia] = set()
                materias_comisiones[materia].add(comision)
                
                inscripcion = {
                    'dni': dni,
                    'apellido_nombre': row.get('apellido_y_nombre', ''),
                    'actividades': materia,
                    'comision': comision,
                    'estado': estado,
                    'descripcion_rechazo': row.get('motivo_rechazo', row.get('descripcion_rechazo', '')).strip(),
                    'materia_superpuesta': row.get('materia_superpuesta', '').strip(),
                    'cant_aprobadas': int(row.get('cant_aprobadas', 0) or 0),
                    'promedio': float(str(row.get('promedio', '0')).replace(',', '.')),
                    'anio_ingreso': int(row.get('anio_ingreso', 0) or 0)
                }
                inscripciones_data.append(inscripcion)
                
                clave_alumno = f"{dni}|{materia}"
                if clave_alumno not in inscripciones_por_alumno:
                    inscripciones_por_alumno[clave_alumno] = []
                inscripciones_por_alumno[clave_alumno].append(inscripcion)
            except Exception as e:
                pass

for materia in materias_comisiones:
    materias_comisiones[materia] = sorted(list(materias_comisiones[materia]))

ultimos_adjudicados = calcular_ultimos_adjudicados(inscripciones_data)
print(f"  ✅ Calculados {len(ultimos_adjudicados)} últimos adjudicados por comisión")

print(f"  ✅ Leídos {len(inscripciones_data)} inscripciones")
print(f"  ✅ {len(materias_comisiones)} materias")

# Generar opciones
materias_lista = sorted(list(materias_comisiones.keys()))
materias_datalist = '\n'.join([f'<option value="{m}">' for m in materias_lista])
comisiones_por_materia_json = json.dumps(materias_comisiones, ensure_ascii=False)

print("\n3. Generando consulta.html con modo oscuro...")

with open('consulta.html', 'w', encoding='utf-8') as f:
    f.write('''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Consulta de Adjudicación</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        /* Variables para temas */
        :root {
            --bg-gradient-start: #1e3c72;
            --bg-gradient-end: #2a5298;
            --container-bg: white;
            --text-primary: #333;
            --text-secondary: #666;
            --border-color: #e0e0e0;
            --info-bg: #f0f4f8;
            --info-text: #555;
            --badge-bg: #1e3c72;
            --badge-text: white;
            --input-bg: white;
            --input-border: #e0e0e0;
            --button-bg: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            --aceptado-bg: #e8f5e9;
            --rechazado-bg: #fff3e0;
            --no-inscripto-bg: #ffebee;
            --info-comision-bg: #e3f2fd;
            --motivo-bg: rgba(0,0,0,0.04);
            --codigo-bg: #263238;
            --codigo-text: white;
            --aviso-text: #999;
        }
        
        body.dark {
            --bg-gradient-start: #0d1b2a;
            --bg-gradient-end: #1b263b;
            --container-bg: #1e1e2f;
            --text-primary: #e0e0e0;
            --text-secondary: #aaa;
            --border-color: #333;
            --info-bg: #2a2a3d;
            --info-text: #ccc;
            --badge-bg: #4a6fa5;
            --badge-text: white;
            --input-bg: #2d2d3f;
            --input-border: #444;
            --button-bg: linear-gradient(135deg, #4a6fa5 0%, #3a5a8c 100%);
            --aceptado-bg: #1a3a1a;
            --rechazado-bg: #3a2a1a;
            --no-inscripto-bg: #3a1a1a;
            --info-comision-bg: #1a2a3a;
            --motivo-bg: rgba(255,255,255,0.08);
            --codigo-bg: #0d1b2a;
            --codigo-text: #e0e0e0;
            --aviso-text: #777;
        }
        
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, var(--bg-gradient-start) 0%, var(--bg-gradient-end) 100%);
            min-height: 100vh;
            padding: 20px;
            transition: all 0.3s ease;
        }
        
        .container {
            max-width: 750px;
            margin: 0 auto;
            background: var(--container-bg);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
        }
        
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            flex-wrap: wrap;
            gap: 15px;
        }
        
        h1 { color: var(--text-primary); margin-bottom: 0; }
        
        .theme-toggle {
            background: var(--button-bg);
            border: none;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            cursor: pointer;
            font-size: 14px;
            width: auto;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }
        
        .theme-toggle:hover { transform: translateY(-2px); }
        
        .subtitulo { color: var(--text-secondary); margin-bottom: 30px; font-size: 14px; }
        .campo { margin-bottom: 20px; }
        label { display: block; margin-bottom: 8px; font-weight: 600; color: var(--text-primary); }
        input, select {
            width: 100%;
            padding: 12px;
            border: 2px solid var(--input-border);
            border-radius: 10px;
            font-size: 16px;
            background: var(--input-bg);
            color: var(--text-primary);
        }
        input:focus, select:focus { outline: none; border-color: var(--badge-bg); }
        button {
            width: 100%;
            padding: 14px;
            background: var(--button-bg);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
        }
        button:hover { transform: translateY(-2px); transition: 0.2s; }
        .btn-revision {
            background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
            margin-top: 15px;
        }
        .btn-revision:hover { background: linear-gradient(135deg, #f57c00 0%, #e65100 100%); }
        .btn-copiar {
            background: #607d8b;
            margin-left: 10px;
            padding: 4px 12px;
            font-size: 12px;
            width: auto;
            display: inline-block;
        }
        .btn-copiar:hover { background: #455a64; transform: none; }
        .resultado {
            margin-top: 30px;
            padding: 20px;
            border-radius: 10px;
            display: none;
        }
        .resultado.mostrar { display: block; animation: fadeIn 0.5s; }
        @keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
        .aceptado { background: var(--aceptado-bg); border-left: 4px solid #4caf50; }
        .rechazado { background: var(--rechazado-bg); border-left: 4px solid #ff9800; }
        .no-inscripto { background: var(--no-inscripto-bg); border-left: 4px solid #f44336; }
        .info-comision { background: var(--info-comision-bg); border-left: 4px solid #2196f3; }
        .error { background: var(--no-inscripto-bg); border-left: 4px solid #e91e63; }
        .motivo, .datos-alumno { 
            background: var(--motivo-bg); 
            padding: 12px; 
            border-radius: 8px; 
            margin: 12px 0;
            color: var(--text-primary);
        }
        .codigo-consulta {
            background: var(--codigo-bg);
            color: var(--codigo-text);
            padding: 12px;
            border-radius: 8px;
            text-align: center;
            font-family: monospace;
            font-size: 16px;
            letter-spacing: 1px;
            margin: 15px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        .codigo-consulta span {
            font-size: 12px;
            opacity: 0.8;
        }
        .codigo-consulta .codigo-texto {
            font-size: 18px;
            font-weight: bold;
        }
        .loading { text-align: center; padding: 20px; display: none; }
        .cargando {
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid var(--badge-bg);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .info { 
            background: var(--info-bg); 
            padding: 12px; 
            border-radius: 10px; 
            margin-bottom: 20px; 
            font-size: 12px; 
            text-align: center;
            color: var(--info-text);
        }
        .badge { 
            background: var(--badge-bg); 
            color: var(--badge-text); 
            padding: 2px 8px; 
            border-radius: 12px; 
            font-size: 11px; 
            margin-left: 5px;
        }
        hr { margin: 15px 0; border: none; border-top: 1px solid var(--border-color); }
        .comparacion { 
            display: flex; 
            justify-content: space-between; 
            gap: 15px;
            margin: 15px 0;
        }
        .comparacion div {
            flex: 1;
            padding: 10px;
            border-radius: 8px;
            text-align: center;
            color: var(--text-primary);
        }
        .tu-merito { background: #e3f2fd; }
        body.dark .tu-merito { background: #1a3a5a; }
        .corte { background: #fff3e0; }
        body.dark .corte { background: #5a3a1a; }
        .numero { font-size: 24px; font-weight: bold; }
        .buscador-materia { position: relative; }
        .aviso-archivo {
            font-size: 11px;
            text-align: center;
            margin-top: 20px;
            color: var(--aviso-text);
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📋 Consulta de Adjudicación</h1>
            <button class="theme-toggle" onclick="toggleTheme()" id="themeToggle">🌙 Modo oscuro</button>
        </div>
        <div class="subtitulo">Ingresá tu DNI, materia y comisión para saber tu situación</div>
        <div class="info">
            📁 Datos actualizados - ''' + datetime.now().strftime("%d/%m/%Y %H:%M") + '''
            <span class="badge">''' + str(len(ultimos_adjudicados)) + ''' comisiones con corte</span>
            <span class="badge">''' + str(len(inscripciones_data)) + ''' inscripciones</span>
        </div>
        <form id="consultaForm">
            <div class="campo">
                <label>📄 DNI</label>
                <input type="number" id="dni" placeholder="Ej: 33456789" required>
            </div>
            <div class="campo buscador-materia">
                <label>📚 Materia (buscador)</label>
                <input type="text" id="materiaInput" list="materiasList" placeholder="Escribí el código o nombre..." autocomplete="off">
                <datalist id="materiasList">
                    ''' + materias_datalist + '''
                </datalist>
            </div>
            <div class="campo">
                <label>🏫 Comisión</label>
                <select id="comision" required disabled>
                    <option value="">Primero seleccioná una materia</option>
                </select>
            </div>
            <button type="submit">🔍 Consultar</button>
        </form>
        <div class="loading" id="loading"><div class="cargando"></div><p>Consultando...</p></div>
        <div class="resultado" id="resultado"></div>
        <div class="aviso-archivo">
            💡 En caso de igual mérito con el último adjudicado, se generará un código único para tu reclamo.
        </div>
    </div>

    <script>
        const comisionesPorMateria = ''' + comisiones_por_materia_json + ''';
        const ultimosAdjudicados = ''' + json.dumps(ultimos_adjudicados, ensure_ascii=False) + ''';
        const inscripcionesPorAlumno = ''' + json.dumps(inscripciones_por_alumno, ensure_ascii=False) + ''';
        
        const materiaInput = document.getElementById('materiaInput');
        const comisionSelect = document.getElementById('comision');
        const dniInput = document.getElementById('dni');
        const form = document.getElementById('consultaForm');
        const resultadoDiv = document.getElementById('resultado');
        const loadingDiv = document.getElementById('loading');
        
        let ultimaRevision = null;
        
        // Tema oscuro
        function toggleTheme() {
            const body = document.body;
            const themeToggle = document.getElementById('themeToggle');
            if (body.classList.contains('dark')) {
                body.classList.remove('dark');
                themeToggle.innerHTML = '🌙 Modo oscuro';
                localStorage.setItem('theme', 'light');
            } else {
                body.classList.add('dark');
                themeToggle.innerHTML = '☀️ Modo claro';
                localStorage.setItem('theme', 'dark');
            }
        }
        
        // Cargar tema guardado
        const savedTheme = localStorage.getItem('theme');
        if (savedTheme === 'dark') {
            document.body.classList.add('dark');
            document.getElementById('themeToggle').innerHTML = '☀️ Modo claro';
        }
        
        function generarCodigo(dni, materia, comision) {
            const fecha = new Date();
            const timestamp = fecha.getFullYear() + 
                String(fecha.getMonth() + 1).padStart(2, '0') + 
                String(fecha.getDate()).padStart(2, '0') + 
                String(fecha.getHours()).padStart(2, '0') + 
                String(fecha.getMinutes()).padStart(2, '0') + 
                String(fecha.getSeconds()).padStart(2, '0');
            const hash = Math.random().toString(36).substring(2, 8).toUpperCase();
            return `REV-${timestamp}-${hash}`;
        }
        
        function copiarCodigo(codigo) {
            navigator.clipboard.writeText(codigo).then(function() {
                const btn = event.target;
                const originalText = btn.textContent;
                btn.textContent = '✅ Copiado!';
                setTimeout(function() {
                    btn.textContent = originalText;
                }, 2000);
            });
        }
        
        function actualizarComisiones() {
            const materiaSeleccionada = materiaInput.value.trim();
            const comisiones = comisionesPorMateria[materiaSeleccionada] || [];
            
            comisionSelect.innerHTML = '<option value="">Seleccioná una comisión</option>';
            
            if (comisiones.length === 0) {
                comisionSelect.disabled = true;
                comisionSelect.innerHTML = '<option value="">No hay comisiones para esta materia</option>';
            } else {
                comisionSelect.disabled = false;
                comisiones.forEach(function(com) {
                    const option = document.createElement('option');
                    option.value = com;
                    option.textContent = com;
                    comisionSelect.appendChild(option);
                });
            }
        }
        
        materiaInput.addEventListener('change', actualizarComisiones);
        materiaInput.addEventListener('input', function() {
            const materia = this.value.trim();
            if (!comisionesPorMateria[materia]) {
                comisionSelect.disabled = true;
                comisionSelect.innerHTML = '<option value="">Seleccioná una materia válida</option>';
            }
        });
        
        function solicitarRevision() {
            if (!ultimaRevision) return;
            const datos = ultimaRevision;
            const cuerpo = "CÓDIGO DE CONSULTA: " + datos.codigo + "\\n\\n" +
                "DATOS DEL ALUMNO:\\n" +
                "DNI: " + datos.dni + "\\n" +
                "Materia: " + datos.materia + "\\n" +
                "Comisión consultada: " + datos.comision + "\\n" +
                "Materias aprobadas: " + datos.cantMaterias + "\\n" +
                "Promedio: " + datos.promedio + "\\n\\n" +
                "DATOS DEL ÚLTIMO ADJUDICADO:\\n" +
                "Materias aprobadas: " + datos.corteMaterias + "\\n" +
                "Promedio: " + datos.cortePromedio + "\\n\\n" +
                "Motivo: El alumno tiene EXACTAMENTE el mismo mérito que el último adjudicado.\\n" +
                "Se solicita revisión del caso por posible desempate por orden alfabético u otro criterio.\\n\\n" +
                "Fecha de consulta: " + new Date().toLocaleString() + "\\n\\n" +
                "--\\nEste mensaje fue generado automáticamente desde el sistema de consulta de adjudicación.\\n" +
                "El código de consulta es único y debe ser referenciado en cualquier comunicación.";
            
            window.location.href = "mailto:departamento.alumnos@facultad.edu.ar?subject=Revisi%C3%B3n de Adjudicaci%C3%B3n - " + encodeURIComponent(datos.codigo) + "&body=" + encodeURIComponent(cuerpo);
        }
        
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const dni = parseInt(dniInput.value);
            const materia = materiaInput.value.trim();
            const comision = comisionSelect.value;
            
            if (!dni || isNaN(dni)) {
                mostrarError('Ingresá un DNI válido');
                return;
            }
            if (!materia || !comisionesPorMateria[materia]) {
                mostrarError('Seleccioná una materia válida de la lista');
                return;
            }
            if (!comision) {
                mostrarError('Seleccioná una comisión');
                return;
            }
            
            loadingDiv.style.display = 'block';
            resultadoDiv.classList.remove('mostrar');
            
            setTimeout(function() {
                const respuesta = consultar(dni, materia, comision);
                loadingDiv.style.display = 'none';
                resultadoDiv.innerHTML = respuesta.html;
                resultadoDiv.className = 'resultado mostrar ' + respuesta.tipo;
                
                if (respuesta.datosRevision) {
                    ultimaRevision = respuesta.datosRevision;
                }
            }, 200);
        });
        
        function getInscripcionesDeAlumno(dni, materia) {
            const clave = dni + "|" + materia;
            return inscripcionesPorAlumno[clave] || [];
        }
        
        function getUltimoAdjudicado(materia, comision) {
            const clave = materia + "|" + comision;
            return ultimosAdjudicados[clave] || null;
        }
        
        function consultar(dni, materia, comision) {
            const inscripcionesAlumno = getInscripcionesDeAlumno(dni, materia);
            
            if (inscripcionesAlumno.length === 0) {
                return {
                    tipo: 'no-inscripto',
                    html: '<h3>❌ No te inscribiste en esta materia</h3>' +
                        '<p><strong>Materia:</strong> ' + materia + '</p>' +
                        '<div class="motivo">No registramos tu inscripción en <strong>' + materia + '</strong> para ninguna comisión.</div>'
                };
            }
            
            const inscripcionEstaComision = inscripcionesAlumno.find(function(i) { return i.comision === comision; });
            
            if (!inscripcionEstaComision) {
                const otrasComisiones = inscripcionesAlumno.map(function(i) { return i.comision; }).join(', ');
                const aceptadoEnOtra = inscripcionesAlumno.find(function(i) { return i.estado === "Aceptado"; });
                
                if (aceptadoEnOtra) {
                    return {
                        tipo: 'info-comision',
                        html: '<h3>ℹ️ Ya te adjudicaron esta materia en otra comisión</h3>' +
                            '<p><strong>Materia:</strong> ' + materia + '</p>' +
                            '<div class="motivo"><strong>✅ Te adjudicaron la materia en la comisión: ' + aceptadoEnOtra.comision + '</strong></div>' +
                            '<p>📌 La consulta es por la comisión <strong>' + comision + '</strong>, pero ya tenés lugar en la comisión <strong>' + aceptadoEnOtra.comision + '</strong>.</p>'
                    };
                }
                
                return {
                    tipo: 'no-inscripto',
                    html: '<h3>❌ No te inscribiste en la comisión ' + comision + '</h3>' +
                        '<p><strong>Materia:</strong> ' + materia + '</p>' +
                        '<div class="motivo"><strong>📋 El alumno está inscripto en otra comisión</strong><br>' +
                        'Te inscribiste en: <strong>' + otrasComisiones + '</strong></div>' +
                        '<p>📌 Seleccioná la comisión en la que te anotaste.</p>'
                };
            }
            
            const ultimo = getUltimoAdjudicado(materia, comision);
            
            if (inscripcionEstaComision.estado === "Aceptada") {
                return {
                    tipo: 'aceptada',
                    html: '<h3>✅ ¡Felicitaciones! Te adjudicaron la materia</h3>' +
                        '<p><strong>Materia:</strong> ' + materia + '</p>' +
                        '<p><strong>Comisión:</strong> ' + comision + '</p>' +
                        '<div class="datos-alumno">' +
                        '<strong>📊 Tus datos:</strong><br>' +
                        '📚 ' + inscripcionEstaComision.cant_aprobadas + ' materias<br>' +
                        '📈 Promedio: ' + inscripcionEstaComision.promedio +
                        '</div>'
                };
            }
            
            if (ultimo) {
                const esMismoMerito = (inscripcionEstaComision.cant_aprobadas === ultimo.cant_aprobadas) && 
                    (Math.abs(inscripcionEstaComision.promedio - ultimo.promedio) < 0.01);
                
                let motivoTexto = inscripcionEstaComision.descripcion_rechazo;
                let botonHtml = '';
                let codigoHtml = '';
                let datosRev = null;
                
                if (esMismoMerito) {
                    const codigo = generarCodigo(dni, materia, comision);
                    motivoTexto = '⚠️ CASO LÍMITE: Tienes EXACTAMENTE el mismo mérito que el último alumno adjudicado. Es posible que el desempate se haya realizado por orden alfabético u otro criterio administrativo.';
                    botonHtml = '<button class="btn-revision" onclick="solicitarRevision()">📧 Solicitar revisión del caso</button>';
                    codigoHtml = '<div class="codigo-consulta">' +
                        '<span>🔑 CÓDIGO ÚNICO DE CONSULTA (guardalo para tu reclamo)</span>' +
                        '<div><span class="codigo-texto">' + codigo + '</span>' +
                        '<button class="btn-copiar" onclick="copiarCodigo(\\'' + codigo + '\\')">📋 Copiar</button></div>' +
                        '</div>';
                    datosRev = {
                        codigo: codigo,
                        dni: dni,
                        materia: materia,
                        comision: comision,
                        cantMaterias: inscripcionEstaComision.cant_aprobadas,
                        promedio: inscripcionEstaComision.promedio,
                        corteMaterias: ultimo.cant_aprobadas,
                        cortePromedio: ultimo.promedio
                    };
                } else if (motivoTexto && motivoTexto.toLowerCase().indexOf('superposicion') !== -1 && inscripcionEstaComision.materia_superpuesta) {
                    const materiasSup = inscripcionEstaComision.materia_superpuesta;
                    motivoTexto = motivoTexto + '<br><br>🔀 <strong>Materias en conflicto horario:</strong><br><span style=\\"font-size:0.9em;color:#d84315;\\">' + materiasSup.split('/').map(function(m) { return '• ' + m.trim(); }).join('<br>') + '</span>';
                } else if (!motivoTexto) {
                    if (inscripcionEstaComision.cant_aprobadas < ultimo.cant_aprobadas) {
                        motivoTexto = 'Tienes ' + inscripcionEstaComision.cant_aprobadas + ' materias aprobadas, pero el último alumno adjudicado tiene ' + ultimo.cant_aprobadas + ' materias. No alcanzaste el orden de mérito.';
                    } else if (inscripcionEstaComision.cant_aprobadas === ultimo.cant_aprobadas && inscripcionEstaComision.promedio < ultimo.promedio) {
                        motivoTexto = 'Tienes la misma cantidad de materias (' + inscripcionEstaComision.cant_aprobadas + ') que el último adjudicado, pero tu promedio (' + inscripcionEstaComision.promedio + ') es menor al corte (' + ultimo.promedio + ').';
                    } else {
                        motivoTexto = 'Tienes ' + inscripcionEstaComision.cant_aprobadas + ' materias y promedio ' + inscripcionEstaComision.promedio + ', pero el último adjudicado tiene ' + ultimo.cant_aprobadas + ' materias y promedio ' + ultimo.promedio + '.';
                    }
                }
                
                return {
                    tipo: 'rechazado',
                    datosRevision: datosRev,
                    html: codigoHtml +
                        '<h3>⚠️ No te adjudicaron ' + materia + ' - Comisión ' + comision + '</h3>' +
                        '<div class="comparacion">' +
                        '<div class="tu-merito"><strong>📊 TUS DATOS</strong><br>' +
                        '<span class="numero">' + inscripcionEstaComision.cant_aprobadas + '</span> materias<br>' +
                        '<span class="numero">' + inscripcionEstaComision.promedio + '</span> promedio</div>' +
                        '<div class="corte"><strong>🎯 ÚLTIMO ADJUDICADO</strong><br>' +
                        '<span class="numero">' + ultimo.cant_aprobadas + '</span> materias<br>' +
                        '<span class="numero">' + ultimo.promedio + '</span> promedio</div>' +
                        '</div>' +
                        '<div class="motivo"><strong>📋 Motivo:</strong><br>' + motivoTexto + '</div>' +
                        botonHtml +
                        '<hr><p><strong>📌 ¿Cómo se adjudica?</strong><br>Primero por cantidad de materias, luego por promedio.</p>'
                };
            }
            
            return {
                tipo: 'rechazado',
                html: '<h3>⚠️ No te adjudicaron la materia</h3>' +
                    '<p><strong>Materia:</strong> ' + materia + ' - Comisión ' + comision + '</p>' +
                    '<div class="datos-alumno">📚 ' + inscripcionEstaComision.cant_aprobadas + ' materias | 📈 Promedio: ' + inscripcionEstaComision.promedio + '</div>' +
                    '<div class="motivo">' + (function() { var m = inscripcionEstaComision.descripcion_rechazo || "Consultá con el Departamento de Alumnos."; if (inscripcionEstaComision.descripcion_rechazo && inscripcionEstaComision.descripcion_rechazo.toLowerCase().indexOf("superposicion") !== -1 && inscripcionEstaComision.materia_superpuesta) { m += "<br><br>🔀 <strong>Materias en conflicto horario:</strong><br><span style=\\"font-size:0.9em;color:#d84315;\\">" + inscripcionEstaComision.materia_superpuesta.split("/").map(function(s) { return "• " + s.trim(); }).join("<br>") + "</span>"; } return m; })() + '</div>'
            };
        }
        
        function mostrarError(mensaje) {
            resultadoDiv.innerHTML = '<h3>❌ Error</h3><p>' + mensaje + '</p>';
            resultadoDiv.className = 'resultado mostrar error';
            setTimeout(function() {
                resultadoDiv.classList.remove('mostrar');
            }, 3000);
        }
        
        actualizarComisiones();
    </script>
</body>
</html>''')

print("\n✅ consulta.html generado correctamente")
print("\n" * 60)
print("¡LISTO! Abrí consulta.html en el navegador")
print("\n📌 Modo oscuro incluido:")
print("   🌙 Botón en la esquina superior derecha para cambiar tema")
print("   💾 La preferencia se guarda automáticamente")
print("   🎨 Todos los colores se adaptan al tema seleccionado")