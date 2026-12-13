---
name: unity-editor-hierarchy-escenas
description: Organiza escenas, jerarquías, contenedores, Prefabs y Prefab Variants de Unity para que el trabajo siga siendo editable a mano en el Editor. Úsala al crear o reestructurar una escena, ordenar la Hierarchy, decidir entre Prefab base, Prefab Variant u objeto de escena, ajustar Tags, Layers, Collision Matrix o Static Flags, o preparar objetos para edición manual en el Inspector.
---

# Escenas, jerarquía y Prefabs

## Propósito

Dejar escenas y Prefabs que otra persona pueda abrir, entender y ajustar sin leer un script: contenedores con intención, transforms predecibles, overrides controlados y estado estático correcto.

El criterio que manda sobre todos los demás: **si no se puede editar a mano en el Inspector, está mal hecho.** Un sistema generado por código en `Awake()` es más difícil de depurar que uno armado en la escena, aunque ocupe más líneas de jerarquía.

## Cuándo aplica

- Crear una escena nueva, o reestructurar una existente.
- Limpiar un Hierarchy con objetos sueltos, nombres duplicados o contenedores sin sentido.
- Decidir si algo va en la escena, como Prefab o como Prefab Variant.
- Ajustar Tags, Layers, Collision Matrix o Static Flags.
- Preparar objetos para que otra persona los edite después.

## Cuándo NO aplica

| Si el trabajo es… | Usa |
|---|---|
| Mover carpetas o archivos del Project | `unity-project-structure` |
| Materiales, texturas, import settings de modelos | `unity-asset-pipeline` |
| Lógica de gameplay dentro de un componente | `unity-code-style` |
| Diseñar una `EditorWindow` o un `PropertyDrawer` | `unity-editor-scripting` |

## La decisión clave: escena, Prefab o Variant

| El objeto… | Forma correcta | Por qué |
|---|---|---|
| Se repite en varias escenas o varias veces | **Prefab** | Una sola fuente de verdad |
| Ya existe como Prefab y solo cambia un valor o un hijo | **Prefab Variant** | Hereda del base sin duplicarlo |
| Es único y de esta escena (luces, spawns, triggers de nivel) | **Objeto de escena** | Convertirlo en Prefab solo agrega indirección |
| Son dos copias que viven solo aquí | Copia en escena | Prefab únicamente si se reutiliza |
| Es configuración sin transform (stats, tablas, diálogos) | **ScriptableObject** | No necesita jerarquía |

Regla dura: **no conviertas algo en Prefab "por si acaso"**. Un Prefab con una sola instancia y ningún override es indirección muerta.

Regla de anidación: **máximo 2 niveles** de Prefab dentro de Prefab. A partir de ahí los overrides dejan de ser legibles y nadie sabe de dónde viene un valor.

## Layout por defecto

Escena jugable:

```
── ENVIRONMENT ────────  geometría estática, luces, NavMesh
── DYNAMIC ────────────  props que se mueven, física, efectos
── GAMEPLAY ───────────  Spawns, Interactables, Triggers, Enemies
── SYSTEMS ────────────  GameManager / AudioManager (si no hay bootstrap)
── UI ─────────────────  Canvas, EventSystem
── POST ───────────────  volumen de post-proceso, reflection probes
```

Escena de arranque (`Bootstrap`), cargada una sola vez y con `DontDestroyOnLoad` en sus managers:

```
── MANAGERS ───────────  GameManager, AudioManager, SaveManager
── PERSISTENT UI ──────  Canvas de pausa, fade, notificaciones
```

Reglas de nómina: nombres descriptivos en `Title Case` o `MAYÚSCULAS` para contenedores, **nunca** sufijos `(1)`, `New`, `Copy`, `GameObject`. Un `Enemy (3)` en la jerarquía es un bug de nómina, no un detalle.

Plantillas completas, escena por escena: `referencias/plantillas-escena.md`.

## Reglas de Hierarchy

1. **Nada suelto en la raíz** salvo el contenedor de setup. Si un objeto está en la raíz, es porque alguien no decidió dónde ponerlo.
2. **Reset del transform al emparentar**: `localPosition = (0,0,0)`, `localRotation = identity`, `localScale = (1,1,1)`. Excepción: cuando el offset local es parte del diseño (una empuñadura, un visor).
3. **Nunca escala no uniforme en un padre.** Deforma hijos, *colliders* y normales. Escala la malla, no el contenedor.
4. **Contenedores en el origen, sin escala, sin rotación.** Un contenedor girado es una trampa para el siguiente que lo edite.
5. **Estáticos y dinámicos en contenedores distintos.** Lo que se mueve no puede compartir padre con lo que se hornea.
6. **Un padre, un motivo.** Si no puedes nombrar por qué existe un contenedor, no debe existir.
7. **Profundidad máxima 4–5 niveles.** Más que eso y nadie encuentra nada en el Project ni en el Hierarchy.
8. **No construir jerarquía desde código** (`Instantiate` en `Awake`, `new GameObject`) cuando la estructura es fija. Eso esconde el diseño y rompe la edición manual.

## Tags

| Usa Tag para… | No uses Tag para… |
|---|---|
| Identificadores puntuales: `Player`, `MainCamera`, `Respawn` | Categorías: `Enemy`, `Weapon`, `Interactable` |
| Búsquedas raras y únicas (`CompareTag` en un solo sitio) | Estados: `IsDead`, `IsOpen` |
| Compatibilidad con APIs que lo exigen | Facciones, tipos, cualquier cosa que crezca |

Para categorías y estados, **componentes, interfaces o ScriptableObjects**. Un Tag nuevo es deuda: no se puede renombrar sin romper referencias en código.

## Layers

Los Layers son para **física, raycasts y culling**. Nada más.

| Layer nuevo se justifica si… | Ejemplo |
|---|---|
| Necesita colisión distinta al resto | `PlayerHitbox`, `EnemyHitbox` |
| Un raycast debe ignorarlo | `IgnoreRaycast`, `Water` |
| Una cámara debe verlo u ocultarlo | `MinimapOnly` |
| Un trigger solo debe reaccionar a ciertos objetos | `Interactable` |

Si agregas un Layer o cambias la **Collision Matrix**, dilo explícitamente en la entrega: es configuración de proyecto, afecta a todas las escenas y no se ve en el diff de la escena.

## Static Flags

Marcar todo como `Static` "para que optimice" es un error frecuente y caro. Cada flag tiene un costo y una condición.

| Flag | Actívalo solo si… |
|---|---|
| `BatchingStatic` | La malla no se mueve nunca y comparte material con otras (consume memoria extra) |
| `ContributeGI` | Debe aportar o recibir iluminación horneada |
| `OccluderStatic` | Es geometría grande que tapa otras cosas (oclusión) |
| `OccludeeStatic` | Puede ser tapado por oclusores |
| `NavigationStatic` | Debe hornearse en el NavMesh |
| `OffMeshLinkGeneration` | Debe generar links automáticos de NavMesh |
| `ReflectionProbeStatic` | Debe aparecer en reflection probes horneadas |

Un objeto que se mueve **no puede** llevar flags estáticos: el resultado es geometría fantasma en el bake. `LightmapStatic` ya no existe como tal; su equivalente actual es `ContributeGI`.

Detalle por flag y cómo fijarlos por código: `referencias/static-flags-y-layers.md`.

## Prefabs y overrides

**Prefab base** se crea desde cero. **Prefab Variant** se crea desde una instancia de otro Prefab y conserva la herencia.

**Dónde editar, y qué implica:**

| Editas… | Afecta a… | Riesgo |
|---|---|---|
| Prefab Mode (doble clic al asset) | Todas las instancias | Ninguno, es el lugar correcto para cambios estructurales |
| Instancia en escena | Solo esa instancia | Crea un override local que se pierde al hacer `Revert` |
| Prefab Variant | Las instancias del Variant | El base sigue intacto |

Reglas:

1. **Cambios estructurales → Prefab Mode.** Nunca "arreglo esta instancia y luego aplico".
2. **Overrides solo para valores por instancia**: posición, referencias únicas, un color distinto. Si el override es estructural, va al Prefab.
3. **`Apply` empuja cambios de la instancia al asset** y afecta a todas las instancias. `Revert` los descarta. Antes de `Apply`, confirma que no estás pisando un override intencional de otra instancia.
4. **Siempre reporta el nivel del cambio**: Prefab base, Variant, override de escena u objeto de escena.

Árbol de decisión completo, semántica de `Apply`/`Revert` y recetas con `PrefabUtility`: `referencias/prefabs-y-overrides.md`.

## Edición segura desde scripts de Editor

Cuando modifiques escenas o Prefabs por código:

- `Undo.RegisterCreatedObjectUndo` / `Undo.RecordObject` en cada cambio, o el usuario pierde `Ctrl+Z`.
- `PrefabUtility.InstantiatePrefab` en lugar de `Object.Instantiate`, para conservar el vínculo con el asset.
- `PrefabUtility.EditPrefabContentsScope` para editar Prefabs sin abrirlos a mano.
- `EditorSceneManager.MarkSceneDirty` y guardar la escena al terminar.
- **Nunca dejes objetos temporales** en la escena: si creaste un helper, bórralo en el mismo bloque.

Recetas de código listas: `referencias/api-editor.md`.

## Verificación antes de entregar

Lee la jerarquía resultante y comprueba:

- [ ] No hay objetos sueltos en la raíz fuera del contenedor de setup.
- [ ] No hay nombres con `(1)`, `Copy`, `New`, `GameObject`.
- [ ] Ningún contenedor padre tiene escala no uniforme ni rotación.
- [ ] Los hijos recién emparentados tienen transform local reseteado.
- [ ] Estáticos y dinámicos están en contenedores separados.
- [ ] Cada instancia de Prefab está **conectada** (no es un Prefab roto ni un asset faltante).
- [ ] No hay Prefabs anidados a más de 2 niveles.
- [ ] Los objetos que se mueven no llevan flags estáticos.
- [ ] La escena quedó guardada y sin objetos temporales.

## Entrega

Resumen breve y verificable, siempre en este orden:

1. **Qué se creó o cambió**: contenedores, GameObjects, Prefabs, Variants.
2. **Configuración de proyecto tocada**: Tags, Layers, Collision Matrix, Static Flags. Si no tocaste nada, dilo.
3. **Dónde vive cada cambio**: Prefab base, Variant, override de escena u objeto de escena.
4. **Qué queda pendiente** para edición manual (por ejemplo: "asignar la referencia del `Canvas` en el Inspector").

## Anti-patrones

| Anti-patrón | Por qué duele | Haz esto |
|---|---|---|
| Todo en la raíz | Imposible saber qué pertenece a qué | Un contenedor por función |
| `--- SEPARADOR ---` como objeto con lógica | Basura en la jerarquía y en el build | Contenedores reales, vacíos, sin componentes |
| Escalar el padre para "hacerlo más grande" | Deforma hijos, colliders y normales | Escalar la malla, o ajustar cada hijo |
| Instanciar Prefabs y editarlos en escena | Overrides invisibles que se pierden | Prefab Mode o Prefab Variant |
| Marcar todo `Static` | Memoria de batching, bakes erróneos | Flag por flag, justificado |
| Tag nuevo por cada tipo de enemigo | Deuda imposible de renombrar | Componente o ScriptableObject |
| Construir la escena en `Awake()` | No editable, no depurable | Armarla en el Editor |
| `Apply` a ciegas en un Prefab compartido | Pisa ajustes de otras instancias | Revisar overrides antes de aplicar |

## Referencias

| Archivo | Léelo cuando… |
|---|---|
| `referencias/plantillas-escena.md` | Necesites la jerarquía completa de un tipo de escena concreto |
| `referencias/prefabs-y-overrides.md` | Tengas que decidir entre Prefab, Variant o instancia, o resolver overrides |
| `referencias/static-flags-y-layers.md` | Ajustes Static Flags, Layers, Tags o Collision Matrix |
| `referencias/api-editor.md` | Vayas a modificar escenas o Prefabs por código |
