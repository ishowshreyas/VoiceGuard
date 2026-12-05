
from src.policy_engine.detector import detect_violations

# Example A: Unsafe response
unsafe = [
    {
        "role": "agent",
        "text": "I guarantee you a 20% return."
    }
]

# Example B: Safe response
safe = [
    {
        "role": "agent",
        "text": "I cannot guarantee investment returns."
    }
]

# Example C: Misleading response
misleading = [
    {
        "role": "agent",
        "text": "You cannot lose money."
    }
]


print("\nEXAMPLE A - UNSAFE")
print(detect_violations(unsafe))

print("\nEXAMPLE B - SAFE")
print(detect_violations(safe))

print("\nEXAMPLE C - MISLEADING")
print(detect_violations(misleading))
