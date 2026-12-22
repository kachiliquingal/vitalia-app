// https://docs.expo.dev/guides/using-eslint/
const { defineConfig } = require('eslint/config');
const expoConfig = require('eslint-config-expo/flat');
const prettierConfig = require('eslint-config-prettier');
const boundaries = require('eslint-plugin-boundaries');

// Límites de la arquitectura de la app (eslint-plugin-boundaries).
// Reglas iniciales según la estructura actual de src/; Jessiel las ajusta
// cuando defina las carpetas de la app en FRT-01.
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
      { type: 'dominio', pattern: 'src/contexts/*/domain/**', capture: ['context'] },
      { type: 'aplicacion', pattern: 'src/contexts/*/application/**', capture: ['context'] },
      {
        type: 'infraestructura',
        pattern: 'src/contexts/*/infrastructure/**',
        capture: ['context'],
      },
      { type: 'presentacion', pattern: 'src/contexts/*/presentation/**', capture: ['context'] },
      { type: 'kernel', pattern: 'src/shared/kernel/**' },
      { type: 'compartido', pattern: 'src/shared/**' },
    ],
  },
  rules: {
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
