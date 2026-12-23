// https://docs.expo.dev/guides/using-eslint/
const { defineConfig } = require('eslint/config');
const expoConfig = require('eslint-config-expo/flat');
const prettierConfig = require('eslint-config-prettier');
const boundaries = require('eslint-plugin-boundaries');

// Límites de arquitectura de la app móvil (eslint-plugin-boundaries · PF-30).
// Solo se permiten los 5 Bounded Contexts oficiales de VITALIA+:
// atencion-clinica, pacientes-agenda, asistencia-kinti, signos-vitales y cuenta-plan.
const CONTEXTOS_OFICIALES =
  '{atencion-clinica,pacientes-agenda,asistencia-kinti,signos-vitales,cuenta-plan}';
const mismoContexto = { context: '{{ from.captured.context }}' };

const limitesDeArquitectura = {
  files: ['**/*.{ts,tsx}'],
  plugins: { boundaries },
  settings: {
    'import/resolver': {
      typescript: { project: './tsconfig.json' },
    },
    'boundaries/include': ['src/**/*'],
    'boundaries/elements': [
      { type: 'app', pattern: 'src/app/**' },
      {
        type: 'dominio',
        pattern: `src/contexts/${CONTEXTOS_OFICIALES}/domain/**`,
        capture: ['context'],
      },
      {
        type: 'aplicacion',
        pattern: `src/contexts/${CONTEXTOS_OFICIALES}/application/**`,
        capture: ['context'],
      },
      {
        type: 'infraestructura',
        pattern: `src/contexts/${CONTEXTOS_OFICIALES}/infrastructure/**`,
        capture: ['context'],
      },
      {
        type: 'presentacion',
        pattern: `src/contexts/${CONTEXTOS_OFICIALES}/presentation/**`,
        capture: ['context'],
      },
      { type: 'kernel', pattern: 'src/shared/kernel/**' },
      { type: 'compartido', pattern: 'src/shared/**' },
    ],
  },
  rules: {
    'boundaries/no-unknown-files': 'error',
    'boundaries/element-types': [
      'error',
      {
        default: 'disallow',
        message: '«${file.type}» no puede importar «${dependency.type}» (límites de arquitectura)',
        rules: [
          { from: 'app', allow: ['app', 'presentacion', 'compartido', 'kernel'] },
          {
            from: 'presentacion',
            allow: [
              ['presentacion', mismoContexto],
              ['aplicacion', mismoContexto],
              ['dominio', mismoContexto],
              'compartido',
              'kernel',
            ],
          },
          {
            from: 'infraestructura',
            allow: [
              ['infraestructura', mismoContexto],
              ['aplicacion', mismoContexto],
              ['dominio', mismoContexto],
              'kernel',
            ],
          },
          {
            from: 'aplicacion',
            allow: [['aplicacion', mismoContexto], ['dominio', mismoContexto], 'kernel'],
          },
          { from: 'dominio', allow: [['dominio', mismoContexto], 'kernel'] },
          { from: 'compartido', allow: ['compartido', 'kernel'] },
          { from: 'kernel', allow: ['kernel'] },
        ],
      },
    ],
  },
};

module.exports = defineConfig([
  expoConfig,
  prettierConfig,
  limitesDeArquitectura,
  {
    ignores: ['dist/*', '.expo/*', 'node_modules/*'],
  },
]);
