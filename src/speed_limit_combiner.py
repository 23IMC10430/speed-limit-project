"""SpeedLimitCombiner: combines both proposals into one limit (decision H / 21).

The lower limit wins. If a proposal is missing, no combination is possible (decision J).
"""


class MissingProposalError(Exception):
    pass


def combine(weather_light_limit, air_quality_limit):
    if weather_light_limit is None or air_quality_limit is None:
        raise MissingProposalError("at least one proposal is missing")
    return min(weather_light_limit, air_quality_limit)
