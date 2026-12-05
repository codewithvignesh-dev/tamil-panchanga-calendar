from datetime import timedelta

from tamil_panchanga_calendar import all_sankrantis


def test_all_sankrantis_for_a_gregorian_year_are_ordered_and_complete():
    transitions = all_sankrantis(2026)

    assert len(transitions) == 12
    assert [item.datetime_utc for item in transitions] == sorted(
        item.datetime_utc for item in transitions
    )
    assert {item.rasi.value for item in transitions} == set(range(1, 13))

    for previous, following in zip(transitions, transitions[1:]):
        assert timedelta(days=28) < (
            following.datetime_utc - previous.datetime_utc
        ) < timedelta(days=32)