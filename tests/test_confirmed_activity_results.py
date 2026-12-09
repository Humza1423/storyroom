from server import activities


def test_all_confirmed_occurrences_survive_a_single_inspection_page(monkeypatch):
    shortlist = [
        {"asset_id": "source", "start_frame": start, "end_frame": start + 60}
        for start in range(0, 600, 120)
    ]
    inspections = []

    def inspect(query, specs, *, diagnostics):
        inspections.append(len(specs))
        verdicts = {}
        for candidate_id, _, _, start, _, _, _, _ in specs:
            verdicts[candidate_id] = {
                "decision": "match",
                "intent": "specific_move",
                "requested_duration_seconds": None,
                "intervals": [
                    {
                        "start_frame": start + offset,
                        "end_frame": start + offset + 20,
                        "continues_before": False,
                        "continues_after": False,
                    }
                    for offset in (0, 30)
                ],
            }
        return verdicts, None

    monkeypatch.setattr(activities.grounding, "inspect_ranges", inspect)
    status = {"has_more": False}
    results = activities.inspect_candidates(
        "project",
        "a kick",
        shortlist,
        {"source": 600},
        {"source": "proxy-hash"},
        status,
    )
    expected = [
        (start + offset, start + offset + 20)
        for start in range(0, 600, 120)
        for offset in (0, 30)
    ]
    assert [(r["start_frame"], r["end_frame"]) for r in results] == expected
    assert [r["rank"] for r in results] == list(range(1, 11))
    assert len({r["id"] for r in results}) == len(expected)
    assert inspections == [5]
    assert status["checked_candidates"] == 5
    assert not status["has_more"] and not status["incomplete"]
