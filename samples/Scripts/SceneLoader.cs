using System;
using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Mirrors the loader in unity-scene-loading/SKILL.md.</summary>
public class SceneLoader : MonoBehaviour
{
    [SerializeField] private CanvasGroup _fade;
    [SerializeField] private float _minimumLoadTime = 0.4f;

    private string _currentLevel;
    private bool _isLoading;

    public event Action<Scene> LevelLoaded;
    public bool IsLoading => _isLoading;

    public IEnumerator LoadLevel(string sceneName)
    {
        // One load at a time: a second click must not start a competing coroutine.
        if (_isLoading)
        {
            Debug.LogWarning($"Already loading a level; ignoring '{sceneName}'.", this);
            yield break;
        }

        // Loading the current level additively would duplicate it; do nothing.
        if (sceneName == _currentLevel)
        {
            Debug.Log($"'{sceneName}' is already the current level.", this);
            yield break;
        }

        // Validate before touching anything: never unload a level for a scene that cannot load.
        if (!Application.CanStreamedLevelBeLoaded(sceneName))
        {
            Debug.LogError($"Scene '{sceneName}' is not in Build Settings.", this);
            yield break;
        }

        _isLoading = true;
        try
        {
            yield return Fade(1f);

            var load = SceneManager.LoadSceneAsync(sceneName, LoadSceneMode.Additive);
            if (load == null)
            {
                Debug.LogError($"Could not start loading '{sceneName}'.", this);
                yield return Fade(0f);
                yield break;
            }

            float start = Time.unscaledTime;
            while (!load.isDone) yield return null;
            while (Time.unscaledTime - start < _minimumLoadTime) yield return null;

            var scene = SceneManager.GetSceneByName(sceneName);
            if (!scene.IsValid() || !scene.isLoaded)
            {
                Debug.LogError($"'{sceneName}' loaded but is not available.", this);
                yield return Fade(0f);
                yield break;
            }

            // New level is loaded: make it active before anything is instantiated into it.
            SceneManager.SetActiveScene(scene);

            if (!string.IsNullOrEmpty(_currentLevel))
            {
                var previous = SceneManager.GetSceneByName(_currentLevel);
                if (previous.isLoaded)
                {
                    var unload = SceneManager.UnloadSceneAsync(previous);
                    if (unload != null) yield return unload;
                    else Debug.LogWarning($"Could not unload '{previous.name}'.", this);
                }
            }

            _currentLevel = sceneName;

            // A throwing subscriber must not leave the screen black.
            try { LevelLoaded?.Invoke(scene); }
            catch (Exception exception) { Debug.LogException(exception, this); }

            yield return Fade(0f);
        }
        finally
        {
            _isLoading = false;
        }
    }

    private IEnumerator Fade(float target)
    {
        if (_fade == null) yield break;

        float start = _fade.alpha;
        for (float t = 0f; t < 1f; t += Time.unscaledDeltaTime / 0.2f)
        {
            _fade.alpha = Mathf.Lerp(start, target, t);
            yield return null;
        }
        _fade.alpha = target;
    }
}
