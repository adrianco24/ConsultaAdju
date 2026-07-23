import csv
import json
import os
import shutil
from datetime import datetime

print("=" * 60)
print("CONVERTIDOR DE CSVs - SISTEMA DE CONSULTA DE ADJUDICACIÓN")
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
    """True si candidato tiene menor mérito (es el corte) que actual."""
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
    """Calcula el último adjudicado por materia|comisión desde inscripciones aceptadas."""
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
alumnos_validos = set()
datos_alumnos = {}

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
                apellido_nombre = row.get('apellido_y_nombre', '')
                
                alumnos_validos.add(dni)
                
                if dni not in datos_alumnos:
                    datos_alumnos[dni] = {
                        'apellido_nombre': apellido_nombre,
                        'dni': dni
                    }
                
                if materia not in materias_comisiones:
                    materias_comisiones[materia] = set()
                materias_comisiones[materia].add(comision)
                
                inscripcion = {
                    'dni': dni,
                    'apellido_nombre': apellido_nombre,
                    'actividades': materia,
                    'comision': comision,
                    'estado': estado,
                    'descripcion_rechazo': row.get('descripcion_rechazo', '').strip(),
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

# Calcular estadísticas por alumno
estadisticas_alumnos = {}
for dni in alumnos_validos:
    materias_del_alumno = set()
    materias_adjudicadas = set()
    
    for clave, inscs in inscripciones_por_alumno.items():
        if clave.startswith(str(dni) + "|"):
            for insc in inscs:
                materia = insc['actividades']
                materias_del_alumno.add(materia)
                if insc['estado'] == 'Aceptada':
                    materias_adjudicadas.add(materia)
    
    total_materias = len(materias_del_alumno)
    adjudicadas = len(materias_adjudicadas)
    
    estadisticas_alumnos[dni] = {
        'materias_inscriptas': total_materias,
        'materias_adjudicadas': adjudicadas,
        'tasa_exito': round(adjudicadas / total_materias * 100, 1) if total_materias > 0 else 0
    }

print(f"  ✅ Leídos {len(inscripciones_data)} inscripciones")
print(f"  ✅ {len(materias_comisiones)} materias")
print(f"  ✅ {len(alumnos_validos)} alumnos registrados en el sistema")

# Generar opciones
materias_lista = sorted(list(materias_comisiones.keys()))
materias_datalist = '\n'.join([f'<option value="{m}">' for m in materias_lista])
comisiones_por_materia_json = json.dumps(materias_comisiones, ensure_ascii=False)
alumnos_validos_json = json.dumps(list(alumnos_validos), ensure_ascii=False)
datos_alumnos_json = json.dumps(datos_alumnos, ensure_ascii=False)
inscripciones_por_alumno_json = json.dumps(inscripciones_por_alumno, ensure_ascii=False)
estadisticas_alumnos_json = json.dumps(estadisticas_alumnos, ensure_ascii=False)
ultimos_adjudicados_json = json.dumps(ultimos_adjudicados, ensure_ascii=False)

print("\n3. Generando consulta.html...")

# Copiar logo.png si existe
if os.path.exists('logo.png'):
    shutil.copy('logo.png', 'logo_unne.png')
    print("  ✅ Logo copiado como 'logo_unne.png'")
else:
    print("  ⚠️ No se encontró logo.png")

with open('consulta.html', 'w', encoding='utf-8') as f:
    f.write('''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Consulta de Adjudicación - Facultad de Derecho UNNE</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        :root {
            --bg-gradient-start: #1e3c72;
            --bg-gradient-end: #2a5298;
            --container-bg: white;
            --text-primary: #333;
            --text-secondary: #666;
            --border-color: #e0e0e0;
            --info-bg: #f0f4f8;
            --badge-bg: #1e3c72;
            --badge-text: white;
            --button-bg: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
            --aceptada-bg: #e8f5e9;
            --rechazada-bg: #fff3e0;
            --no-inscripto-bg: #ffebee;
            --info-comision-bg: #e3f2fd;
            --motivo-bg: rgba(0,0,0,0.04);
            --codigo-bg: #263238;
            --codigo-text: white;
            --aviso-text: #999;
            --error-bg: #ffebee;
            --error-border: #f44336;
            --error-text: #c62828;
            --estadisticas-bg: #e8eaf6;
        }
        
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, var(--bg-gradient-start) 0%, var(--bg-gradient-end) 100%);
            min-height: 100vh;
            padding: 20px;
            transition: all 0.3s ease;
        }
        
        .container {
            max-width: 1000px;
            margin: 0 auto;
            background: var(--container-bg);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 25px;
            flex-wrap: wrap;
            gap: 15px;
            border-bottom: 2px solid var(--border-color);
            padding-bottom: 15px;
        }
        
        .logo-titulo {
            display: flex;
            align-items: center;
            gap: 15px;
            flex-wrap: wrap;
        }
        
        .logo-titulo img {
            height: 70px;
            object-fit: contain;
        }
        
        .titulos h1 {
            margin: 0;
            font-size: 1.3rem;
            color: var(--text-primary);
        }
        
        .titulos .subtitulo-facultad {
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-top: 5px;
        }
        
        .logout-btn {
            background: #607d8b;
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
        
        .logout-btn:hover { background: #455a64; }
        
        .login-box {
            background: var(--info-bg);
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            margin-bottom: 20px;
        }
        
        .login-box h2 {
            margin-bottom: 20px;
            color: var(--text-primary);
        }
        
        .login-box .campo {
            margin-bottom: 20px;
            text-align: left;
        }
        
        .login-box label {
            color: var(--text-primary);
        }
        
        .error-mensaje {
            background: var(--error-bg);
            border-left: 4px solid var(--error-border);
            padding: 12px;
            border-radius: 8px;
            margin-bottom: 20px;
            display: none;
            color: var(--error-text);
        }
        
        .info-alumno {
            background: var(--info-bg);
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            display: none;
            color: var(--text-primary);
        }
        
        .estadisticas-alumno {
            background: var(--estadisticas-bg);
            padding: 15px;
            border-radius: 10px;
            margin-bottom: 20px;
            display: none;
        }
        
        .estadisticas-grid {
            display: flex;
            gap: 15px;
            justify-content: center;
            flex-wrap: wrap;
            margin-top: 10px;
        }
        
        .estadistica-card {
            text-align: center;
            padding: 10px 20px;
            background: var(--container-bg);
            border-radius: 10px;
            min-width: 120px;
        }
        
        .estadistica-numero {
            font-size: 28px;
            font-weight: bold;
            color: var(--badge-bg);
        }
        
        .estadistica-label {
            font-size: 12px;
            color: var(--text-secondary);
            margin-top: 5px;
        }
        
        .subtitulo {
            color: var(--text-secondary);
            margin-bottom: 30px;
            font-size: 14px;
        }
        
        .campo {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            font-weight: 600;
            color: var(--text-primary);
        }
        
        input, select {
            width: 100%;
            padding: 12px;
            border: 2px solid var(--border-color);
            border-radius: 10px;
            font-size: 16px;
            background: var(--input-bg, white);
            color: var(--text-primary);
        }
        
        input:focus, select:focus {
            outline: none;
            border-color: var(--badge-bg);
        }
        
        #consultaForm button[type="submit"]:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }
        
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
            transition: all 0.2s ease;
        }
        
        button:hover:not(:disabled) {
            transform: translateY(-2px);
        }
        
        .btn-revision {
            background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
            margin-top: 15px;
        }
        
        .btn-detalle {
            background: linear-gradient(135deg, #2196f3 0%, #1976d2 100%);
            margin-top: 0;
            flex: 1;
        }
        
        .btn-copiar {
            background: #607d8b;
            margin-left: 10px;
            padding: 4px 12px;
            font-size: 12px;
            width: auto;
            display: inline-block;
        }
        
        .resultado {
            margin-top: 30px;
            padding: 20px;
            border-radius: 10px;
            display: none;
        }
        
        .resultado.mostrar {
            display: block;
            animation: fadeIn 0.5s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        
        .aceptada {
            background: var(--aceptada-bg);
            border-left: 4px solid #4caf50;
        }
        
        .rechazada {
            background: var(--rechazada-bg);
            border-left: 4px solid #ff9800;
        }
        
        .no-inscripto {
            background: var(--no-inscripto-bg);
            border-left: 4px solid #f44336;
        }
        
        .info-comision {
            background: var(--info-comision-bg);
            border-left: 4px solid #2196f3;
        }
        
        .error {
            background: var(--error-bg);
            border-left: 4px solid var(--error-border);
        }
        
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
            margin: 15px 0;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
        }
        
        .loading {
            text-align: center;
            padding: 20px;
            display: none;
        }
        
        .cargando {
            width: 40px;
            height: 40px;
            border: 4px solid #f3f3f3;
            border-top: 4px solid var(--badge-bg);
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .info {
            background: var(--info-bg);
            padding: 12px;
            border-radius: 10px;
            margin-bottom: 20px;
            font-size: 12px;
            text-align: center;
            color: var(--info-text, #555);
        }
        
        .consulta-section {
            display: none;
        }
        
        .consulta-section.mostrar {
            display: block;
        }
        
        .materia-item {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 8px 12px;
            margin: 5px 0;
            border-radius: 8px;
            cursor: pointer;
            transition: all 0.2s ease;
            background: var(--motivo-bg);
        }
        
        .materia-item:hover {
            transform: translateX(5px);
            background: var(--info-bg);
        }
        
        .materia-nombre {
            flex: 1;
            color: var(--text-primary);
        }
        
        .materia-indicador {
            font-size: 14px;
            margin-left: 10px;
        }
        
        .indicador-aceptada {
            color: #4caf50;
        }
        
        .indicador-rechazada {
            color: #f44336;
        }
        
        .indicador-pendiente {
            color: #ff9800;
        }
        
        .indicador-no-inscripto {
            color: #999;
        }
        
        .filtros-panel {
            background: var(--info-bg);
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
        }

        .consulta-panel {
            background: var(--info-bg);
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 20px;
            border: 1px solid var(--border-color);
        }

        .consulta-panel h3 {
            margin: 0 0 15px 0;
            color: var(--text-primary);
            font-size: 1rem;
        }
        
        .filtros-botones {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin-top: 10px;
        }
        
        .filtro-btn {
            background: var(--container-bg);
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            padding: 6px 12px;
            font-size: 12px;
            width: auto;
            cursor: pointer;
        }
        
        .filtro-btn.activo {
            background: var(--badge-bg);
            color: white;
            border-color: var(--badge-bg);
        }
        
        .filtro-btn:hover {
            transform: translateY(-1px);
        }
        
        .info-destacada {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin: 20px 0;
        }
        
        @media (max-width: 700px) {
            .info-destacada {
                grid-template-columns: 1fr;
            }
        }
        
        .info-card {
            background: linear-gradient(135deg, var(--info-bg) 0%, var(--container-bg) 100%);
            border-radius: 12px;
            border-left: 4px solid var(--badge-bg);
            overflow: hidden;
        }
        
        .info-card-warning {
            border-left-color: #ff9800;
            background: linear-gradient(135deg, rgba(255,152,0,0.1) 0%, var(--container-bg) 100%);
        }
        
        .info-card-header {
            display: flex;
            align-items: center;
            gap: 10px;
            padding: 12px 15px;
            background: rgba(0,0,0,0.03);
            border-bottom: 1px solid var(--border-color);
        }
        
        .info-icon {
            font-size: 24px;
        }
        
        .info-title {
            font-weight: bold;
            font-size: 1rem;
            color: var(--text-primary);
        }
        
        .info-card-body {
            padding: 15px;
            color: var(--text-primary);
        }
        
        .info-lista {
            margin: 0;
            padding-left: 20px;
        }
        
        .info-lista li {
            margin: 8px 0;
            line-height: 1.4;
        }
        
        .indicador-cupo {
            margin-top: 15px;
            padding: 12px;
            border-radius: 10px;
            text-align: center;
            font-weight: bold;
        }
        
        .indicador-cupo-ok {
            background: #e8f5e9;
            color: #2e7d32;
            border: 1px solid #4caf50;
        }
        
        .indicador-cupo-warning {
            background: #fff3e0;
            color: #e65100;
            border: 1px solid #ff9800;
        }
        
        .indicador-cupo-limit {
            background: #ffebee;
            color: #c62828;
            border: 1px solid #f44336;
        }
        
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 1000;
            justify-content: center;
            align-items: center;
            opacity: 0;
            transition: opacity 0.3s ease;
        }
        
        .modal.mostrar {
            display: flex;
            opacity: 1;
        }
        
        .modal-contenido {
            background: var(--container-bg);
            border-radius: 15px;
            max-width: 500px;
            width: 90%;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            animation: slideIn 0.3s ease;
        }
        
        @keyframes slideIn {
            from {
                transform: translateY(-50px);
                opacity: 0;
            }
            to {
                transform: translateY(0);
                opacity: 1;
            }
        }
        
        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 20px;
            border-bottom: 1px solid var(--border-color);
            color: var(--text-primary);
        }
        
        .modal-header h3 {
            margin: 0;
        }
        
        .modal-close {
            font-size: 28px;
            cursor: pointer;
            color: var(--text-secondary);
        }
        
        .modal-close:hover {
            color: var(--error-border);
        }
        
        .modal-body {
            padding: 20px;
            color: var(--text-primary);
        }
        
        .tabla-detalle {
            width: 100%;
            border-collapse: collapse;
        }
        
        .tabla-detalle td {
            padding: 10px 5px;
            border-bottom: 1px solid var(--border-color);
        }
        
        .modal-aviso {
            background: var(--info-bg);
            padding: 12px;
            border-radius: 8px;
            margin-top: 15px;
            font-size: 12px;
            color: var(--info-text, #555);
        }
        
        .modal-footer {
            padding: 15px 20px;
            border-top: 1px solid var(--border-color);
            text-align: right;
        }
        
        .modal-footer button {
            width: auto;
            padding: 8px 20px;
            background: var(--button-bg);
        }
        
        .botonera {
            display: flex;
            gap: 10px;
            margin-top: 15px;
            flex-wrap: wrap;
        }
        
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
        
        .tu-merito {
            background: #e3f2fd;
        }
        
        .corte {
            background: #fff3e0;
        }
        
        .numero {
            font-size: 24px;
            font-weight: bold;
        }
        
        hr {
            margin: 15px 0;
            border: none;
            border-top: 1px solid var(--border-color);
        }
        
        .aviso-archivo {
            font-size: 11px;
            text-align: center;
            margin-top: 20px;
            color: var(--aviso-text, #999);
        }
        
        @media (max-width: 600px) {
            .container {
                padding: 20px;
            }
            .logo-titulo img {
                height: 50px;
            }
            .titulos h1 {
                font-size: 1rem;
            }
            .comparacion {
                flex-direction: column;
            }
            .botonera {
                flex-direction: column;
            }
            .estadisticas-grid {
                flex-direction: column;
                align-items: center;
            }
            .estadistica-card {
                width: 100%;
            }
            .filtros-botones {
                flex-direction: column;
            }
            .filtro-btn {
                width: 100%;
                text-align: center;
            }
        }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <div class="logo-titulo">
            <img src="logo_unne.png" alt="Logo UNNE" onerror="this.style.display='none'">
            <div class="titulos">
                <h1>📋 Sistema de Consulta sobre Adjudicación de Cursos</h1>
                <div class="subtitulo-facultad">🏛️ Facultad de Derecho y Ciencias Sociales y Políticas - UNNE</div>
            </div>
        </div>
    </div>
    <div id="loginBox" class="login-box">
        <h2>🔐 Acceso al sistema</h2>
        <div class="error-mensaje" id="loginError"></div>
        <div class="campo">
            <label>📄 DNI (usuario)</label>
            <input type="number" id="loginDni" placeholder="Ej: 33456789" required>
        </div>
        <div class="campo">
            <label>🔑 Contraseña (últimos 6 dígitos del DNI)</label>
            <input type="password" id="loginPassword" placeholder="Ej: 456789" required>
            <small style="color: var(--text-secondary); display: block; margin-top: 5px;">Tu contraseña son los últimos 6 dígitos de tu DNI</small>
        </div>
        <button onclick="iniciarSesion()">🔓 Ingresar</button>
    </div>
    <div id="consultaSection" class="consulta-section">
        <div class="info-alumno" id="infoAlumno"></div>
        <div class="estadisticas-alumno" id="estadisticasAlumno">
            <div style="font-weight: bold; margin-bottom: 10px;">📊 Mis estadísticas</div>
            <div id="estadisticasContent" class="estadisticas-grid"></div>
        </div>
        <div class="subtitulo">Ingresá la materia y comisión para saber tu situación</div>
        <div class="info">📁 Datos actualizados - ''' + datetime.now().strftime("%d/%m/%Y %H:%M") + '''</div>
        <div class="filtros-panel"><h3>🔍 Filtrar materias</h3><div class="filtros-botones"><button class="filtro-btn activo" data-filtro="inscripto" onclick="setFiltro('inscripto')">📝 Inscripto</button><button class="filtro-btn" data-filtro="aceptada" onclick="setFiltro('aceptada')">✅ Adjudicada</button><button class="filtro-btn" data-filtro="rechazada" onclick="setFiltro('rechazada')">❌ Rechazada</button></div></div>
        <div class="campo"><label>📚 Materias que se Inscribio</label><div id="listaMaterias" style="max-height: 250px; overflow-y: auto; border: 1px solid var(--border-color); border-radius: 10px; padding: 5px;"></div></div>
        <div class="consulta-panel">
            <h3>Consulta</h3>
            <form id="consultaForm"><div class="campo buscador-materia"><label>📚 Materia</label><input type="text" id="materiaInput" list="materiasList" placeholder="Ej: DCHG-131 o Metodología..." autocomplete="off"><datalist id="materiasList">''' + materias_datalist + '''</datalist></div><div class="campo"><label>🏫 Comisión</label><select id="comision" required disabled><option value="">Primero seleccioná una materia</option></select></div><button type="submit" disabled>🔍 Consultar</button></form>
            <div class="loading" id="loading"><div class="cargando"></div><p>Consultando...</p></div>
            <div class="resultado" id="resultado"></div>
        </div>
        <div class="info-destacada"><div class="info-card"><div class="info-card-header"><span class="info-icon">📌</span><span class="info-title">¿Cómo se adjudican las materias?</span></div><div class="info-card-body"><ol class="info-lista"><li><strong>1° criterio:</strong> Mayor cantidad de materias aprobadas</li><li><strong>2° criterio:</strong> Mayor promedio de calificaciones</li></ol></div></div><div class="info-card info-card-warning"><div class="info-card-header"><span class="info-icon">⚠️</span><span class="info-title">Límite de adjudicación por alumno</span></div><div class="info-card-body"><p>📌 <strong>Cupo máximo: 4 (cuatro) materias por alumno</strong></p><p>Una vez alcanzado este límite, el alumno no podrá ser adjudicado en más materias, incluso si cumple con el orden de mérito. Las restantes serán rechazadas automáticamente.</p><div id="indicadorCupo" class="indicador-cupo" style="display: none;"></div></div></div></div>
        <div class="aviso-archivo">💡 En caso de igual mérito con el último adjudicado, se generará un código único para tu reclamo.</div><hr><button class="logout-btn" onclick="cerrarSesion()">🚪 Cerrar sesión</button>
    </div>
</div>
<script>
const comisionesPorMateria = ''' + comisiones_por_materia_json + ''';
const ultimosAdjudicados = ''' + ultimos_adjudicados_json + ''';
const inscripcionesPorAlumno = ''' + inscripciones_por_alumno_json + ''';
const alumnosValidos = new Set(''' + alumnos_validos_json + ''');
const datosAlumnos = ''' + datos_alumnos_json + ''';
const estadisticasAlumnos = ''' + estadisticas_alumnos_json + ''';
let usuarioActual = null, filtroActual = 'inscripto', ultimoResultadoHTML = '', ultimaRevision = null;
const materiaInput = document.getElementById('materiaInput'), comisionSelect = document.getElementById('comision'), form = document.getElementById('consultaForm'), resultadoDiv = document.getElementById('resultado'), loadingDiv = document.getElementById('loading'), loginBox = document.getElementById('loginBox'), consultaSection = document.getElementById('consultaSection'), infoAlumno = document.getElementById('infoAlumno');

function validarConsulta() { const m=materiaInput.value.trim(), mv=m!==''&&comisionesPorMateria[m]!==undefined, cv=comisionSelect.value!=='', b=document.querySelector('#consultaForm button[type="submit"]'); if(mv&&cv){ b.disabled=false; b.style.opacity='1'; b.style.cursor='pointer'; }else{ b.disabled=true; b.style.opacity='0.5'; b.style.cursor='not-allowed'; } }
function actualizarIndicadorCupo() { if(!usuarioActual) return; const s=estadisticasAlumnos[usuarioActual]; if(!s) return; const a=s.materias_adjudicadas||0, cupo=4, r=cupo-a, c=document.getElementById('indicadorCupo'); if(!c) return; let html='', cls=''; if(a===0){ html='📌 Aún no tienes materias adjudicadas. Podés ser adjudicado en hasta <strong>'+cupo+'</strong> materias.'; cls='indicador-cupo-ok'; }else if(a<cupo){ html='✅ Llevas <strong>'+a+'</strong> materia'+(a!==1?'s':'')+' adjudicada'+(a!==1?'s':'')+'. Te quedan <strong>'+r+'</strong> cupo'+(r!==1?'s':'')+'.'; cls='indicador-cupo-ok'; }else if(a===cupo){ html='⚠️ <strong>Has alcanzado el límite máximo de '+cupo+' materias adjudicadas.</strong> No podrás ser adjudicado en más materias este período.'; cls='indicador-cupo-warning'; }else{ html='🚫 <strong>Has superado el límite de '+cupo+' materias ('+a+' adjudicadas).</strong> Contactá al Departamento de Alumnos.'; cls='indicador-cupo-limit'; } c.innerHTML='<div class="indicador-cupo '+cls+'">'+html+'</div>'; c.style.display='block'; }
function cargarEstadisticas() { 
    const s=estadisticasAlumnos[usuarioActual]; 
    if(!s) return; 
    document.getElementById('estadisticasContent').innerHTML='<div class="estadistica-card"><div class="estadistica-numero">'+s.materias_inscriptas+'</div><div class="estadistica-label">📚 Materias inscriptas</div></div><div class="estadistica-card"><div class="estadistica-numero">'+s.materias_adjudicadas+'</div><div class="estadistica-label">✅ Materias adjudicadas</div></div><div class="estadistica-card"><div class="estadistica-numero">'+s.tasa_exito+'%</div><div class="estadistica-label">📊 Tasa de éxito</div></div>'; 
    document.getElementById('estadisticasAlumno').style.display='block';
}
function setFiltro(f) { filtroActual=f; document.querySelectorAll('.filtro-btn').forEach(b=>{ if(b.dataset.filtro===f) b.classList.add('activo'); else b.classList.remove('activo'); }); actualizarListaMaterias(); }
function filtrarMaterias(materias) { 
    const em={}; 
    for(const m of materias){ 
        const ci=usuarioActual+"|"+m, ins=inscripcionesPorAlumno[ci]||[], ace=ins.some(i=>i.estado==="Aceptada"), rech=ins.some(i=>i.estado==="Rechazada"), insc=ins.length>0; 
        if(ace) em[m]='aceptada'; 
        else if(rech) em[m]='rechazada'; 
        else if(insc) em[m]='pendiente'; 
        else em[m]='no-inscripto'; 
    } 
    if(filtroActual==='aceptada') return materias.filter(m=>em[m]==='aceptada'); 
    if(filtroActual==='rechazada') return materias.filter(m=>em[m]==='rechazada'); 
    if(filtroActual==='inscripto') return materias.filter(m=>em[m]==='aceptada'||em[m]==='rechazada'||em[m]==='pendiente'); 
    return materias; 
}
function actualizarListaMaterias() { const cont=document.getElementById('listaMaterias'); if(!cont||!usuarioActual) return; let materias=Object.keys(comisionesPorMateria).sort(); materias=filtrarMaterias(materias); if(materias.length===0){ cont.innerHTML='<div style="text-align:center;padding:20px;color:var(--text-secondary);">No hay materias que coincidan con el filtro seleccionado</div>'; return; } cont.innerHTML=materias.map(m=>{ const ci=usuarioActual+"|"+m, ins=inscripcionesPorAlumno[ci]||[], ace=ins.some(i=>i.estado==="Aceptada"), rech=ins.some(i=>i.estado==="Rechazada"), insc=ins.length>0; let ind='', cls=''; if(ace){ const ca=ins.find(i=>i.estado==="Aceptada").comision; ind='✅ Adjudicada (Com. '+ca+')'; cls='indicador-aceptada'; }else if(rech){ ind='❌ Rechazada'; cls='indicador-rechazada'; }else if(insc){ ind='⏳ Inscripto (pendiente)'; cls='indicador-pendiente'; }else{ ind='📋 No inscripto'; cls='indicador-no-inscripto'; } return '<div class="materia-item" onclick="seleccionarMateria(\\''+m.replace(/'/g,"\\'")+'\\')"><span class="materia-nombre">'+m+'</span><span class="materia-indicador '+cls+'">'+ind+'</span></div>'; }).join(''); }
function seleccionarMateria(m) { materiaInput.value=m; actualizarComisiones(); setTimeout(()=>{ const ci=usuarioActual+"|"+m, ins=inscripcionesPorAlumno[ci]||[], adj=ins.find(i=>i.estado==="Aceptada"); if(adj&&comisionSelect.querySelector('option[value="'+adj.comision+'"]')){ comisionSelect.value=adj.comision; comisionSelect.style.transition='all 0.3s'; comisionSelect.style.backgroundColor='rgba(76,175,80,0.3)'; setTimeout(()=>{ comisionSelect.style.backgroundColor=''; },1000); } },150); materiaInput.focus(); }
function iniciarSesion() { const dni=parseInt(document.getElementById('loginDni').value), pwd=document.getElementById('loginPassword').value, err=document.getElementById('loginError'); if(!dni||isNaN(dni)){ err.style.display='block'; err.textContent='❌ Ingresá un DNI válido'; return; } if(!alumnosValidos.has(dni)){ err.style.display='block'; err.textContent='❌ DNI no registrado en el sistema.'; return; } const pwdEsp=dni.toString().slice(-6); if(pwd!==pwdEsp){ err.style.display='block'; err.textContent='❌ Contraseña incorrecta.'; return; } usuarioActual=dni; err.style.display='none'; const a=datosAlumnos[dni]||{apellido_nombre:'Alumno',dni:dni}; infoAlumno.innerHTML='✅ Sesión iniciada como: <strong>'+a.apellido_nombre+'</strong> (DNI: '+dni+')'; infoAlumno.style.display='block'; loginBox.style.display='none'; consultaSection.classList.add('mostrar'); document.getElementById('loginDni').value=''; document.getElementById('loginPassword').value=''; setFiltro('inscripto'); actualizarIndicadorCupo(); cargarEstadisticas(); const bc=document.querySelector('#consultaForm button[type="submit"]'); if(bc){ bc.disabled=true; bc.style.opacity='0.5'; bc.style.cursor='not-allowed'; } }
function cerrarSesion() { usuarioActual=null; loginBox.style.display='block'; consultaSection.classList.remove('mostrar'); infoAlumno.style.display='none'; resultadoDiv.classList.remove('mostrar'); materiaInput.value=''; comisionSelect.innerHTML='<option value="">Primero seleccioná una materia</option>'; comisionSelect.disabled=true; document.getElementById('estadisticasAlumno').style.display='none'; ultimoResultadoHTML=''; }
function generarCodigo(dni,m,c) { const f=new Date(), ts=f.getFullYear()+String(f.getMonth()+1).padStart(2,'0')+String(f.getDate()).padStart(2,'0')+String(f.getHours()).padStart(2,'0')+String(f.getMinutes()).padStart(2,'0')+String(f.getSeconds()).padStart(2,'0'), hash=Math.random().toString(36).substring(2,8).toUpperCase(); return 'REV-'+ts+'-'+hash; }
function copiarCodigo(cod) { navigator.clipboard.writeText(cod).then(()=>{ const btn=event.target, ot=btn.textContent; btn.textContent='✅ Copiado!'; setTimeout(()=>{ btn.textContent=ot; },2000); }); }
function mostrarDetalleUltimoAdjudicado(m,c) { const clave=m+"|"+c, ult=ultimosAdjudicados[clave]; if(!ult){ alert('No hay información del último adjudicado'); return; } const dniStr=ult.dni.toString(), dniMost=dniStr.slice(0,-4)+'****'; const mh='<div id="modalDetalle" class="modal"><div class="modal-contenido"><div class="modal-header"><h3>📋 Detalle del último alumno adjudicado</h3><span class="modal-close" onclick="cerrarModal()">&times;</span></div><div class="modal-body"><table class="tabla-detalle"><tr><td><strong>👤 Alumno:</strong></td><td>'+ult.apellido_nombre+'</td><tr><tr><strong>🆔 DNI:</strong></td><td>'+dniMost+'</td></tr><tr><strong>📚 Materias aprobadas:</strong></td><td>'+ult.cant_aprobadas+'</td></tr><tr><strong>📈 Promedio:</strong></td><td>'+ult.promedio+'</td></tr><tr><strong>📅 Año de ingreso:</strong></td><td>'+ult.anio_ingreso+'</td></tr></tr><div class="modal-aviso">ℹ️ Orden de mérito: 1° materias aprobadas, 2° promedio, 3° año de ingreso (más antiguo primero).</div></div><div class="modal-footer"><button onclick="cerrarModal()">Cerrar</button></div></div></div>'; const ex=document.getElementById('modalDetalle'); if(ex) ex.remove(); document.body.insertAdjacentHTML('beforeend',mh); const mod=document.getElementById('modalDetalle'); setTimeout(()=>{ mod.classList.add('mostrar'); },10); }
function cerrarModal() { const m=document.getElementById('modalDetalle'); if(m){ m.classList.remove('mostrar'); setTimeout(()=>m.remove(),300); } }
document.addEventListener('keydown',e=>{ if(e.key==='Escape') cerrarModal(); });
function actualizarComisiones() { const m=materiaInput.value.trim(), cs=comisionesPorMateria[m]||[]; comisionSelect.innerHTML='<option value="">Seleccioná una comisión</option>'; if(cs.length===0){ comisionSelect.disabled=true; comisionSelect.innerHTML='<option value="">No hay comisiones para esta materia</option>'; }else{ comisionSelect.disabled=false; cs.forEach(c=>{ const op=document.createElement('option'); op.value=c; op.textContent=c; comisionSelect.appendChild(op); }); } validarConsulta(); }
materiaInput.addEventListener('change',actualizarComisiones);
materiaInput.addEventListener('input',function(){ const m=this.value.trim(); if(!comisionesPorMateria[m]){ comisionSelect.disabled=true; comisionSelect.innerHTML='<option value="">Seleccioná una materia válida</option>'; } validarConsulta(); });
comisionSelect.addEventListener('change',validarConsulta);
function solicitarRevision() { if(!ultimaRevision) return; const d=ultimaRevision, cuerpo="CÓDIGO DE CONSULTA: "+d.codigo+"\\n\\nDATOS DEL ALUMNO:\\nDNI: "+d.dni+"\\nMateria: "+d.materia+"\\nComisión consultada: "+d.comision+"\\nMaterias aprobadas: "+d.cantMaterias+"\\nPromedio: "+d.promedio+"\\n\\nDATOS DEL ÚLTIMO ADJUDICADO:\\nMaterias aprobadas: "+d.corteMaterias+"\\nPromedio: "+d.cortePromedio+"\\n\\nMotivo: El alumno tiene EXACTAMENTE el mismo mérito que el último adjudicado.\\nSe solicita revisión del caso por posible desempate por año de ingreso u otro criterio.\\n\\nFecha de consulta: "+new Date().toLocaleString()+"\\n\\n--\\nEste mensaje fue generado automáticamente."; window.location.href="mailto:departamento.alumnos@facultad.edu.ar?subject=Revisi%C3%B3n de Adjudicaci%C3%B3n - "+encodeURIComponent(d.codigo)+"&body="+encodeURIComponent(cuerpo); }
function realizarConsulta() { if(!usuarioActual){ alert('Debes iniciar sesión primero'); return; } const d=usuarioActual, m=materiaInput.value.trim(), c=comisionSelect.value; if(!m||!comisionesPorMateria[m]){ mostrarError('Seleccioná una materia válida'); return; } if(!c){ mostrarError('Seleccioná una comisión'); return; } loadingDiv.style.display='block'; resultadoDiv.classList.remove('mostrar'); setTimeout(()=>{ const r=consultar(d,m,c); loadingDiv.style.display='none'; resultadoDiv.innerHTML=r.html; resultadoDiv.className='resultado mostrar '+r.tipo; ultimoResultadoHTML=r.html; actualizarIndicadorCupo(); if(r.datosRevision) ultimaRevision=r.datosRevision; },200); }
form.addEventListener('submit',e=>{ e.preventDefault(); realizarConsulta(); });
function getInscripcionesDeAlumno(d,m) { return inscripcionesPorAlumno[d+"|"+m]||[]; }
function getUltimoAdjudicado(m,c) { return ultimosAdjudicados[m+"|"+c]||null; }
function consultar(dni,materia,comision) {
    const inscAlumno=getInscripcionesDeAlumno(dni,materia);
    if(inscAlumno.length===0) return {tipo:'no-inscripto', html:'<h3>❌ No te inscribiste en esta materia</h3><p><strong>Materia:</strong> '+materia+'</p><div class="motivo">No registramos tu inscripción.</div>'};
    const inscEstaComision=inscAlumno.find(i=>i.comision===comision);
    if(!inscEstaComision){
        const otras=inscAlumno.map(i=>i.comision).join(', '), aceptadaEnOtra=inscAlumno.find(i=>i.estado==="Aceptada");
        if(aceptadaEnOtra) return {tipo:'info-comision', html:'<h3>ℹ️ Ya te adjudicaron esta materia en otra comisión</h3><p><strong>Materia:</strong> '+materia+'</p><div class="motivo"><strong>✅ Te adjudicaron la materia en la comisión: '+aceptadaEnOtra.comision+'</strong></div><p>📌 Ya tenés lugar en la comisión <strong>'+aceptadaEnOtra.comision+'</strong>.</p>'};
        return {tipo:'no-inscripto', html:'<h3>❌ No te inscribiste en la comisión '+comision+'</h3><p><strong>Materia:</strong> '+materia+'</p><div class="motivo">Te inscribiste en: <strong>'+otras+'</strong></div><p>📌 Seleccioná la comisión en la que te anotaste.</p>'};
    }
    const ultimo=getUltimoAdjudicado(materia,comision);
    if(inscEstaComision.estado==="Aceptada") return {tipo:'aceptada', html:'<h3>✅ ¡Felicitaciones! Te adjudicaron la materia</h3><p><strong>Materia:</strong> '+materia+'</p><p><strong>Comisión:</strong> '+comision+'</p><div class="datos-alumno"><strong>📊 Tus datos:</strong><br>📚 '+inscEstaComision.cant_aprobadas+' materias aprobadas<br>📈 Promedio: '+inscEstaComision.promedio+'</div>'};
    if(ultimo){
        const mismoMerito=(inscEstaComision.cant_aprobadas===ultimo.cant_aprobadas)&&(Math.abs(inscEstaComision.promedio-ultimo.promedio)<0.01);
        let motivo=inscEstaComision.descripcion_rechazo, boton='', codigoHtml='', datosRev=null;
        const btnDetalle='<button class="btn-detalle" onclick="mostrarDetalleUltimoAdjudicado(\\''+materia+'\\',\\''+comision+'\\')">📋 Ver detalle del último adjudicado</button>';
        if(mismoMerito){
            const cod=generarCodigo(dni,materia,comision);
            motivo='⚠️ CASO LÍMITE: Tienes EXACTAMENTE el mismo mérito que el último alumno adjudicado. Es posible que el desempate se haya realizado por año de ingreso u otro criterio.';
            boton='<button class="btn-revision" onclick="solicitarRevision()">📧 Solicitar revisión del caso</button>';
            codigoHtml='<div class="codigo-consulta"><span>🔑 CÓDIGO ÚNICO DE CONSULTA</span><div><span class="codigo-texto">'+cod+'</span><button class="btn-copiar" onclick="copiarCodigo(\\''+cod+'\\')">📋 Copiar</button></div></div>';
            datosRev={codigo:cod,dni:dni,materia:materia,comision:comision,cantMaterias:inscEstaComision.cant_aprobadas,promedio:inscEstaComision.promedio,corteMaterias:ultimo.cant_aprobadas,cortePromedio:ultimo.promedio};
        }else if(!motivo){
            if(inscEstaComision.cant_aprobadas<ultimo.cant_aprobadas) motivo='Tienes '+inscEstaComision.cant_aprobadas+' materias aprobadas, pero el último adjudicado tiene '+ultimo.cant_aprobadas+'.';
            else if(inscEstaComision.cant_aprobadas===ultimo.cant_aprobadas&&inscEstaComision.promedio<ultimo.promedio) motivo='Tienes el mismo número de materias ('+inscEstaComision.cant_aprobadas+') pero tu promedio ('+inscEstaComision.promedio+') es menor al corte ('+ultimo.promedio+').';
            else motivo='Tienes '+inscEstaComision.cant_aprobadas+' materias y promedio '+inscEstaComision.promedio+', pero el último adjudicado tiene '+ultimo.cant_aprobadas+' materias y promedio '+ultimo.promedio+'.';
        }
        return {tipo:'rechazada', datosRevision:datosRev, html:codigoHtml+'<h3>⚠️ No te adjudicaron '+materia+' - Comisión '+comision+'</h3><div class="comparacion"><div class="tu-merito"><strong>📊 TUS DATOS</strong><br><span class="numero">'+inscEstaComision.cant_aprobadas+'</span> materias<br><span class="numero">'+inscEstaComision.promedio+'</span> promedio</div><div class="corte"><strong>🎯 ÚLTIMO ADJUDICADO</strong><br><span class="numero">'+ultimo.cant_aprobadas+'</span> materias<br><span class="numero">'+ultimo.promedio+'</span> promedio</div></div><div class="motivo"><strong>📋 Motivo:</strong><br>'+motivo+'</div><div class="botonera">'+btnDetalle+boton+'</div><hr><p><strong>📌 ¿Cómo se adjudica?</strong><br>Primero por cantidad de materias aprobadas, luego por promedio.</p>'};
    }
    return {tipo:'rechazada', html:'<h3>⚠️ No te adjudicaron la materia</h3><p><strong>Materia:</strong> '+materia+' - Comisión '+comision+'</p><div class="datos-alumno">📚 '+inscEstaComision.cant_aprobadas+' materias | 📈 Promedio: '+inscEstaComision.promedio+'</div><div class="motivo">'+(inscEstaComision.descripcion_rechazo||"Consultá con el Departamento de Alumnos.")+'</div>'};
}
function mostrarError(m) { resultadoDiv.innerHTML='<h3>❌ Error</h3><p>'+m+'</p>'; resultadoDiv.className='resultado mostrar error'; setTimeout(()=>{ resultadoDiv.classList.remove('mostrar'); },3000); }
actualizarComisiones();
</script>
</body>
</html>''')

print("\n✅ consulta.html generado correctamente")
print("\n" + "=" * 60)
print("¡LISTO! Abrí consulta.html en el navegador")
print("\n📌 Características finales:")
print("   🔐 Login con DNI y últimos 6 dígitos")
print("   📊 Estadísticas visibles automáticamente al ingresar")
print("   🔎 Búsqueda por código de materia")
print("   🎯 Selección automática de comisión en materias adjudicadas")
print("   ⚠️ Indicador de cupo (máximo 4 materias)")
print("   🔘 Botón consultar desactivado hasta seleccionar materia y comisión")
print("   🎨 Filtros: Inscripto / Adjudicada / Rechazada (sin 'Todos' ni 'Pendiente')")
print("   🚫 Eliminados: modo oscuro, historial, PDF, botón de estadísticas")