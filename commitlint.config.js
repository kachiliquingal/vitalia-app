/**
 * Conventional Commits en español — VITALIA+
 *
 * Formato:  tipo(alcance): descripción en español (PF-XX)
 * Ejemplo:  feat(cold-chain): agregar alerta preventiva entre 7,0 y 7,9 °C (PF-21)
 *
 * - El tipo va en inglés (feat, fix, docs, chore, refactor, test, style, perf, ci, build, revert).
 * - La descripción va en español, en infinitivo y en minúscula, sin punto final.
 * - La clave de Jira (PF-XX) se recomienda: si falta, se muestra una advertencia.
 */
module.exports = {
  extends: ['@commitlint/config-conventional'],
  plugins: [
    {
      rules: {
        'jira-key-recomendada': ({ header }) => {
          const tieneClave = /\bPF-\d+\b/.test(header ?? '');
          return [tieneClave, 'agrega la clave de Jira al final del mensaje, por ejemplo: (PF-14)'];
        },
      },
    },
  ],
  rules: {
    'header-max-length': [2, 'always', 100],
    'jira-key-recomendada': [1, 'always'],
  },
};
