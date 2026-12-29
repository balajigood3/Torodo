"""Simple same-minute aggregate error-share rule used for the task review."""
def should_stop(canary_errors, canary_requests, baseline_errors, baseline_requests,
                multiplier=2.0, min_requests=200, min_rate_delta=0.0):
    """Stop on a relative uplift plus optional absolute uplift and volume floor."""
    if canary_requests < min_requests or canary_requests <= 0 or baseline_requests <= 0:
        return False
    canary_share = canary_errors / canary_requests
    baseline_share = baseline_errors / baseline_requests
    return (canary_share > multiplier * baseline_share and
            canary_share - baseline_share >= min_rate_delta)
