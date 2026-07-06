# Implementación de asistente virtual para optimizar la consulta de información académica y administrativa en el sistema IISEM

## 1. Descripción general del proyecto

Este proyecto consiste en la implementación de un asistente virtual integrado al sistema IISEM, orientado a optimizar la consulta de información académica, administrativa, financiera y operativa para el rol Director.

El asistente permite que el director realice preguntas en lenguaje natural, por ejemplo:

- ¿Cuántos profesores tengo de Gastronomía?
- ¿Algún alumno tiene deudas?
- ¿Quiénes deben?
- ¿Alumnos de Gastronomía?
- ¿Cómo registro asistencia de profesores?
- ¿Cómo creo una plantilla de estudio?
- ¿Resumen de pagos?

La finalidad es reducir el tiempo de búsqueda manual dentro de los módulos del sistema, centralizar consultas frecuentes y mejorar la trazabilidad mediante auditorías locales en formato JSON.

El asistente no reemplaza la base de datos ni modifica registros directamente, su función principal es interpretar consultas, dirigirlas hacia funciones seguras, obtener datos reales desde MySQL y redactar una respuesta clara para el usuario.

Para que funcione en su .env agregar
GEMINI_API_KEY= ...
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME= ...
DB_USER=root
DB_PASSWORD= ...
---

## 2. Objetivo general

Implementar un asistente virtual para optimizar la consulta de información académica y administrativa en el sistema IISEM mediante procesamiento de lenguaje natural, consultas controladas a la base de datos y generación de respuestas comprensibles para el usuario director.

---

## 3. Objetivos específicos

1. Permitir consultas en lenguaje natural sobre alumnos, profesores, carreras, salones, módulos, pagos, notas, asistencias y guías operativas.
2. Reducir la dependencia de búsquedas manuales dentro del sistema administrativo.
3. Conectar el asistente con la base de datos real de IISEM mediante consultas SQL controladas.
4. Clasificar cada pregunta según dominio, operación y entidades involucradas.
5. Generar respuestas breves, claras y basadas únicamente en datos reales.
6. Registrar auditorías locales en formato JSON para evidenciar el funcionamiento del asistente.
7. Separar consultas analíticas, guías operativas y lógica conversacional para mantener una arquitectura ordenada.
8. Evitar consultas libres o peligrosas mediante operaciones permitidas y funciones predefinidas.

---

## 4. Problema que resuelve

Antes de implementar el asistente, el director debía ingresar manualmente a distintos módulos del sistema para encontrar información. Esto podía generar pérdida de tiempo, confusión entre módulos y dificultad para obtener resúmenes rápidos.

Problemas identificados:

1. La información está distribuida entre varios módulos: alumnos, profesores, pagos, notas, asistencia, plantillas y carreras.
2. Para responder preguntas simples, el usuario debía navegar por muchas pantallas.
3. Las consultas generales, como alumnos con deuda o profesores por carrera, requerían revisar reportes o filtros manualmente.
4. No existía una forma conversacional de consultar datos administrativos.
5. No había evidencia automática de cada interacción para exponer pruebas del funcionamiento del asistente.
6. El asistente inicial mezclaba varias lógicas antiguas, lo cual podía generar contradicciones.

Solución implementada:

Se diseñó un flujo central basado en:

```text
Pregunta del usuario
↓
Planificador analítico
↓
Ejecutor analítico
↓
Consulta controlada o guía operativa
↓
Respuesta redactada por IA
↓
Auditoría JSON local
```

---

## 5. Alcance del asistente

El asistente está diseñado principalmente para responder una intención principal por mensaje.

Ejemplos adecuados:

```text
cuántos profesores tengo de gastronomía
algún alumno con deudas
alumnos de gastronomía
resumen de pagos
cómo registro notas
cómo creo una plantilla de estudio
```

Ejemplo no recomendado en esta etapa:

```text
cuántos profesores tengo de gastronomía, qué alumnos deben y cómo registro notas
```

Ese tipo de pregunta contiene varias intenciones al mismo tiempo y  e n esta versión, el asistente prioriza una sola intención principal para mantener estabilidad, trazabilidad y facilidad de depuración.

---

## 6. Tecnologías utilizadas

### 6.1 Lenguajes involucrados

#### PHP

Se utiliza en el sistema principal Laravel. Laravel contiene los módulos administrativos del sistema IISEM, controladores, vistas Blade, rutas, migraciones, modelos y lógica del sistema web.

#### Python

Se utiliza en el backend del asistente virtual mediante FastAPI. Python se encarga de recibir preguntas, interpretar la intención, consultar MySQL y comunicarse con Gemini.

#### SQL

Se utiliza para consultar la base de datos MySQL. Las consultas no son generadas libremente por la IA, sino que están definidas manualmente en funciones seguras.

#### JavaScript

Se utiliza en la interfaz del chat dentro de Laravel para enviar la pregunta al backend FastAPI y mostrar la respuesta al usuario.

#### JSON

Se utiliza como formato de comunicación interna entre el planificador, el ejecutor y el sistema de auditoría. También se utiliza para guardar evidencias locales de las consultas realizadas.

---

## 7. Librerías y herramientas utilizadas

### 7.1 En Python / FastAPI

#### fastapi

Framework utilizado para crear el servicio backend del asistente virtual. Permite exponer endpoints HTTP que reciben la pregunta del usuario desde Laravel.

#### uvicorn

Servidor ASGI utilizado para ejecutar la aplicación FastAPI.

#### python-dotenv

Permite cargar variables de entorno desde el archivo `.env`, como la clave API de Gemini.

#### google-genai

Librería utilizada para conectarse con los modelos de Gemini. Permite enviar prompts al modelo de IA para planificar consultas y generar respuestas finales.

#### os

Librería estándar de Python usada para acceder a variables de entorno y construir rutas locales.

#### json

Librería estándar de Python usada para interpretar respuestas JSON del planificador y guardar auditorías en archivos JSON.

#### datetime

Librería estándar usada para registrar fecha, hora y timestamp de cada auditoría.

#### uuid

Librería estándar usada para generar identificadores únicos para cada registro de auditoría.

#### re

Librería estándar usada para limpiar nombres de archivos y normalizar títulos de auditoría.

#### Conector MySQL

Se utiliza desde el archivo de conexión `conexion_consultas.py`, mediante la función `ejecutar_sql`, para ejecutar consultas seguras sobre la base de datos.

---

## 8. Arquitectura general

La arquitectura se separó para evitar mezclar responsabilidades.

```text
Laravel
│
├── Vista del chat del Director
├── Controlador Laravel del asistente
│
└── Envía pregunta a FastAPI

FastAPI
│
├── chat.py / endpoint del chat
├── ia.py / orquestador principal
├── planificador.py / clasifica la consulta
├── ejecutor.py / ejecuta la operación permitida
├── consultas_analiticas.py / consultas SQL controladas
├── guia_director.py / guías de uso del sistema
├── memoria_chat.py / memoria temporal en RAM
├── auditoria_chat.py / auditorías locales JSON
└── motor antiguo / respaldo temporal

MySQL
│
├── users
├── user_profiles
├── careers
├── academic_templates
├── study_classrooms
├── study_modules
├── study_module_students
├── study_module_professors
├── study_module_finances
├── study_module_payments
├── study_student_grades
└── study_attendance_sessions
```

---

## 9. Componentes principales

### 9.1 Laravel

Laravel es el sistema principal IISEM. Contiene los módulos administrativos reales, por ejemplo:

- Gestión de Personal
- Carreras
- Plantillas Académicas
- Plantilla de Estudio
- Gestión de Pagos
- Gestión de Notas
- Gestión de Asistencia
- Solicitudes de admisión

El chat del asistente se muestra dentro del panel del Director. Laravel envía la pregunta al backend FastAPI con datos como:

```json
{
  "pregunta": "cuántos profesores tengo de gastronomía",
  "session_id": "director_1",
  "director_id": 1
}
```

### 9.2 FastAPI

FastAPI funciona como backend del asistente. Recibe la pregunta desde Laravel y ejecuta el flujo de interpretación, consulta y respuesta.

### 9.3 Gemini

Gemini se utiliza en dos momentos principales:

1. Planificación: analizar la pregunta y devolver un JSON con dominio, operación y entidades.
2. Redacción: convertir los datos reales obtenidos desde MySQL en una respuesta natural para el director.

### 9.4 MySQL

MySQL almacena los datos reales del sistema IISEM. El asistente no inventa información; solo redacta con base en los datos consultados.

### 9.5 Auditoría JSON

Cada interacción puede guardarse como un archivo JSON local, esto sirve como evidencia de pruebas para asi ver erroes y mejorar el sistema.

---

## 10. Flujo general de entrada, proceso y salida

### 10.1 Entrada

La entrada principal es una pregunta en lenguaje natural.

Ejemplo:

```text
cuántos profesores tengo de gastronomía
```

La petición llega al backend con datos como:

```json
{
  "pregunta": "cuántos profesores tengo de gastronomía",
  "session_id": "director_1",
  "director_id": 1
}
```

### 10.2 Proceso

El proceso interno ocurre así:

1. Se guarda el mensaje del usuario en memoria temporal.
2. Se identifica al director logueado, si se recibió `director_id`.
3. Se revisa si hay una selección pendiente.
4. Se revisa si hay una consulta pendiente.
5. Se envía la pregunta al planificador analítico.
6. El planificador devuelve un JSON estructurado.
7. Se normaliza el plan.
8. Se valida si la operación está permitida.
9. El ejecutor ejecuta la función correspondiente.
10. La función consulta MySQL con SQL seguro.
11. Se devuelven datos reales al orquestador.
12. Gemini redacta la respuesta final usando esos datos.
13. Se guarda la respuesta en memoria temporal.
14. Se guarda una auditoría local JSON.
15. Se retorna la respuesta a Laravel.

### 10.3 Salida

La salida es una respuesta textual para el director.

Ejemplo:

```text
En la carrera de Gastronomía se encontraron 2 profesores asignados:

1. Rosa Milagros Gálvez Núñez
DNI: 71000005
Código: I00000007
Especialidad: Gastronomía
Módulos asignados: 2
Salones asignados: 1

2. Jorge Luis Cáceres Aquino
DNI: 71000006
Código: I00000008
Especialidad: Gastronomía
Módulos asignados: 1
Salones asignados: 1
```

También se genera una salida de auditoría local en JSON.

Ejemplo de nombre de archivo:

```text
AUDITORIA_001_USUARIOS_PROFESORES_POR_CARRERA_GASTRONOMIA_20260705_225010.json
```

---

## 11. Flujo interno detallado

### 11.1 Orquestador principal: `ia.py`

El archivo `ia.py` coordina el proceso general del asistente.

Responsabilidades principales:

- Recibir la pregunta desde el endpoint.
- Guardar el mensaje del usuario.
- Obtener sesión de memoria.
- Obtener datos del director logueado.
- Manejar opciones pendientes.
- Manejar consultas pendientes.
- Crear el plan analítico.
- Ejecutar el plan analítico.
- Si no puede resolver con el modo analítico, usar el flujo anterior.
- Generar la respuesta final con Gemini.
- Guardar la respuesta en memoria.
- Guardar auditoría JSON.

Funciones importantes:

#### `responder_con_gemini()`

Es la función principal del asistente.

Entrada:

```python
pregunta
session_id
director_id
```

Proceso:

1. Guarda pregunta.
2. Obtiene sesión.
3. Crea plan analítico.
4. Ejecuta operación.
5. Genera respuesta.
6. Retorna texto final.

Salida:

```python
respuesta_textual
```

#### `construir_prompt_respuesta()`

Construye el prompt final para Gemini. Incluye:

- Prompt del sistema.
- Contexto de IISEM.
- Historial reciente.
- Director logueado.
- Datos reales desde MySQL.
- Reglas de redacción.

#### `generar_con_modelos()`

Intenta generar respuesta usando varios modelos de Gemini. Si uno falla por saturación o error temporal, prueba con otro.

#### `limpiar_respuesta()`

Elimina símbolos no deseados como Markdown, asteriscos o comillas de bloque.

#### `formatear_opciones()`

Cuando hay varias coincidencias, muestra una lista numerada para que el usuario elija una opción.

#### `manejar_seleccion_pendiente()`

Permite continuar una consulta cuando el usuario escribe solo el número de una opción seleccionada.

---

## 12. Planificador analítico

Archivo:

```text
services/analitico/planificador.py
```

El planificador convierte una pregunta natural en un JSON estructurado.

Ejemplo de entrada:

```text
cuántos profesores tengo de gastronomía
```

Ejemplo de salida:

```json
{
  "usar_modo_analitico": true,
  "dominio": "usuarios",
  "operacion": "profesores_por_carrera",
  "entidades": {
    "alumno": null,
    "alumno_dni": null,
    "profesor": null,
    "profesor_dni": null,
    "salon": null,
    "salon_id": null,
    "modulo": null,
    "modulo_id": null,
    "carrera": "gastronomía"
  },
  "filtros": {
    "mes": null,
    "fecha_inicio": null,
    "fecha_fin": null,
    "estado": null
  },
  "referencia": null,
  "requiere_busqueda": true,
  "requiere_aclaracion": false,
  "pregunta_aclaracion": null
}
```

### 12.1 Dominios permitidos

```text
usuarios
salones
academico
asistencia
financiero
general
guia
```

### 12.2 Operaciones por dominio

#### Usuarios

```text
buscar_alumno
buscar_profesor
detalle_alumnos
detalle_profesores
alumnos_por_carrera
profesores_por_carrera
cantidad_alumnos
cantidad_profesores
```

#### Financiero

```text
pagos_alumno
deuda_alumno
alumnos_con_deuda
deudas_por_carrera
deudas_por_modulo
resumen_pagos
```

#### Salones

```text
cantidad_alumnos
profesores_salon
modulos_salon
detalle_salon
```

#### Académico

```text
notas_alumno
aprobados_reprobados
rendimiento_profesor
avance_notas
resumen_modulo
alumnos_sin_notas
alumnos_modulo
```

#### Asistencia

```text
asistencia_alumno
asistencia_profesor
horas_profesor
faltas_tardanzas
```

#### Guía

```text
registrar_usuario
editar_usuario
crear_plantilla_academica
crear_plantilla_estudio
asistencia_alumnos
asistencia_profesores
gestor_pagos
gestor_notas
solicitudes_admision
diferencia_plantillas
```

### 12.3 Validaciones del planificador

El planificador aplica validaciones como:

- Si el usuario pide alumnos de una carrera, usa `alumnos_por_carrera`.
- Si pide profesores de una carrera, usa `profesores_por_carrera`.
- Si pregunta por deudas generales, usa `alumnos_con_deuda` y no pide DNI.
- Si pregunta por deuda de un alumno específico, pide nombre o DNI.
- Si pregunta por guía de uso, no consulta MySQL.
- Si falta una carrera, alumno, profesor, salón o módulo necesario, marca `requiere_aclaracion`.
- Si la pregunta es corta como `de gastronomía`, intenta interpretarla usando memoria reciente.

---

## 13. Ejecutor analítico

Archivo:

```text
services/analitico/ejecutor.py
```

El ejecutor recibe el plan generado por el planificador y llama a la función correspondiente.

Entrada:

```python
plan
sesion
```

Proceso:

1. Lee `dominio`.
2. Lee `operacion`.
3. Lee `entidades`.
4. Valida datos faltantes.
5. Ejecuta consulta o guía.
6. Devuelve un diccionario con `tipo_reporte` y datos.

Salida ejemplo:

```json
{
  "tipo_reporte": "profesores_por_carrera",
  "carrera_buscada": "gastronomía",
  "total": 2,
  "profesores": []
}
```

### 13.1 Tipos de respuesta del ejecutor

#### Respuesta exitosa

```json
{
  "tipo_reporte": "alumnos_con_deuda",
  "total": 5,
  "alumnos": []
}
```

#### Sin resultados

```json
{
  "sin_resultados": true,
  "mensaje": "No encontré profesores asignados a la carrera Gastronomía."
}
```

#### Requiere aclaración

```json
{
  "requiere_aclaracion": true,
  "mensaje": "Indica el nombre de la carrera para consultar sus profesores."
}
```

#### Requiere selección

```json
{
  "requiere_seleccion": true,
  "tipo": "alumno",
  "opciones": [],
  "mensaje": "Encontré varios alumnos parecidos. Elige uno."
}
```

---

## 14. Consultas analíticas

Archivo:

```text
services/analitico/consultas_analiticas.py
```

Este archivo contiene consultas SQL controladas. La IA no genera SQL libre; solo elige una operación permitida y el ejecutor llama a una función existente.

Esto mejora la seguridad y evita consultas peligrosas.

### 14.1 Funciones principales

#### `detalle_profesores()`

Lista profesores registrados y cantidad de módulos asignados.

#### `profesores_por_carrera(nombre_carrera)`

Devuelve profesores asignados a módulos de una carrera específica.

#### `detalle_alumnos()`

Lista alumnos registrados con módulos matriculados y salones asociados.

#### `alumnos_por_carrera(nombre_carrera)`

Devuelve alumnos matriculados en una carrera específica.

#### `cantidad_alumnos_general()`

Devuelve cantidad total de alumnos.

#### `cantidad_profesores_general()`

Devuelve cantidad total de profesores.

#### `alumnos_con_deuda()`

Devuelve alumnos con deuda pendiente.

#### `deuda_alumno_por_dni(dni)`

Devuelve deuda de un alumno específico.

#### `pagos_alumno_por_dni(dni)`

Devuelve resumen financiero de un alumno.

#### `deudas_por_carrera(nombre_carrera)`

Devuelve deudas pendientes agrupadas por carrera.

#### `resumen_pagos_general()`

Devuelve resumen general de pagos y deudas.

---

## 15. Guías operativas

Archivo:

```text
services/analitico/guia_director.py
```

Este archivo contiene respuestas preestructuradas para explicar cómo usar el sistema.

No consulta MySQL. Sirve para preguntas como:

```text
cómo registro un usuario
cómo creo una plantilla académica
cómo creo una plantilla de estudio
cómo registro asistencia de alumnos
cómo registro asistencia de profesores
cómo gestiono pagos
cómo registro notas
cómo atiendo solicitudes de admisión
```

Cada guía contiene:

```text
título
módulo
ruta visual
descripción
pasos
advertencias
```

Ejemplo conceptual:

```json
{
  "tipo_reporte": "guia_operativa",
  "guia": {
    "titulo": "Registrar asistencia de profesores",
    "modulo": "Gestor de Asistencia",
    "ruta_visual": "Menú lateral > Gestor de Asistencia > Asistencia de Profesores",
    "pasos": []
  }
}
```

---

## 16. Memoria conversacional

Archivo:

```text
services/memoria/memoria_chat.py
```

La memoria conversacional permite guardar información temporal durante una sesión.

### 16.1 Tipo de persistencia

La memoria actual es en RAM. Esto significa que:

- Vive mientras el servicio FastAPI está encendido.
- Se pierde al reiniciar el servidor.
- No se guarda en MySQL.
- Es útil para contexto conversacional corto.

### 16.2 Datos guardados en memoria

```text
mensajes
ultimo_usuario
ultimo_alumno
ultimo_profesor
ultimo_dni
ultima_accion
ultima_entidad
ultimo_contexto
opciones_pendientes
consulta_pendiente
ultimo_plan_analitico
ultimo_dominio
ultima_operacion
ultima_entidad_consultada
```

### 16.3 Usos de la memoria

La memoria sirve para responder preguntas continuas.

Ejemplo:

```text
Usuario: cuántos profesores tengo
Usuario: de gastronomía
```

El sistema puede usar la memoria para interpretar que la segunda pregunta sigue hablando de profesores.

También sirve para referencias como:

```text
sus pagos
sus notas
su asistencia
el anterior
ese alumno
ese profesor
```

---

## 17. Auditoría local en JSON

Archivo propuesto:

```text
services/auditoria/auditoria_chat.py
```

Carpeta de almacenamiento:

```text
storage/auditorias_chat
```

La auditoría local permite guardar evidencia de cada interacción realizada con el asistente.

### 17.1 Tipo de persistencia

La auditoría es persistencia local en archivos JSON.

Esto significa que:

- Se guarda en disco.
- No depende de MySQL.
- Se mantiene aunque se reinicie FastAPI.

### 17.2 Datos guardados en cada auditoría

Cada archivo JSON puede guardar:

```text
numero_auditoria
codigo_auditoria
titulo
id
fecha
hora
timestamp
session_id
director_id
pregunta
respuesta
origen
director_actual
plan_analitico
datos_consultados
memoria_resumida
error
```

### 17.3 Ejemplo de nombre de archivo

```text
AUDITORIA_001_USUARIOS_PROFESORES_POR_CARRERA_GASTRONOMIA_20260705_225010.json
```

### 17.4 Ejemplo de auditoría

```json
{
  "numero_auditoria": 1,
  "codigo_auditoria": "AUD-001",
  "titulo": "USUARIOS_PROFESORES_POR_CARRERA_GASTRONOMIA",
  "fecha": "2026-07-05",
  "hora": "22:50:10",
  "session_id": "director_1",
  "director_id": 1,
  "pregunta": "cuántos profesores tengo de gastronomía",
  "respuesta": "En la carrera de Gastronomía se encontraron 2 profesores asignados...",
  "origen": "modo_analitico",
  "plan_analitico": {
    "dominio": "usuarios",
    "operacion": "profesores_por_carrera"
  },
  "datos_consultados": {
    "tipo_reporte": "profesores_por_carrera",
    "total": 2
  },
  "error": null
}
```


## 18. Persistencias del sistema

El proyecto utiliza varias formas de persistencia.

### 18.1 MySQL

Persistencia principal del sistema IISEM.

Guarda:

- Usuarios
- Perfiles
- Carreras
- Plantillas académicas
- Salones reales
- Módulos reales
- Alumnos matriculados
- Profesores asignados
- Notas
- Asistencias
- Finanzas
- Pagos
- Solicitudes

### 18.2 Memoria en RAM

Persistencia temporal conversacional.

Guarda:

- Historial reciente
- Último alumno
- Último profesor
- Último DNI
- Último plan analítico
- Opciones pendientes
- Consulta pendiente

Se pierde al reiniciar FastAPI.

### 18.3 JSON local

Persistencia de auditoría.

Guarda evidencia de consultas y respuestas.

No se pierde al reiniciar, salvo que se borre manualmente la carpeta.

### 18.4 Variables de entorno `.env`

Persistencia de configuración sensible.

Guarda:

- Clave API de Gemini
- Configuración de base de datos
- Variables del entorno de ejecución

---

## 19. Base de datos considerada

### 19.1 Usuarios

#### `users`

Guarda acceso y rol del usuario.

Campos principales:

```text
id
codigo_usuario
email
password
role
access_status
user_status
must_change_password
two_factor_enabled
created_at
updated_at
```

#### `user_profiles`

Guarda datos personales.

Campos principales:

```text
user_id
name
personal_email
dni
phone
address
department
province
district
birthdate
sexo
grado_instruccion
especialidad
avatar
registered_by_user_id
admin_completed_at
```

### 19.2 Carreras

#### `careers`

Campos principales:

```text
nombre
duracion
modalidad
estado
descripcion
```

### 19.3 Plantilla académica base

Tablas:

```text
academic_templates
academic_modules
academic_units
academic_evaluation_groups
academic_evaluation_items
```

Se usan para definir la estructura académica base de una carrera.

### 19.4 Plantilla de estudio / salón real

Tablas:

```text
study_classrooms
study_classroom_schedules
study_modules
study_units
study_evaluation_groups
study_evaluation_items
```

Se usan para abrir salones reales con módulos, horarios, alumnos y profesores.

### 19.5 Profesores asignados

#### `study_module_professors`

Relaciona profesores con módulos reales.

Campos importantes:

```text
study_module_id
professor_id
assigned_at
removed_at
status
created_by_user_id
```

Estado usado en el sistema:

```text
activo
retirado
```

### 19.6 Alumnos matriculados

#### `study_module_students`

Relaciona alumnos con módulos reales.

Campos importantes:

```text
study_module_id
student_id
career_id
academic_module_id
final_grade
academic_status
enrolled_at
approved_at
withdrawn_at
observation
created_by_user_id
```

### 19.7 Finanzas

#### `study_module_finances`

Tabla correcta para deudas y resumen financiero.

Campos importantes:

```text
study_module_student_id
study_module_id
student_id
base_amount
discount_amount
extra_amount
scholarship_amount
final_amount
paid_amount
debt_amount
agreement_name
agreement_description
financial_status
observation
created_by_user_id
```

Importante:

No se usa `student_finances`, porque esa tabla no existe en la estructura real.

### 19.8 Pagos

#### `study_module_payments`

Tabla correcta para cronograma y pagos.

Campos importantes:

```text
study_module_finance_id
study_module_student_id
study_module_id
student_id
amount
payment_date
payment_method
operation_code
voucher_number
status
payment_status
paid_at
observation
created_by_user_id
registered_by_user_id
```

### 19.9 Notas

#### `study_student_grades`

Campos importantes:

```text
study_classroom_id
study_module_id
study_unit_id
study_evaluation_group_id
study_evaluation_item_id
student_id
grade
observation
status
registered_by_user_id
registered_at
updated_by_user_id
updated_grade_at
```

#### `study_student_grade_histories`

Guarda historial de cambios de notas.

### 19.10 Asistencia

#### `study_attendance_sessions`

Guarda sesiones de asistencia por fecha y módulo.

#### `study_student_attendances`

Guarda asistencia de alumnos.

#### `study_professor_attendances`

Guarda asistencia de profesores.

Campo importante:

```text
teaching_hours
```

El asistente debe usar `teaching_hours` para horas dictadas, no recalcular horas con check-in y check-out.

---

## 20. Validaciones implementadas

### 20.1 Validación de dominios y operaciones

El sistema no permite cualquier operación. Solo se aceptan dominios y operaciones definidos en el planificador.

Ejemplo:

```text
usuarios → profesores_por_carrera
financiero → alumnos_con_deuda
guia → gestor_notas
```

### 20.2 Validación de datos faltantes

Si falta una entidad obligatoria, el asistente pide aclaración.

Ejemplo:

```text
Usuario: deudas por carrera
Asistente: Indica la carrera para consultar las deudas.
```

### 20.3 Validación de selección múltiple

Si una búsqueda devuelve varios resultados, el asistente no adivina.

Devuelve opciones:

```text
Encontré varios alumnos parecidos a Luis. Elige uno:
1. Luis Pérez - DNI: ...
2. Luis Gonzales - DNI: ...
```

### 20.4 Validación de datos reales

Si MySQL no devuelve registros, se informa claramente.

```text
No encontré alumnos con deuda pendiente.
```

### 20.5 Validación de respuesta basada en datos

El prompt final indica que si existen datos reales consultados, el asistente debe usarlos y no decir que no tiene acceso.

### 20.6 Validación de seguridad

El flujo antiguo bloquea acciones peligrosas como:

```text
eliminar
borrar
contraseña
password
api key
.env
modificar base
```

### 20.7 Validación de consultas financieras

Para preguntas generales como:

```text
algún alumno con deudas
quiénes deben
morosos
```

el asistente no debe pedir DNI, porque la consulta es general.

### 20.8 Validación de roles

Cuando una consulta corresponde a alumno, no debe ejecutarse como profesor, y viceversa.

### 20.9 Validación de memoria

La memoria se usa solo para referencias contextuales como:

```text
sus pagos
su asistencia
el anterior
```

No debe usarse para inventar datos.

---

## 21. Procesos principales por módulo

### 21.1 Consulta de profesores por carrera

Entrada:

```text
cuántos profesores tengo de gastronomía
```

Plan:

```json
{
  "dominio": "usuarios",
  "operacion": "profesores_por_carrera",
  "entidades": {
    "carrera": "gastronomía"
  }
}
```

Consulta:

```sql
SELECT profesores asignados
FROM users
JOIN user_profiles
JOIN study_module_professors
JOIN study_modules
JOIN study_classrooms
JOIN careers
WHERE role = 'profesor'
AND carrera LIKE '%gastronomía%'
```

Salida:

```text
Cantidad y detalle de profesores encontrados.
```

### 21.2 Consulta de alumnos con deuda

Entrada:

```text
algún alumno con deudas
```

Plan:

```json
{
  "dominio": "financiero",
  "operacion": "alumnos_con_deuda"
}
```

Consulta:

```sql
SELECT alumnos con debt_amount > 0
FROM study_module_finances
```

Salida:

```text
Listado resumido de alumnos con deuda pendiente.
```

### 21.3 Consulta de pagos por alumno

Entrada:

```text
pagos de Luis
```

Proceso:

1. Busca coincidencias de alumnos por nombre.
2. Si hay varios, pide selección.
3. Con el DNI seleccionado, consulta pagos.
4. Responde monto total, pagado, deuda y estado.

### 21.4 Guía operativa

Entrada:

```text
cómo registro notas
```

Plan:

```json
{
  "dominio": "guia",
  "operacion": "gestor_notas"
}
```

Salida:

```text
Ruta visual, pasos y advertencias del módulo de notas.
```

---

## 22. Relación entre problemas y solución

| Problema identificado | Solución implementada |
|---|---|
| Búsqueda manual lenta | Consulta en lenguaje natural |
| Información dispersa | Unificación mediante asistente |
| Dudas frecuentes del director | Guías operativas predefinidas |
| Consultas financieras confusas | Funciones específicas sobre `study_module_finances` |
| Errores por tablas asumidas | Uso de estructura real de base de datos |
| Respuestas contradictorias | Planificador y ejecutor centralizados |
| Riesgo de SQL libre | Consultas controladas por funciones |
| Falta de contexto conversacional | Memoria temporal por sesión |
| Múltiples usuarios con nombres similares | Sistema de selección por opciones |

---

## 23. Seguridad del asistente

El asistente está diseñado para consulta, no para modificar datos.

Medidas de seguridad:

1. No genera SQL libre.
2. Solo ejecuta funciones predefinidas.
3. No elimina usuarios.
4. No modifica pagos.
5. No cambia notas.
6. No expone contraseñas.
7. No muestra API keys.
8. No lee `.env` desde el chat.
9. No ejecuta acciones destructivas.
10. Las respuestas se basan en datos reales o guías predefinidas.

---

## 24. Ejemplos de preguntas soportadas

### Usuarios

```text
cuántos alumnos tengo
cuántos profesores tengo
profesores de gastronomía
cuántos profesores tengo de gastronomía
alumnos de gastronomía
listar profesores
listar alumnos
```

### Financiero

```text
algún alumno con deudas
quiénes deben
morosos
resumen de pagos
deudas de gastronomía
deuda de Luis
pagos de Luis
```

### Salones y plantillas

```text
cuántos alumnos hay en el salón A
qué profesores dictan en el salón Cocina 1
qué módulos tiene la plantilla de estudio
quiénes están en el salón de pastelería
```

### Académico

```text
cuántos aprobaron en el módulo de Panadería
alumnos del módulo Cocina Básica
rendimiento del profesor Carlos
```

### Asistencia

```text
asistencia del alumno Luis
asistencia del profesor Carlos
horas dictadas del profesor Carlos en julio
faltas y tardanzas de alumnos
```

### Guías

```text
cómo registro un usuario
cómo creo una plantilla académica
cómo creo una plantilla de estudio
cómo registro asistencia de alumnos
cómo registro asistencia de profesores
cómo reviso pagos
cómo registro notas
cómo atiendo solicitudes
```

---

## 25. Estructura recomendada del proyecto al vps

```text
iisem-api/
│
├── database
│   └── conexion.py
├── main.py
├── chat.py
├── ia.py
├── prompts.py
├── contexto_sistema.py
├── .env
│
├── services/
│   ├── analitico/
│   │   ├── planificador.py
│   │   ├── ejecutor.py
│   │   ├── consultas_analiticas.py
│   │   └── guia_director.py
│   │
│   ├── auditoria/
│   │   └── auditoria_chat.py
│   │
│   ├── memoria/
│   │   └── memoria_chat.py
│   │
│   ├── consultas/
│   │   ├── conexion_consultas.py
│   │   ├── conexion_asistencias.py
│   │   ├── conexion_dashboard.py
│   │   ├── conexion_notas.py
│   │   ├── conexion_horarios.py
│   │   ├── consultas_director.py
│   │   ├── consultas_alumnos.py
│   │   ├── consultas_profesores.py
│   │   └── consultas_pagos.py
│   │
│   ├── interprete/
│   │   ├── intenciones.py
│   │   ├── interprete_ia.py
│   │   └── catalogo_acciones.py
│   │
│   ├── motor/
│   │   └── motor_consultas.py
│   │
│   └── agentes/
│       ├── agente_alumnos.py
│       ├── agente_carreras.py
│       ├── agente_estadisticas.py
│       ├── agente_horarios.py
│       ├── agente_salones.py
│       ├── agente_plantillas.py
│       ├── agente_profesores.py
│       ├── agente_pagos.py
│       ├── agente_notas.py
│       └── agente_asistencia.py
│
└── storage/
    └── auditorias_chat/
```

---

## 26. Limitaciones actuales

1. El asistente responde una intención principal por mensaje.
2. La memoria conversacional está en RAM, no en base de datos.
3. Las auditorías se guardan localmente en JSON, no en una tabla MySQL.
4. Algunas áreas, como notas y asistencia, todavía pueden ampliarse con más consultas analíticas.
5. El flujo antiguo aún existe como respaldo temporal.
6. No realiza modificaciones directas sobre la base de datos.
7. No está diseñado para ejecutar preguntas múltiples complejas en una sola entrada.

---

## 27. Mejoras futuras

1. Soporte para múltiples consultas en un solo mensaje.
2. Guardar memoria conversacional en MySQL o Redis.
3. Crear un panel visual para revisar auditorías JSON.
4. Exportar auditorías a PDF o Excel.
5. Agregar más reportes de notas.
6. Agregar más reportes de asistencia.
7. Crear reportes gráficos desde los datos consultados.
8. Integrar permisos por rol para limitar consultas.
9. Mejorar análisis temporal por fechas, meses y rangos.
10. Agregar métricas de uso del asistente.

---

## 28. Conclusión

La implementación del asistente virtual en IISEM permite centralizar consultas académicas y administrativas mediante lenguaje natural. La arquitectura separa claramente la planificación, ejecución, consulta, redacción, memoria y auditoría. Esto mejora la mantenibilidad del sistema y reduce errores, porque las consultas se realizan mediante funciones controladas y no mediante SQL generado libremente.

El asistente aporta valor al sistema porque permite al director obtener información real de forma rápida, consultar guías de uso del sistema y contar con registros de auditoría en JSON para demostrar el funcionamiento durante pruebas.

