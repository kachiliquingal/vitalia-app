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
