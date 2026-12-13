# Plantillas de escena

Referencia de `unity-editor-hierarchy-escenas`. Cuatro escenas cubren el 90 % de los proyectos. Copia la plantilla, no la reinventes.

---

## 1. Escena de gameplay

```
Gameplay_Level01
├── ENVIRONMENT            (Static: Batching + ContributeGI + Occluder/Occludee)
│   ├── Static
│   │   ├── Ground
│   │   ├── Walls
│   │   └── Props_Static
│   ├── Dynamic
│   │   ├── Props_Moving
│   │   └── Destructibles
│   ├── Lighting
│   │   ├── Directional Light        (Mixed)
│   │   └── Point Lights             (Baked si no se mueven)
│   └── Reflections
│       └── Reflection Probe
├── GAMEPLAY
│   ├── Spawns
│   ├── Enemies                      (instancias de Prefab)
│   ├── Interactables
│   └── Triggers
├── SYSTEMS
│   └── LevelController
├── UI
│   ├── Canvas_HUD
│   └── EventSystem
└── POST
    └── Global Volume
```

Reglas de esta plantilla:

- `ENVIRONMENT/Static` es lo único que lleva flags estáticos.
- `GAMEPLAY` nunca comparte padre con `ENVIRONMENT`.
- `SYSTEMS` existe solo si la escena no depende de una escena `Bootstrap`.
- `UI` se queda al final: es lo último que se revisa.

---

## 2. Escena Bootstrap (persistente)

Se carga una vez, nunca se descarga. Sus managers sobreviven con `DontDestroyOnLoad`.

```
Bootstrap
├── MANAGERS
│   ├── GameManager
│   ├── AudioManager
│   ├── SaveManager
│   └── SceneLoader
└── PERSISTENT_UI
    ├── Canvas_Fade
    ├── Canvas_Pause
    └── Canvas_Notifications
```

- Un solo `EventSystem` en todo el juego: vive aquí.
- Ningún manager global duplicado en escenas de nivel.
- Si la escena de nivel necesita un manager propio, es de nivel, no global, y va en `SYSTEMS`.

---

## 3. Escena de menú

```
MainMenu
├── CAMERA
│   └── Main Camera
├── ENVIRONMENT
│   └── Background
└── UI
    ├── Canvas_Menu
    └── EventSystem        (solo si no hay Bootstrap cargado)
```

Sin Managers, sin lógica de gameplay. Si necesita audio, lo pide al `AudioManager` del Bootstrap.

---

## 4. Sandbox / laboratorio

```
Sandbox_EnemyAI
├── ENVIRONMENT
│   └── TestGround
├── SUBJECTS
│   └── Enemy_Test
└── DEBUG
    ├── Gizmos
    └── SpawnPoint
```

- Nombre siempre con prefijo `Sandbox_` o `Test_`.
- Nunca se agrega al Build Settings.
- Sirve para probar un sistema aislado; si crece demasiado, se vuelve escena de nivel.

---

## Carga aditiva: cómo se combinan

```
Bootstrap   (siempre cargada)
    └── carga aditiva → MainMenu
    └── carga aditiva → Gameplay_Level01  (+ descarga MainMenu)
```

Reglas:

- Una sola escena "dueña" del flujo. El resto se carga por nombre desde un `SceneLoader`.
- El `SceneLoader` vive en `Bootstrap`, no en la escena de nivel.
- Al cargar aditivamente, define qué escena es **activa** (`SetActiveScene`) antes de instanciar objetos; si no, los objetos nuevos caen en la escena equivocada.

---

## Nómina de escenas

| Prefijo | Uso | Ejemplo |
|---|---|---|
| `Bootstrap` | Arranque único | `Bootstrap` |
| `MainMenu` | Menú principal | `MainMenu` |
| `Gameplay_` | Niveles jugables | `Gameplay_Forest_01` |
| `Sandbox_` | Pruebas | `Sandbox_Combat` |
| `UI_` | Escenas de UI aditivas | `UI_Settings` |

Sin espacios, sin acentos, sin sufijos `_v2`, `_final`, `_final2`. La versión la da el control de versiones, no el nombre.
