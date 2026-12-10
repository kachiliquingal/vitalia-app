# Sistema de diseño · Atomic Design

Componentes visuales reutilizables de VITALIA+, organizados según el sistema de diseño v4 (Figma / FigJam).

| Nivel      | Carpeta      | Ejemplos                                                     |
| ---------- | ------------ | ------------------------------------------------------------ |
| Átomos     | `atoms/`     | `PrimaryButton`, `EcuadorAccentBar`, chips, badges de estado |
| Moléculas  | `molecules/` | Tarjeta de validación, selector de idioma, tarjeta de insumo |
| Organismos | `organisms/` | Cabecera difuminada, medidor térmico, panel de escucha       |
| Plantillas | `templates/` | `PlaceholderScreen` y estructuras de pantalla                |

Reglas:

- Usa siempre los tokens de `@shared/theme` (`useAppTheme()`), nunca colores escritos a mano.
- El rojo (`critical`) es solo para Stop (■) y alertas críticas.
- Los componentes de esta carpeta no contienen lógica de negocio.
- Área táctil mínima de 48 × 48 dp (`minTouchTarget`).
