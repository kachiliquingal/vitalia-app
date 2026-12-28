"""Signos Vitales · capa dominio.

Entidades, objetos de valor, eventos y puertos. No importa nada de infraestructura ni de frameworks.

- `lectura`: Lectura, PresionArterial y Origen, con los límites de valores posibles.
- `alertas`: reglas de fiebre, SpO₂ baja y presión alta (NEWS2 y ESH 2023).
- `registro`: agregado RegistroSignosVitales (alertas, eventos y validación del médico).
- `eventos`: LecturaRegistrada y AlertaDeSignosEmitida (hacia Atención Clínica)
  y SignosVitalesValidados.
- `puertos`: SensorPort, para el simulador IoT y los sensores reales.
"""
