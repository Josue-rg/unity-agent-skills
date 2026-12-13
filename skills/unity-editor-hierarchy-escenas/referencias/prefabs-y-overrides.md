# Prefabs y overrides

Referencia de `unity-editor-hierarchy-escenas`. Léela cuando haya que decidir la forma de un Prefab o resolver un override.

---

## 1. Árbol de decisión

```
¿Se usa en más de un sitio o más de una vez?
├── No  → objeto de escena. Fin.
└── Sí  → ¿Existe ya un Prefab que hace el 80 %?
          ├── No  → Prefab nuevo.
          └── Sí  → ¿La diferencia es un valor (color, vida, velocidad)?
                    ├── Sí, y son pocos valores → instancia con override
                    │   (o ScriptableObject de datos, si son muchos)
                    └── Sí, y hay estructura o hijos distintos → Prefab Variant
```

Un **Prefab Variant** es la respuesta cuando dos entidades comparten forma y difieren en contenido: `Chest_Normal`, `Chest_Rare`, `Chest_Legendary` son Variants de `Chest_Base`.

---

## 2. Qué es un override

Cualquier diferencia entre una instancia y su Prefab base:

| Tipo de override | Ejemplo | ¿Aceptable? |
|---|---|---|
| Transform | posición, rotación | Sí, es el uso normal |
| Referencia | un `Transform` objetivo único | Sí |
| Valor de componente | vida 150 en vez de 100 | Sí, si es intencional |
| Hijo agregado o eliminado | un escudo extra en un enemigo | Solo si es Variant |
| Componente agregado | `Rigidbody` extra | Solo si es Variant |

Regla: **si el override cambia la forma, no es un override, es otro Prefab.**

---

## 3. Apply y Revert

| Acción | Qué hace | Cuándo |
|---|---|---|
| **Apply All** | Copia todos los overrides de la instancia al asset | Nunca a ciegas en un Prefab compartido |
| **Apply (propiedad)** | Copia esa propiedad al asset | Cuando el valor debe ser el nuevo default |
| **Revert All** | Descarta los overrides de la instancia | Para volver al estado del asset |
| **Revert (propiedad)** | Descarta un override concreto | Para quitar un cambio accidental |

Peligro real: `Apply All` sobre una instancia sube también la **posición** y los valores únicos de esa instancia. Todas las demás instancias se mueven. Siempre revisa la lista de overrides antes de aplicar.

---

## 4. Prefab Mode

Doble clic en el asset. Es un escenario aislado; nada de la escena está visible.

- Es el lugar correcto para cambios estructurales.
- Los cambios se guardan al salir (o con `Ctrl+S`).
- `Auto Save` desactivado en equipos: evita commits a medio hacer.
- Si editas en Prefab Mode y ves objetos de la escena, estás en modo aislado mal configurado, no en Prefab Mode.

---

## 5. Prefabs anidados

Soportado desde Unity 2018.3. El problema no es la anidación, es la profundidad:

| Nivel | Veredicto |
|---|---|
| 1 (Prefab con hijos comunes) | Normal |
| 2 (Prefab dentro de Prefab) | Aceptable si el hijo es una pieza real (`Door`, `Turret`) |
| 3+ | Reestructura: aplana o usa Variant |

Señal de alarma: para cambiar un valor tienes que abrir tres Prefabs y adivinar cuál gana. Si pasa, la jerarquía está mal.

Un Prefab que solo existe para agrupar no aporta: usa un `GameObject` contenedor dentro del Prefab padre.

---

## 6. Prefab Variant: cómo se crea y qué hereda

**Editor:** arrastra una instancia del Prefab base a la ventana Project. Eso crea un Variant.

**Herencia:**

- Cambios en el base → se propagan al Variant, salvo lo que el Variant haya sobrescrito.
- Cambios en el Variant → no tocan el base.
- Un Variant puede ser base de otro Variant, pero no lo hagas sin motivo.

Casos donde un Variant gana claramente:

- Enemigos con los mismos huesos y distinto aspecto/valores.
- Props con la misma forma y distintos materiales.
- Variantes de UI con el mismo layout y distinto contenido.

Casos donde un Variant es peor que un Prefab nuevo:

- El Variant sobrescribe el 70 % del base. Ya no hereda nada útil.
- El Variant elimina la mitad de los hijos. La herencia estorba.

---

## 7. Instanciar sin romper el vínculo

```csharp
// Bien: conserva el vínculo con el asset
var instance = (GameObject)PrefabUtility.InstantiatePrefab(prefabAsset, scene);
Undo.RegisterCreatedObjectUndo(instance, "Instanciar " + prefabAsset.name);

// Mal: crea un clon sin vínculo, invisible para overrides
var clone = Object.Instantiate(prefabAsset);
```

`Object.Instantiate` en runtime está bien (el vínculo no importa ahí). En el Editor, casi nunca.

---

## 8. Diagnóstico rápido

| Síntoma | Causa probable |
|---|---|
| El objeto está en negrita en la Hierarchy | Es una instancia con overrides |
| El nombre aparece en azul | Es un Prefab asset (en Project) |
| `Missing Prefab` en rojo | El asset base se eliminó o se movió |
| Un cambio no aparece en otras instancias | Se hizo como override, no en Prefab Mode |
| Un `Apply` movió objetos de otra escena | Se aplicó la posición de una instancia |
