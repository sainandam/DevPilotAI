"""DevPilot AI verifier tests."""

def test_internet_verifier():
    from verifier.internet_verifier import InternetVerifier
    v = InternetVerifier()
    result = v.check_connection()
    assert result.check_name == "Internet connectivity"
