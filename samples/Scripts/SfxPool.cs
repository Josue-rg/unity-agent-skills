using UnityEngine;
using UnityEngine.Audio;

/// <summary>Mirrors the pool in unity-audio/SKILL.md.</summary>
public class SfxPool : MonoBehaviour
{
    [SerializeField] private int _size = 12;
    [SerializeField] private AudioMixerGroup _group;
    [SerializeField] private bool _spatial = true;
    [SerializeField] private float _maxDistance = 25f;

    private AudioSource[] _sources;
    private int _next;

    private void Awake()
    {
        _sources = new AudioSource[_size];

        for (int i = 0; i < _size; i++)
        {
            var go = new GameObject($"Sfx_{i}");
            go.transform.SetParent(transform);

            var source = go.AddComponent<AudioSource>();
            source.playOnAwake = false;
            source.outputAudioMixerGroup = _group;
            source.spatialBlend = _spatial ? 1f : 0f;
            source.rolloffMode = AudioRolloffMode.Linear;
            source.minDistance = 1f;
            source.maxDistance = _maxDistance;
            source.dopplerLevel = 0f;
            source.priority = 100;
            _sources[i] = source;
        }
    }

    public void Play(AudioClip clip, Vector3 position, float volume = 1f)
    {
        var source = _sources[_next++ % _size];
        source.Stop();
        source.transform.position = position;
        source.pitch = Random.Range(0.95f, 1.05f);
        source.clip = clip;
        source.volume = volume;
        source.Play();
    }
}
