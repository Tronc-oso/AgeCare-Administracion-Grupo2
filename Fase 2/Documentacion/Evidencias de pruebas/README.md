Evidencias de pruebas de AgeCare Administración

Rendimiento: ejecución local del 30/11/2026, API b060456, PostgreSQL 16 y datos demo. results.json conserva muestras y resúmenes; run_performance.py reproduce la carga únicamente contra 127.0.0.1:58040. Aplicar compose.override.yml junto al docker-compose.yml de la API, con un proyecto de ensayo exclusivo. Se midieron 360 solicitudes GET con concurrencia 1, 5 y 10. No se acredita un SLA ni capacidad productiva.

Autenticación y RLS: evidencias del 26/11/2026. autenticacion-permisos.xml conserva los siete casos aprobados de tests/test_auth.py sin los mensajes de captura; persistencia-rls.json registra el flujo de ticket y el aislamiento acotado de support_tickets con agecare_admin_ro. No representa una evaluación completa de seguridad.

Las contraseñas predeterminadas del script son las cuentas demo públicas del proyecto. No contiene tokens ni secretos de producción.
