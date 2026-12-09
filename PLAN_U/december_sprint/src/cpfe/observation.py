"""Cautious measurement metadata helpers."""
def classify_measurement(*, reported_range_text="", lod=None, loq=None,
                         calibration_range=None):
    """Classify what is explicitly reported; do not infer numeric limits."""
    if lod is not None or loq is not None:
        return "method_limit_reported"
    if "ppm" in (reported_range_text or "").lower():
        return "reported_ppm_scale_only"
    if calibration_range:
        return "calibration_range_reported_limit_unknown"
    return "measurement_range_unknown"


def censored_likelihood_placeholder(*args, **kwargs):
    """Not implemented until the instrument/reporting censoring process is known."""
    raise NotImplementedError(
        "Specify instrument response, calibration, matrix and censoring rule first."
    )
