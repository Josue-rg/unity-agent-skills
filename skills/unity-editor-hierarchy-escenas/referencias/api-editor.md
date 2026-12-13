# Recetas de API de Editor

Referencia de `unity-editor-hierarchy-escenas`. Todo este código va dentro de una carpeta `Editor/` (o en un assembly con referencia a `UnityEditor`).

Usa siempre `Undo` y guarda la escena: sin eso, el usuario pierde `Ctrl+Z` y el trabajo no queda en disco.

---

## 1. Crear un contenedor

```csharp
using UnityEditor;
using UnityEngine;

static GameObject CrearContenedor(string nombre, Transform padre = null)
{
    var go = new GameObject(nombre);
    Undo.RegisterCreatedObjectUndo(go, "Crear contenedor " + nombre);

    if (padre != null)
        Undo.SetTransformParent(go.transform, padre, "Emparentar " + nombre);

    go.transform.localPosition = Vector3.zero;
    go.transform.localRotation = Quaternion.identity;
    go.transform.localScale = Vector3.one;
    return go;
}
```

---

## 2. Emparentar y resetear

`Undo.SetTransformParent` conserva la posición en el mundo. Por eso hay que resetear el transform local después:

```csharp
static void Emparentar(Transform hijo, Transform padre)
{
    Undo.SetTransformParent(hijo, padre, "Emparentar " + hijo.name);

    hijo.localPosition = Vector3.zero;
    hijo.localRotation = Quaternion.identity;
    hijo.localScale = Vector3.one;

    EditorUtility.SetDirty(hijo);
}
```

Si el offset local es intencional (un arma anclada a una mano), **no** resetees: documenta el valor.

---

## 3. Instanciar un Prefab conservando el vínculo

```csharp
static GameObject InstanciarPrefab(GameObject prefabAsset, Transform padre = null)
{
    var instancia = (GameObject)PrefabUtility.InstantiatePrefab(prefabAsset);
    Undo.RegisterCreatedObjectUndo(instancia, "Instanciar " + prefabAsset.name);

    if (padre != null)
        Emparentar(instancia.transform, padre);

    return instancia;
}
```

`Object.Instantiate` rompe el vínculo con el asset. En el Editor, usa `PrefabUtility.InstantiatePrefab`.

---

## 4. Crear un Prefab desde un objeto de escena

```csharp
static GameObject GuardarComoPrefab(GameObject objetoEscena, string ruta)
{
    var prefab = PrefabUtility.SaveAsPrefabAssetAndConnect(
        objetoEscena, ruta, InteractionMode.UserAction);

    AssetDatabase.SaveAssets();
    return prefab;
}
```

`ruta` empieza por `Assets/` y termina en `.prefab`. `InteractionMode.UserAction` permite el diálogo de reemplazo.

---

## 5. Editar un Prefab existente sin abrirlo

```csharp
using UnityEditor;
using UnityEngine;

static void EditarPrefab(string ruta, System.Action<GameObject> editar)
{
    using (var scope = new PrefabUtility.EditPrefabContentsScope(ruta))
    {
        editar(scope.prefabContentsRoot);
        // se guarda solo al salir del scope; no llames SaveAssets a mano aquí
    }
}
```

Dentro del scope trabajas sobre el contenido del Prefab aislado: no hay escena, no hay objetos temporales, y los cambios se aplican al asset.

---

## 6. Borrar sin dejar basura

```csharp
if (temporal != null)
    Undo.DestroyObjectImmediate(temporal);
```

`Object.Destroy` no existe en modo Editor fuera de Play Mode. `DestroyImmediate` sin `Undo` deja un borrado imposible de deshacer.

Regla: si creaste un helper para calcular algo, bórralo en el mismo método.

---

## 7. Modificar componentes registrando Undo

```csharp
Undo.RecordObject(componente, "Cambiar " + nameof(componente));
componente.algo = nuevoValor;
EditorUtility.SetDirty(componente);
```

Sin `RecordObject`, el cambio no entra en el historial de deshacer.

---

## 8. Guardar y marcar la escena

```csharp
using UnityEditor.SceneManagement;

var escena = EditorSceneManager.GetActiveScene();
EditorSceneManager.MarkSceneDirty(escena);
EditorSceneManager.SaveScene(escena);
```

Para guardar en otra ruta:

```csharp
EditorSceneManager.SaveScene(escena, "Assets/Scenes/Gameplay_Level01.unity");
```

---

## 9. Crear y abrir escenas

```csharp
var escena = EditorSceneManager.NewScene(
    NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);

EditorSceneManager.SaveScene(escena, "Assets/Scenes/Gameplay_Level01.unity");

// Abrir aditivamente
EditorSceneManager.OpenScene("Assets/Scenes/UI_HUD.unity", OpenSceneMode.Additive);

// Definir la escena activa antes de instanciar
SceneManager.SetActiveScene(escena);
```

Si no defines la escena activa, los objetos nuevos caen en la escena equivocada y aparecen "desaparecidos".

---

## 10. Verificador de jerarquía (copiar y usar)

`Assets/Editor/HierarchyAudit.cs`. Detecta los problemas del checklist de la skill.

```csharp
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

public static class HierarchyAudit
{
    [MenuItem("Tools/Audit/Revisar jerarquía")]
    static void Revisar()
    {
        var escena = SceneManager.GetActiveScene();
        int problemas = 0;

        foreach (var raiz in escena.GetRootGameObjects())
        {
            if (raiz.transform.childCount == 0)
            {
                Debug.LogWarning($"[Jerarquía] Objeto suelto en la raíz: {raiz.name}", raiz);
                problemas++;
            }

            foreach (var t in raiz.GetComponentsInChildren<Transform>(true))
            {
                if (t.childCount > 0 && !EscalaUniforme(t.localScale))
                {
                    Debug.LogWarning($"[Jerarquía] Escala no uniforme en padre: {t.name}", t);
                    problemas++;
                }

                if (t.name.Contains("(1)") || t.name.Contains("(Clone)") || t.name.EndsWith(" Copy"))
                {
                    Debug.LogWarning($"[Jerarquía] Nombre autogenerado: {t.name}", t);
                    problemas++;
                }

                if (PrefabUtility.GetPrefabInstanceStatus(t.gameObject) == PrefabInstanceStatus.MissingAsset)
                {
                    Debug.LogWarning($"[Jerarquía] Prefab sin asset: {t.name}", t);
                    problemas++;
                }
            }
        }

        Debug.Log(problemas == 0
            ? $"[Jerarquía] {escena.name}: sin problemas."
            : $"[Jerarquía] {escena.name}: {problemas} problema(s).");
    }

    static bool EscalaUniforme(Vector3 s) =>
        Mathf.Abs(s.x - s.y) < 0.001f && Mathf.Abs(s.y - s.z) < 0.001f;
}
```

---

## 11. Errores frecuentes de API

| Error | Causa | Solución |
|---|---|---|
| `NullReferenceException` en `Undo` | Llamaste `Undo` fuera de un contexto de Editor | Asegura que el script viva en `Editor/` |
| El cambio no se guardó | Falta `SetDirty` o `SaveScene` | `EditorUtility.SetDirty` + `MarkSceneDirty` |
| El objeto aparece en otra escena | No definiste la escena activa | `SceneManager.SetActiveScene` |
| `Object.Destroy` no compila | No existe en Editor fuera de Play Mode | `Undo.DestroyObjectImmediate` |
| El Prefab pierde el vínculo | Usaste `Object.Instantiate` | `PrefabUtility.InstantiatePrefab` |
