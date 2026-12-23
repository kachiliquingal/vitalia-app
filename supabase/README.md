# Supabase

Base de datos, autenticación y tiempo real de VITALIA+. Dueña: Liz.

Esta carpeta la gestiona la **CLI de Supabase**, que es la única vía para cambiar el esquema:

```bash
npx supabase init     # crea config.toml (BCK-01)
npx supabase start    # levanta Postgres, Auth, Realtime y Studio en Docker
npx supabase db reset # aplica migrations/ y seed.sql desde cero
```

- `migrations/`: migraciones SQL de las 10 tablas del Plan de Backend v2 (BCK-02a).
- `seed.sql`: datos ficticios de demo (BCK-02b y BCK-30).

Nunca subas claves reales: los valores locales salen de `npx supabase status`.

## Credenciales demo (solo entorno local)

El archivo `seed.sql` crea automáticamente dos cuentas médicas de prueba para desarrollo local (`npx supabase db reset`):

- `maria.quishpe@vitalia.ec`
- `carlos.andrade@vitalia.ec`
- **Contraseña local:** `VitaliaLocal2026!`

> Esta contraseña aplica únicamente en el entorno local. En Supabase Cloud se utiliza `ON CONFLICT DO NOTHING`, por lo que los usuarios conservan sus propias contraseñas independientes.
