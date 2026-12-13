# Índice de skills

Catálogo de lo que hay y lo que falta. Cada skill es una carpeta en `skills/` con un `SKILL.md` y, cuando hace falta profundidad, una carpeta `referencias/`.

## Disponibles

| Skill | Qué resuelve | Se activa cuando |
|---|---|---|
| [`unity-editor-hierarchy-escenas`](skills/unity-editor-hierarchy-escenas/SKILL.md) | Escenas, contenedores de Hierarchy, Prefabs, Prefab Variants, Tags, Layers y Static Flags | Creas o reestructuras una escena, ordenas la Hierarchy, decides entre Prefab y Variant, o ajustas Layers/Flags |

## En definición

El resto del plan se está cerrando. Criterio para que una skill entre: trabajo angosto, con respuesta por defecto clara, que el agente hoy hace mal, y verificable con un checklist.

## Anatomía de una skill

Todas siguen la misma estructura, para que el agente las lea igual:

```
skills/<nombre>/
├── SKILL.md            ← frontmatter + decisiones + verificación
└── referencias/        ← detalle que solo se abre cuando hace falta
```

`SKILL.md`:

1. **Frontmatter**: `name` (slug, igual al de la carpeta) y `description` (qué hace **y** cuándo se activa).
2. **Propósito**: dos o tres líneas. El criterio que manda.
3. **Cuándo aplica / cuándo no aplica**: evita solapamiento con otras skills.
4. **Decisión clave**: la tabla que resuelve el 80 % de los casos.
5. **Reglas**: numeradas, verificables, con un default claro.
6. **Verificación**: checklist que el agente puede comprobar antes de entregar.
7. **Entrega**: formato del resumen final.
8. **Anti-patrones**: qué no hacer y qué se rompe.
9. **Referencias**: qué archivo abrir y en qué caso.

Reglas de estilo:

- `SKILL.md` por debajo de ~300 líneas. Si crece, algo va a `referencias/`.
- Sin teoría: la skill decide, no enseña.
- Tablas y checklists antes que párrafos.
- Un solo default. Las alternativas se mencionan, no se ofrecen.
