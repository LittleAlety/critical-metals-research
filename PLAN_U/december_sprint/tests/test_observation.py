from cpfe.observation import classify_measurement

def test_ppm_is_not_lod():
    assert classify_measurement(reported_range_text="ICP-OES ppm scale") == "reported_ppm_scale_only"

def test_explicit_loq():
    assert classify_measurement(loq=.1) == "method_limit_reported"
