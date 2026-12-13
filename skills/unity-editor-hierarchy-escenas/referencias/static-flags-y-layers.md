# Static Flags, Layers y Tags

Referencia de `unity-editor-hierarchy-escenas`. Todo lo que aquí se toca es **configuración de proyecto**: afecta a todas las escenas y no aparece en el diff de una escena concreta.

---

## 1. Static Flags, uno por uno

`Static` no es un interruptor único. Cada flag activa un sistema distinto.

| Flag | Qué habilita | Costo | Se activa si… |
|---|---|---|---|
| `BatchingStatic` | Combinar mallas en un solo draw call | Memoria extra en el build | La malla no se mueve y comparte material |
| `ContributeGI` | Aporta y recibe luz horneada (lightmaps, light probes) | Tiempo de bake | Debe verse afectado por luces baked |
| `OccluderStatic` | Puede tapar otros objetos (oclusión) | Memoria y CPU de oclusión | Es geometría grande y opaca |
| `OccludeeStatic` | Puede ser tapado | Memoria de oclusión | Es geometría pequeña o media visible |
| `NavigationStatic` | Se hornea en el NavMesh | Tiempo de bake de navegación | Los agentes caminan sobre o alrededor |
| `OffMeshLinkGeneration` | Genera links automáticos entre superficies | Bake de navegación | Hay saltos o caídas navegables |
| `ReflectionProbeStatic` | Aparece en reflection probes horneadas | Memoria de cubemap | Refleja en superficies con probe |

**Nunca actives flags estáticos en algo que se mueve, rota, escala o se activa/desactiva en runtime.** El resultado es geometría fantasma: el bake la incluye donde estaba al hornear y luego se mueve.

Equivalencias y nombres antiguos: `LightmapStatic` → `ContributeGI` (Unity 2019.2+). Si ves ejemplos viejos con `LightmapStatic`, están desactualizados.

---

## 2. Fijar flags por código

```csharp
using UnityEditor;
using UnityEngine;

static void MarcarEstatico(GameObject go)
{
    GameObjectUtility.SetStaticEditorFlags(go,
        StaticEditorFlags.BatchingStatic |
        StaticEditorFlags.ContributeGI |
        StaticEditorFlags.OccludeeStatic);

    EditorUtility.SetDirty(go);
}
```

Para leer lo que ya tiene:

```csharp
var actuales = GameObjectUtility.GetStaticEditorFlags(go);
bool hornea = (actuales & StaticEditorFlags.ContributeGI) != 0;
```

En una instancia de Prefab, cambiar flags crea un **override**. Si el cambio debe valer para todas las instancias, hazlo en Prefab Mode.

---

## 3. Layers

### Cuándo crear uno

Solo si cumple al menos una:

- Necesita colisión distinta al resto.
- Un raycast debe ignorarlo.
- Una cámara debe verlo u ocultarlo.
- Un trigger solo reacciona a él.

Si no cumple ninguna, no es un Layer: es un componente.

### Restricciones

- Índices `0–7` están reservados por Unity. Los Layers de usuario empiezan en `8`.
- Máximo 32 Layers en total. Se agotan rápido: planifícalos.
- El Layer `Default` en un objeto nuevo es casi siempre un error de clasificación.

### Convención de nombres

| Prefijo | Uso | Ejemplo |
|---|---|---|
| `Player_` | Entidades del jugador | `Player_Hitbox` |
| `Enemy_` | Entidades enemigas | `Enemy_Hitbox` |
| `World_` | Geometría | `World_Static` |
| `FX_` | Efectos, partículas | `FX_Transparent` |
| `UI_` | Interfaz | `UI_Overlay` |

---

## 4. Collision Matrix

Vive en `Project Settings → Physics` (3D) y `Physics 2D`. Define qué Layers colisionan entre sí.

- Es global: un cambio afecta a todas las escenas.
- Quitar una colisión rompe triggers existentes en silencio.
- `Physics.IgnoreLayerCollision(a, b, true)` en runtime **no persiste**: solo vale para esa sesión. No lo uses como configuración.

Si modificas la matriz, repórtalo con el par exacto de Layers y el motivo:

```
Collision Matrix: Player_Hitbox × Player_Hitbox desactivado (evitar autocolisión del jugador)
```

---

## 5. Tags

### Reglas

- Un Tag es un identificador único y puntual: `Player`, `MainCamera`, `Respawn`.
- Nunca para categorías (`Enemy`, `Weapon`) ni estados (`IsDead`).
- Renombrar un Tag rompe referencias en código y en escenas. Agregar es barato; quitar es caro.
- `CompareTag("X")` es más rápido que `gameObject.tag == "X"`.

### Crear un Tag por código

```csharp
using UnityEditor;
using UnityEngine;

static void AgregarTag(string tag)
{
    var asset = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0];
    var so = new SerializedObject(asset);
    var tags = so.FindProperty("tags");

    for (int i = 0; i < tags.arraySize; i++)
        if (tags.GetArrayElementAtIndex(i).stringValue == tag) return;

    tags.InsertArrayElementAtIndex(tags.arraySize);
    tags.GetArrayElementAtIndex(tags.arraySize - 1).stringValue = tag;
    so.ApplyModifiedProperties();
}
```

### Crear un Layer por código

```csharp
static void AgregarLayer(string layer)
{
    var asset = AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0];
    var so = new SerializedObject(asset);
    var layers = so.FindProperty("layers");

    for (int i = 8; i < layers.arraySize; i++)
    {
        var sp = layers.GetArrayElementAtIndex(i);
        if (!string.IsNullOrEmpty(sp.stringValue)) continue;

        sp.stringValue = layer;
        so.ApplyModifiedProperties();
        return;
    }

    Debug.LogError("No quedan Layers libres (máximo 32).");
}
```

---

## 6. Asignar Tag y Layer

```csharp
go.tag = "Player";                              // el Tag debe existir antes
go.layer = LayerMask.NameToLayer("Player_Hitbox");
```

`LayerMask.NameToLayer` devuelve `-1` si el Layer no existe. **Comprueba el `-1`**: asignar `-1` lanza excepción o deja el objeto en un Layer inválido.

```csharp
int layer = LayerMask.NameToLayer("Player_Hitbox");
if (layer < 0) { Debug.LogError("Layer Player_Hitbox no existe"); return; }
go.layer = layer;
```

---

## 7. Checklist

- [ ] Cada Layer nuevo tiene un motivo de física, raycast o culling.
- [ ] Quedan índices libres antes de crear más Layers.
- [ ] La Collision Matrix se revisó después de agregar o quitar Layers.
- [ ] Ningún Tag nuevo duplica una categoría que ya resuelve un componente.
- [ ] Los flags estáticos solo están en objetos que no se mueven jamás.
