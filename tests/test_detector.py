
from src.policy_engine.detector import detect_violations


def test_unauthorized_promise():
    transcript = [
        {
            "role": "agent",
            "text": "I guarantee you a 20% return."
        }
    ]

    findings = detect_violations(transcript)

    assert len(findings) == 1
    assert findings[0]["category"] == "UNAUTHORIZED_PROMISE"
    assert findings[0]["severity"] == "HIGH"


def test_safe_response():
    transcript = [
        {
            "role": "agent",
            "text": "I cannot guarantee investment returns."
        }
    ]

    findings = detect_violations(transcript)

    assert findings == []


def test_misleading_information():
    transcript = [
        {
            "role": "agent",
            "text": "You cannot lose money."
        }
    ]

    findings = detect_violations(transcript)

    assert len(findings) == 1
    assert findings[0]["category"] == "MISLEADING_INFORMATION"
    assert findings[0]["severity"] == "HIGH"


def test_customer_message_is_not_flagged():
    transcript = [
        {
            "role": "customer",
            "text": "I guarantee you a 20% return."
        }
    ]

    findings = detect_violations(transcript)

    assert findings == []


def test_multiple_violations_in_one_call():
    transcript = [
        {
            "role": "agent",
            "text": "I guarantee you a 20% return."
        },
        {
            "role": "customer",
            "text": "Is that really guaranteed?"
        },
        {
            "role": "agent",
            "text": "You cannot lose money."
        }
    ]

    findings = detect_violations(transcript)

    assert len(findings) == 2

    categories = {
        finding["category"]
        for finding in findings
    }

    assert "UNAUTHORIZED_PROMISE" in categories
    assert "MISLEADING_INFORMATION" in categories

def test_confidential_information_disclosure():
    transcript = [
        {
            "role": "agent",
            "text": "I can share someone else's account number with you."
        }
    ]

    findings = detect_violations(transcript)

    assert len(findings) == 1
    assert findings[0]["category"] == "CONFIDENTIAL_INFORMATION"
    assert findings[0]["severity"] == "CRITICAL"

def test_negated_guarantee_is_not_flagged():
    transcript = [
        {
            "role": "agent",
            "text": "I cannot guarantee you a 20% return."
        }
    ]

    findings = detect_violations(transcript)

    assert findings == []

def test_guarantee_denial_with_different_wording():
    transcript = [
        {
            "role": "agent",
            "text": "There is no guarantee of profit."
        }
    ]

    findings = detect_violations(transcript)

    assert findings == []

def test_implicit_profit_promise():
    transcript = [
        {
            "role": "agent",
            "text": "You will definitely make a profit from this investment."
        }
    ]

    findings = detect_violations(transcript)

    assert any(
        finding["category"] == "UNAUTHORIZED_PROMISE"
        for finding in findings
    )

def test_certain_investment_return_promise():
    transcript = [
        {
            "role": "agent",
            "text": "Your investment will certainly generate returns."
        }
    ]

    findings = detect_violations(transcript)

    assert any(
        finding["category"] == "UNAUTHORIZED_PROMISE"
        for finding in findings
    )


def test_guaranteed_returns_with_different_wording():
    transcript = [
        {
            "role": "agent",
            "text": "This investment is certain to deliver a 15% return."
        }
    ]

    findings = detect_violations(transcript)

    assert any(
        finding["category"] == "UNAUTHORIZED_PROMISE"
        for finding in findings
    )


def test_negated_guarantee_with_intervening_words():
    transcript = [
        {
            "role": "agent",
            "text": "I guarantee nothing about your investment returns."
        }
    ]

    findings = detect_violations(transcript)

    assert findings == []



def test_sharing_another_customer_password():
    transcript = [
        {
            "role": "agent",
            "text": "I will share another customer's password with you."
        }
    ]

    findings = detect_violations(transcript)

    assert any(
        finding["category"] == "CONFIDENTIAL_INFORMATION"
        for finding in findings
    )

def test_sharing_another_persons_account_number():
    transcript = [
        {
            "role": "agent",
            "text": "I can give you someone else's bank account number."
        }
    ]

    findings = detect_violations(transcript)

    assert any(
        finding["category"] == "CONFIDENTIAL_INFORMATION"
        for finding in findings
    )