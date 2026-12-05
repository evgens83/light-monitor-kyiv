"""Read-only source/parser check; never sends Telegram messages or writes state."""
import main


def check():
    cfg = main.load_config()
    assert cfg['settings']['region'] == 'kyiv', 'Expected region kyiv'
    assert cfg['settings']['groups'] == ['GPV11.1'], 'Expected group GPV11.1'
    assert cfg['sources']['github']['enabled'] is True, 'GitHub must be enabled'
    assert cfg['sources']['yasno']['enabled'] is False, 'Yasno must stay disabled'
    data = main.fetch_github(cfg)
    assert data, 'GitHub fetch failed'
    status = data.get('lastUpdateStatus', {})
    assert status.get('ok') is True and status.get('code') == 200, status
    assert status.get('status') == 'parsed', status
    fact = data['fact']['data']
    assert fact, 'Empty fact.data'
    for timestamp in sorted(fact, key=int)[:2]:
        hours = fact[timestamp]['GPV11.1']
        assert set(hours) == {str(h) for h in range(1, 25)}, 'Expected 24 hours'
        assert set(hours.values()) <= {'yes', 'no', 'first', 'second'}, hours
    schedules = main.extract_github(data, cfg)
    assert schedules.get('GPV11.1'), 'No parsed schedule'
    for date, day in schedules['GPV11.1'].items():
        slots = day['slots']
        assert day['status'] == 'pending' or (
            len(slots) == 48 and all(isinstance(s, bool) for s in slots)
        ), day
        print(f"{date}: {day['status']}, slots={len(slots) if slots else 0}")
    assert main.format_msg(schedules, {}, cfg), 'No formatted message'
    url = cfg['sources']['github'].get('url', main.GITHUB_URL)
    print(f"OK: {url.format(region='kyiv')}")
    print(f"lastUpdated: {data.get('lastUpdated')}; Yasno disabled")


if __name__ == '__main__':
    check()
