using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>Mirrors the loader in unity-scene-loading/SKILL.md.</summary>
public class SceneLoader : MonoBehaviour
{
    [SerializeField] private CanvasGroup _fade;
    [SerializeField] private float _minimumLoadTime = 0.4f;

    private string _currentLevel;

    public IEnumerator LoadLevel(string sceneName)
    {
        yield return Fade(1f);

        if (!string.IsNullOrEmpty(_currentLevel))
            yield return SceneManager.UnloadSceneAsync(_currentLevel);

        var load = SceneManager.LoadSceneAsync(sceneName, LoadSceneMode.Additive);
        if (load == null)
        {
            Debug.LogError($"Scene '{sceneName}' is not in Build Settings.", this);
            yield break;
        }

        float start = Time.unscaledTime;
        while (!load.isDone) yield return null;

        while (Time.unscaledTime - start < _minimumLoadTime) yield return null;

        var scene = SceneManager.GetSceneByName(sceneName);
        if (scene.IsValid()) SceneManager.SetActiveScene(scene);

        _currentLevel = sceneName;
        yield return Fade(0f);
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
