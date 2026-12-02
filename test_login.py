import csv
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


GENERATOR = Path(__file__).with_name("login.py")


class LoginTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def run_generator(self):
        return subprocess.run(
            [sys.executable, str(GENERATOR)], cwd=self.directory,
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )

    def write_data(self):
        fields = ["legajo", "actividades", "comision", "estado",
                  "apellido_y_nombre", "cant_aprobadas", "promedio", "anio_ingreso",
                  "descripcion_rechazo", "alumno"]
        rows = [
            ["000123", "Materia", "A1", "Aceptado", "Alumno Uno", "5", "8", "2020", "", "DNI_PRIVADO"],
            ["&#8203;456", "Materia", "A1", "Rechazado", "Alumno Dos", "5", "8", "2021", "", "DNI_PRIVADO"],
            ["789", "Materia", "A1", "Rechazado", "Alumno Tres", "5", "7.99", "2021", "Comisión sin cupo disponible", "DNI_PRIVADO"],
            ["790", "Materia", "A1", "Rechazado", "Alumno Cuatro", "5", "7", "2021", "", "DNI_PRIVADO"],
            ["791", "Materia", "A1", "Rechazado", "Alumno Cinco", "4", "9", "2021", "", "DNI_PRIVADO"],
        ]
        with (self.directory / "adjudicacion.csv").open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(fields)
            writer.writerows(rows)

    def test_missing_file_fails(self):
        result = self.run_generator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No se encontró adjudicacion.csv", result.stderr)
        self.assertFalse((self.directory / "index.html").exists())

    def test_invalid_columns_fail(self):
        (self.directory / "adjudicacion.csv").write_text("legajo\n123\n", encoding="utf-8")
        result = self.run_generator()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Faltan columnas", result.stderr)

    @unittest.skipUnless(shutil.which("node"), "Node.js es necesario para probar la página")
    def test_login_and_consultation(self):
        self.write_data()
        result = self.run_generator()
        self.assertEqual(result.returncode, 0, result.stderr)
        page = (self.directory / "consulta.html").read_text(encoding="utf-8")
        self.assertEqual(page, (self.directory / "index.html").read_text(encoding="utf-8"))
        self.assertNotIn("DNI_PRIVADO", page)
        self.assertNotIn("DNI", page)
        self.assertIn("Límite de adjudicación por alumno", page)
        self.assertIn("Cupo máximo: 4 (cuatro) materias por alumno", page)
        self.assertNotIn("indicadorCupo", page)
        self.assertNotIn("actualizarIndicadorCupo", page)
        self.assertNotIn("Te quedan", page)
        self.assertIn("En caso de igual mérito con el último adjudicado", page)
        self.assertIn("background: #fff6db", page)
        self.assertIn("¿Cómo se adjudican las materias?", page)
        self.assertNotIn("¿Cómo se adjudica?", page)
        script = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const html = fs.readFileSync(process.argv[1], 'utf8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const elements = {};
function element(id) {
    if (!elements[id]) elements[id] = {
        value: '', style: {}, innerHTML: '', textContent: '', disabled: false,
        classList: { add() {}, remove() {} },
        addEventListener() {}, querySelector() { return null; },
        appendChild() {}, focus() {}
    };
    return elements[id];
}
const context = {
    document: {
        getElementById: element, querySelector: element, querySelectorAll: () => [],
        addEventListener() {}, createElement: element,
        body: { insertAdjacentHTML() {} }
    },
    setTimeout() {}, alert() {}, navigator: {}, window: { location: {} },
};
vm.createContext(context);
vm.runInContext(js, context);
function run(code) { return vm.runInContext(code, context); }
element('loginLegajo').value = '000123';
element('loginPassword').value = '123';
run('iniciarSesion()');
assert.strictEqual(run('usuarioActual'), null);
element('loginPassword').value = '000123';
run('iniciarSesion()');
assert.strictEqual(run('usuarioActual'), '000123');
assert.strictEqual(run("consultar(usuarioActual, 'Materia', 'A1').tipo"), 'aceptada');
assert.strictEqual(run("estadisticasAlumnos[usuarioActual].materias_adjudicadas"), 1);
run('cerrarSesion()');
element('loginLegajo').value = '456';
element('loginPassword').value = '456';
run('iniciarSesion()');
assert.strictEqual(run('usuarioActual'), '456');
assert.strictEqual(run("consultar(usuarioActual, 'Materia', 'A1').tipo"), 'rechazada');
assert.ok(!run("consultar(usuarioActual, 'Materia', 'A1').html").includes('¿Cómo se adjudica?'));
assert.strictEqual(run("consultar(usuarioActual, 'Materia', 'A1').datosRevision.legajo"), '456');
assert.strictEqual(run("ultimosAdjudicados['Materia|A1'].apellido_nombre"), 'Alumno Uno');
const menorPromedio = run("consultar('789', 'Materia', 'A1')");
assert.ok(menorPromedio.html.includes('Comisión sin cupo disponible'));
assert.ok(menorPromedio.html.includes('Tienes el mismo número de materias (5), pero tu promedio (7.99) es menor al del último adjudicado (8).'));
assert.strictEqual(menorPromedio.datosRevision, null);
assert.ok(run("consultar('790', 'Materia', 'A1').html").includes('Tienes el mismo número de materias (5), pero tu promedio (7) es menor al del último adjudicado (8).'));
assert.ok(run("consultar('791', 'Materia', 'A1').html").includes('Tienes 4 materias aprobadas, pero el último adjudicado tiene 5.'));
(async () => {
    element('materiaInput').value = 'Materia';
    element('comision').value = 'A1';
    context.fetch = async (url, options) => {
        assert.strictEqual(url, '/api/revisiones');
        assert.deepStrictEqual(JSON.parse(options.body), {legajo: '456', materia: 'Materia', comision: 'A1'});
        return {ok: true, json: async () => ({codigo: 'REV-' + 'A'.repeat(32)})};
    };
    await run('realizarConsulta()');
    assert.ok(element('resultado').innerHTML.includes('REV-' + 'A'.repeat(32)));
    context.fetch = async () => { throw new Error('servidor no disponible'); };
    await run('realizarConsulta()');
    assert.ok(element('resultado').innerHTML.includes('No se pudo guardar el código'));
    assert.ok(!element('resultado').innerHTML.includes('REV-' + 'A'.repeat(32)));
})().catch(err => { console.error(err); process.exitCode = 1; });
"""
        result = subprocess.run(
            ["node", "-e", script, str(self.directory / "consulta.html")],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
