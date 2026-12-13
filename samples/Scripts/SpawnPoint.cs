using UnityEngine;

/// <summary>Mirrors the spawn point in unity-worldbuilding/references/level-content.md.</summary>
public class SpawnPoint : MonoBehaviour
{
    [SerializeField] private bool _playerStart;
    [SerializeField] private int _order;

    public bool IsPlayerStart => _playerStart;
    public int Order => _order;

    private void OnDrawGizmos()
    {
        Gizmos.color = _playerStart ? Color.green : Color.yellow;
        Gizmos.DrawWireSphere(transform.position, 0.5f);
        Gizmos.DrawRay(transform.position, transform.forward * 1.5f);
    }
}
