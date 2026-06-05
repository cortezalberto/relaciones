"""
================================================================================
Relaciones entre clases en UML — Todos los ejercicios en Python
Material de cátedra · UTN — Facultad Regional Mendoza
Análisis y Diseño Orientado a Objetos

Implementa, ejecuta y VERIFICA cada relación del documento:
  1. La clase
  2. Cardinalidades (1:1, 1:N, N:M)
  3. Asociación unidireccional
  4. Asociación bidireccional y su solución (lado dueño)
  5. Clases asociativas (mínima, dueña del vínculo, entidad propia)
  6. Agregación
  7. Composición
  8. Herencia
  9. Realización de interfaces
 10. Dependencia / uso
 11. Creación («create»)

Cada bloque imprime un encabezado y usa assert para comprobar el comportamiento.
Ejecutar:  python relaciones_uml_python.py
================================================================================
"""

from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date


def titulo(n: str) -> None:
    print("\n" + "=" * 78)
    print(n)
    print("=" * 78)


# ==============================================================================
# 1. LA CLASE: el punto de partida
# ==============================================================================
class CuentaBancaria:
    """Molde con estado (atributos) y comportamiento (métodos)."""

    def __init__(self, numero: str, saldo: float = 0.0):
        self._numero = numero          # privado por convención
        self._saldo = saldo

    def depositar(self, monto: float) -> None:
        self._saldo += monto

    def extraer(self, monto: float) -> None:
        if monto > self._saldo:
            raise ValueError("Fondos insuficientes")
        self._saldo -= monto

    def consultar_saldo(self) -> float:
        return self._saldo


def ej_clase() -> None:
    titulo("1. LA CLASE — CuentaBancaria")
    c = CuentaBancaria("0001", 100.0)
    c.depositar(50)
    c.extraer(30)
    print(f"  Saldo final: {c.consultar_saldo()}")
    assert c.consultar_saldo() == 120.0
    # la regla de negocio se respeta
    try:
        c.extraer(10_000)
        raise AssertionError("debió fallar por fondos insuficientes")
    except ValueError as e:
        print(f"  Extracción inválida bloqueada: {e}")


# ==============================================================================
# 2.1 UNO A UNO (1 : 1) — Persona / Pasaporte
# ==============================================================================
class Pasaporte:
    def __init__(self, numero: str):
        self.numero = numero
        self.titular: "Persona | None" = None   # 1


class Persona:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.pasaporte: Pasaporte | None = None  # 1

    def asignar_pasaporte(self, p: Pasaporte) -> None:
        self.pasaporte = p          # un lado...
        p.titular = self            # ...y el otro, juntos


def ej_uno_a_uno() -> None:
    titulo("2.1 UNO A UNO (1:1) — Persona / Pasaporte")
    ana = Persona("Ana")
    pas = Pasaporte("AAA111")
    ana.asignar_pasaporte(pas)
    print(f"  {ana.nombre} -> pasaporte {ana.pasaporte.numero}")
    print(f"  pasaporte {pas.numero} -> titular {pas.titular.nombre}")
    assert ana.pasaporte is pas and pas.titular is ana


# ==============================================================================
# 2.2 UNO A MUCHOS (1 : N) — Departamento / Empleado
# ==============================================================================
class Empleado1N:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self.departamento: "Departamento | None" = None   # 1


class Departamento:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self._empleados: list[Empleado1N] = []            # 1..*

    def incorporar(self, e: Empleado1N) -> None:
        if e.departamento is not None:        # coherencia 1:N
            e.departamento._remover(e)        # cada Depto gestiona su lista
        e.departamento = self
        self._empleados.append(e)

    def _remover(self, e: Empleado1N) -> None:
        self._empleados.remove(e)

    @property
    def empleados(self) -> tuple[Empleado1N, ...]:
        return tuple(self._empleados)


def ej_uno_a_muchos() -> None:
    titulo("2.2 UNO A MUCHOS (1:N) — Departamento / Empleado")
    ventas = Departamento("Ventas")
    rrhh = Departamento("RRHH")
    juan = Empleado1N("Juan")
    ventas.incorporar(juan)
    print(f"  {juan.nombre} en {juan.departamento.nombre}")
    assert juan in ventas.empleados
    # cambio de departamento: sale del anterior automáticamente
    rrhh.incorporar(juan)
    print(f"  {juan.nombre} ahora en {juan.departamento.nombre}")
    assert juan not in ventas.empleados and juan in rrhh.empleados
    assert juan.departamento is rrhh


# ==============================================================================
# 2.3 MUCHOS A MUCHOS (N : M) — Autor / Libro
# ==============================================================================
class Libro:
    def __init__(self, titulo: str):
        self.titulo = titulo
        self._autores: list["Autor"] = []     # *

    @property
    def autores(self) -> tuple["Autor", ...]:
        return tuple(self._autores)


class Autor:
    def __init__(self, nombre: str):
        self.nombre = nombre
        self._libros: list[Libro] = []         # *

    @property
    def libros(self) -> tuple[Libro, ...]:
        return tuple(self._libros)

    def escribir(self, libro: Libro) -> None:  # mantiene los DOS lados a la vez
        if libro not in self._libros:          # guarda en un solo lado, pero alcanza
            self._libros.append(libro)
            libro._autores.append(self)


def ej_muchos_a_muchos() -> None:
    titulo("2.3 MUCHOS A MUCHOS (N:M) — Autor / Libro")
    borges = Autor("Borges")
    bioy = Autor("Bioy Casares")
    ficciones = Libro("Ficciones")
    cronicas = Libro("Crónicas de Bustos Domecq")
    borges.escribir(ficciones)
    borges.escribir(cronicas)
    bioy.escribir(cronicas)               # libro con dos autores
    print(f"  Libros de Borges: {[l.titulo for l in borges.libros]}")
    print(f"  Autores de '{cronicas.titulo}': {[a.nombre for a in cronicas.autores]}")
    assert len(borges.libros) == 2
    assert len(cronicas.autores) == 2
    # idempotente: repetir no duplica
    borges.escribir(ficciones)
    assert len(borges.libros) == 2


# ==============================================================================
# 3. ASOCIACIÓN UNIDIRECCIONAL — Pedido -> Cliente
# ==============================================================================
class Cliente:
    def __init__(self, nombre: str):
        self.nombre = nombre


class Pedido:
    def __init__(self, fecha, cliente: Cliente):
        self.fecha = fecha
        self.cliente = cliente      # conoce al Cliente (una dirección)


def ej_unidireccional() -> None:
    titulo("3. ASOCIACIÓN UNIDIRECCIONAL — Pedido -> Cliente")
    c = Cliente("Ana")
    p = Pedido("2026-06-05", c)
    print(f"  Pedido del {p.fecha} -> cliente {p.cliente.nombre}")
    assert p.cliente is c
    # el Cliente NO conoce sus pedidos: no hay atributo inverso
    assert not hasattr(c, "pedidos")


# ==============================================================================
# 4. ASOCIACIÓN BIDIRECCIONAL — el problema y su solución (lado dueño)
# ==============================================================================
# --- 4.1 Versión INGENUA (para mostrar la inconsistencia) ---
class CursoIngenuo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.estudiantes = []      # lista pública, editable por cualquiera


class EstudianteIngenuo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.cursos = []           # la otra mitad del mismo hecho


# --- 4.3 Solución: LADO DUEÑO + colecciones encapsuladas ---
class Curso:
    def __init__(self, nombre):
        self.nombre = nombre
        self._estudiantes: list["Estudiante"] = []   # privado

    def inscribir(self, estudiante: "Estudiante") -> None:
        if estudiante in self._estudiantes:
            return                                   # idempotente
        self._estudiantes.append(estudiante)         # 1) lado curso
        estudiante._cursos.append(self)              # 2) lado estudiante

    def desinscribir(self, estudiante: "Estudiante") -> None:
        if estudiante in self._estudiantes:
            self._estudiantes.remove(estudiante)     # 1) lado curso
            estudiante._cursos.remove(self)          # 2) lado estudiante

    @property
    def estudiantes(self):
        return tuple(self._estudiantes)              # solo lectura


class Estudiante:
    def __init__(self, nombre):
        self.nombre = nombre
        self._cursos: list[Curso] = []

    @property
    def cursos(self):
        return tuple(self._cursos)                   # solo lectura


def ej_bidireccional() -> None:
    titulo("4. ASOCIACIÓN BIDIRECCIONAL — problema y solución")

    # 4.1 el problema: actualizar un solo lado deja el sistema inconsistente
    ci = CursoIngenuo("UML")
    ei = EstudianteIngenuo("Ana")
    ci.estudiantes.append(ei)          # actualizo UN lado y me olvido del otro
    print(f"  [ingenuo] curso tiene a Ana: {ei in ci.estudiantes}")
    print(f"  [ingenuo] Ana tiene el curso: {ci in ei.cursos}")
    assert ei in ci.estudiantes and ci not in ei.cursos   # estado imposible

    # 4.3 la solución: un único punto de modificación mantiene ambos lados
    c = Curso("UML")
    e = Estudiante("Ana")
    c.inscribir(e)
    print(f"  [dueño]   consistente: {e in c.estudiantes and c in e.cursos}")
    assert e in c.estudiantes and c in e.cursos
    c.inscribir(e)                     # idempotente
    assert len(c.estudiantes) == 1
    c.desinscribir(e)                  # simétrico: deshace ambos lados
    assert e not in c.estudiantes and c not in e.cursos
    print("  [dueño]   desinscribir deja ambos lados vacíos")


# ==============================================================================
# 5. CLASES ASOCIATIVAS
# ==============================================================================
# --- 5. Versión mínima: Matricula referencia ambos extremos + atributos ---
class EstudianteMin:
    def __init__(self, nombre):
        self.nombre = nombre


class AsignaturaMin:
    def __init__(self, nombre):
        self.nombre = nombre


class MatriculaMin:                      # CLASE ASOCIATIVA (mínima)
    def __init__(self, estudiante, asignatura, fecha: date):
        self.estudiante = estudiante     # referencia a un extremo
        self.asignatura = asignatura     # referencia al otro
        self.fecha = fecha               # atributo PROPIO de la relación
        self.nota: float | None = None

    def calificar(self, nota: float) -> None:
        self.nota = nota


# --- 5.3 Clase asociativa DUEÑA del vínculo (navegable y sin duplicados) ---
class EstudianteCA:
    def __init__(self, nombre):
        self.nombre = nombre
        self._matriculas: list["Matricula"] = []   # privado: lo llena Matricula

    @property
    def matriculas(self):
        return tuple(self._matriculas)             # solo lectura


class AsignaturaCA:
    def __init__(self, nombre):
        self.nombre = nombre
        self._matriculas: list["Matricula"] = []

    @property
    def matriculas(self):
        return tuple(self._matriculas)             # solo lectura


class Matricula:                                   # CLASE ASOCIATIVA dueña del vínculo
    def __init__(self, estudiante: EstudianteCA, asignatura: AsignaturaCA, fecha: date):
        # evita duplicar el par (a lo sumo una matrícula por estudiante-asignatura).
        # Recorrido lineal O(n): simple y suficiente para listas chicas.
        for m in estudiante._matriculas:
            if m.asignatura is asignatura:
                raise ValueError("Ya existe esa matrícula")
        self.estudiante = estudiante
        self.asignatura = asignatura
        self.fecha = fecha            # atributo PROPIO de la relación
        self.nota: float | None = None
        estudiante._matriculas.append(self)   # conecta los dos extremos...
        asignatura._matriculas.append(self)   # ...en un solo lugar, atómicamente

    def calificar(self, nota: float) -> None:
        self.nota = nota


# --- 5.4 Entidad propia: el par puede repetirse (Revision) ---
class Mecanico:
    def __init__(self, nombre):
        self.nombre = nombre


class Avion:
    def __init__(self, matricula):
        self.matricula = matricula


class Revision:                       # ENTIDAD PROPIA, no clase asociativa
    def __init__(self, mecanico, avion, fecha: date, informe: str):
        self.mecanico = mecanico      # 1
        self.avion = avion            # 1
        self.fecha = fecha            # identidad propia: muchas por par
        self.informe = informe


def ej_clase_asociativa() -> None:
    titulo("5. CLASES ASOCIATIVAS")

    # 5. mínima
    m = MatriculaMin(EstudianteMin("Ana"), AsignaturaMin("UML"), date(2026, 3, 1))
    m.calificar(8.5)
    print(f"  [mínima] {m.estudiante.nombre} en {m.asignatura.nombre}: "
          f"{m.fecha} nota {m.nota}")
    assert m.nota == 8.5

    # 5.3 dueña del vínculo: navegable desde los tres lados
    ana = EstudianteCA("Ana")
    uml = AsignaturaCA("UML")
    mat = Matricula(ana, uml, date(2026, 3, 1))
    mat.calificar(8.5)
    print(f"  [dueña]  desde estudiante: nota = {ana.matriculas[0].nota}")
    print(f"  [dueña]  desde asignatura: fecha = {uml.matriculas[0].fecha}")
    assert ana.matriculas[0] is mat and uml.matriculas[0] is mat
    # no se puede duplicar el par
    try:
        Matricula(ana, uml, date(2026, 4, 1))
        raise AssertionError("debió impedir el par duplicado")
    except ValueError as e:
        print(f"  [dueña]  par duplicado bloqueado: {e}")

    # 5.4 entidad propia: el mismo par sí puede repetirse
    mec = Mecanico("Luis")
    av = Avion("LV-ABC")
    r1 = Revision(mec, av, date(2026, 1, 5), "Cambio de filtro")
    r2 = Revision(mec, av, date(2026, 3, 9), "Inspección de tren")
    print(f"  [entidad] dos revisiones del mismo par: "
          f"{r1.fecha} y {r2.fecha}")
    assert r1.mecanico is r2.mecanico and r1.avion is r2.avion
    assert r1 is not r2


# ==============================================================================
# 6. AGREGACIÓN — Equipo agrupa Jugadores (la parte sobrevive)
# ==============================================================================
class Jugador:
    def __init__(self, nombre):
        self.nombre = nombre


class Equipo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.integrantes: list[Jugador] = []   # agrega referencias

    def fichar(self, jugador: Jugador) -> None:
        self.integrantes.append(jugador)       # NO lo crea: lo agrega


def ej_agregacion() -> None:
    titulo("6. AGREGACIÓN — Equipo / Jugador (la parte sobrevive)")
    ana = Jugador("Ana")          # el jugador nace FUERA del equipo
    eq = Equipo("Tigres")
    eq.fichar(ana)
    print(f"  {ana.nombre} fichada por {eq.nombre}")
    assert ana in eq.integrantes
    # el jugador existe independientemente del equipo: se mantiene la referencia
    eq.integrantes.clear()        # el equipo deja de agruparlo
    print(f"  El equipo lo suelta, pero el jugador sigue existiendo: {ana.nombre}")
    assert ana.nombre == "Ana"    # objeto intacto


# ==============================================================================
# 7. COMPOSICIÓN — Factura crea y posee sus LineaFactura (parte muere con el todo)
# ==============================================================================
class LineaFactura:
    def __init__(self, cantidad, precio):
        self.cantidad = cantidad
        self.precio = precio


class Factura:
    def __init__(self, numero):
        self.numero = numero
        self._lineas: list[LineaFactura] = []   # parte PRIVADA: no se expone

    def agregar_linea(self, cantidad, precio) -> None:
        # la factura CREA la parte adentro y NO la devuelve
        self._lineas.append(LineaFactura(cantidad, precio))

    @property
    def total(self) -> float:
        return sum(l.cantidad * l.precio for l in self._lineas)

    @property
    def cantidad_lineas(self) -> int:
        return len(self._lineas)


def ej_composicion() -> None:
    titulo("7. COMPOSICIÓN — Factura / LineaFactura (parte muere con el todo)")
    f = Factura("F-001")
    f.agregar_linea(2, 100.0)
    f.agregar_linea(1, 50.0)
    print(f"  Factura {f.numero}: {f.cantidad_lineas} líneas, total {f.total}")
    assert f.total == 250.0
    assert f.cantidad_lineas == 2
    # La parte se crea dentro y no se expone: nadie de afuera tiene la línea suelta.
    # En Python la destrucción es por GC; la composición es convención de diseño.


# ==============================================================================
# 8. HERENCIA — Empleado <|-- Gerente / Vendedor (polimorfismo)
# ==============================================================================
class Empleado(ABC):
    def __init__(self, nombre, sueldo_base):
        self.nombre = nombre
        self.sueldo_base = sueldo_base

    @abstractmethod
    def calcular_sueldo(self) -> float: ...


class Gerente(Empleado):
    def __init__(self, nombre, sueldo_base, bono):
        super().__init__(nombre, sueldo_base)
        self.bono = bono

    def calcular_sueldo(self):            # override
        return self.sueldo_base + self.bono


class Vendedor(Empleado):
    def __init__(self, nombre, sueldo_base, comision):
        super().__init__(nombre, sueldo_base)
        self.comision = comision

    def calcular_sueldo(self):            # override
        return self.sueldo_base + self.comision


def ej_herencia() -> None:
    titulo("8. HERENCIA — Empleado / Gerente / Vendedor (polimorfismo)")
    nomina = [Gerente("Ana", 5000, 2000), Vendedor("Beto", 3000, 1500)]
    for e in nomina:
        print(f"  {e.nombre}: {e.calcular_sueldo()}")
        assert isinstance(e, Empleado)    # todos SON un Empleado
    assert nomina[0].calcular_sueldo() == 7000
    assert nomina[1].calcular_sueldo() == 4500
    # no se puede instanciar la clase abstracta
    try:
        Empleado("X", 1000)              # type: ignore[abstract]
        raise AssertionError("Empleado es abstracta, no debe instanciarse")
    except TypeError as e:
        print(f"  Empleado(ABC) no instanciable: {type(e).__name__}")


# ==============================================================================
# 9. REALIZACIÓN DE INTERFACES — Exportable (contrato sin código)
# ==============================================================================
class Exportable(ABC):              # interfaz = contrato
    @abstractmethod
    def exportar(self) -> str: ...


class ReportePDF(Exportable):       # realiza el contrato
    def exportar(self) -> str:
        return "binario PDF..."


class ReporteCSV(Exportable):       # otra realización
    def exportar(self) -> str:
        return "col1,col2\n..."


def guardar(obj: Exportable) -> str:   # depende del CONTRATO, no de la clase
    contenido = obj.exportar()
    # (en producción se escribiría a disco con: with open('salida','w') as f: ...)
    return contenido


def ej_realizacion() -> None:
    titulo("9. REALIZACIÓN DE INTERFACES — Exportable")
    for obj in (ReportePDF(), ReporteCSV()):
        salida = guardar(obj)               # ambos cumplen el contrato
        print(f"  {type(obj).__name__}.exportar() -> {salida!r}")
        assert isinstance(obj, Exportable)
        assert isinstance(salida, str)


# ==============================================================================
# 10. DEPENDENCIA / USO — ProcesadorPago usa Tarjeta solo en un método
# ==============================================================================
class Tarjeta:
    def __init__(self, numero):
        self.numero = numero


class ProcesadorPago:
    def procesar(self, tarjeta: Tarjeta, monto: float) -> bool:
        # usa 'tarjeta' SOLO dentro del método; no la guarda como atributo
        return tarjeta.numero.startswith("4") and monto > 0


def ej_dependencia() -> None:
    titulo("10. DEPENDENCIA / USO — ProcesadorPago usa Tarjeta")
    proc = ProcesadorPago()
    ok = proc.procesar(Tarjeta("4111..."), 100)     # uso puntual
    print(f"  Pago aprobado: {ok}")
    assert ok is True
    # no quedó referencia: el procesador no guarda la tarjeta
    assert not hasattr(proc, "tarjeta")
    rechazado = proc.procesar(Tarjeta("9999"), 100)
    assert rechazado is False


# ==============================================================================
# 11. CREACIÓN «create» — FabricaConexion instancia Conexion
# ==============================================================================
class Conexion:
    def __init__(self, host: str, puerto: int):
        self.host = host
        self.puerto = puerto


class FabricaConexion:
    def __init__(self, host_default="localhost"):
        self._host = host_default

    def crear(self, puerto: int = 5432) -> Conexion:
        # la fábrica CONSTRUYE la Conexion (relación «create»)
        return Conexion(self._host, puerto)


def ej_creacion() -> None:
    titulo("11. CREACIÓN «create» — FabricaConexion")
    fabrica = FabricaConexion("db.interno")
    con = fabrica.crear(5432)        # el cliente no llama a Conexion() directo
    print(f"  Conexión creada -> {con.host}:{con.puerto}")
    assert isinstance(con, Conexion)
    assert con.host == "db.interno" and con.puerto == 5432
    # es dependencia, no asociación: la fábrica no guarda lo que crea
    assert not hasattr(fabrica, "_creadas")


# ==============================================================================
# MAIN — corre todos los ejercicios en orden
# ==============================================================================
def main() -> None:
    ejercicios = [
        ej_clase,
        ej_uno_a_uno,
        ej_uno_a_muchos,
        ej_muchos_a_muchos,
        ej_unidireccional,
        ej_bidireccional,
        ej_clase_asociativa,
        ej_agregacion,
        ej_composicion,
        ej_herencia,
        ej_realizacion,
        ej_dependencia,
        ej_creacion,
    ]
    for fn in ejercicios:
        fn()

    print("\n" + "=" * 78)
    print(f"TODOS LOS EJERCICIOS PASARON ({len(ejercicios)} bloques, asserts OK)")
    print("=" * 78)


if __name__ == "__main__":
    main()
