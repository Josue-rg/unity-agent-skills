using UnityEngine;

/// <summary>Mirrors the controller in unity-physics-movement/references/character-movement.md.</summary>
[RequireComponent(typeof(CharacterController))]
public class PlayerMotor : MonoBehaviour
{
    [SerializeField] private float _speed = 6f;
    [SerializeField] private float _jumpHeight = 1.2f;
    [SerializeField] private float _gravity = -25f;
    [SerializeField] private LayerMask _groundMask;

    private CharacterController _controller;
    private Vector3 _velocity;
    private bool _grounded;

    private void Awake() => _controller = GetComponent<CharacterController>();

    private void Update()
    {
        // Sphere at the bottom of the capsule, not at the pivot.
        _grounded = Physics.CheckSphere(_controller.bounds.min + Vector3.up * 0.1f, 0.2f, _groundMask);

        if (_grounded && _velocity.y < 0f) _velocity.y = -2f;

        var input = new Vector3(Input.GetAxisRaw("Horizontal"), 0f, Input.GetAxisRaw("Vertical"));
        var move = transform.TransformDirection(input.normalized) * _speed;

        if (Input.GetButtonDown("Jump") && _grounded)
            _velocity.y = Mathf.Sqrt(_jumpHeight * -2f * _gravity);

        _velocity.y += _gravity * Time.deltaTime;
        _controller.Move((move + _velocity) * Time.deltaTime);
    }
}
