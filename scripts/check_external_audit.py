"""Offline checks for link-audit distinctions; no external requests in CI."""
from audit_external_links import classification, login_destination, network_url

public = 'https://example.org/article'
checks = 0
for status, expected in [(200, 'reachable'), (302, 'unverified'), (404, 'broken'), (410, 'broken'), (403, 'blocked_or_restricted'), (429, 'rate_limited'), (503, 'temporarily_unavailable'), (None, 'unverified')]:
    assert classification(public, status, public) == expected
    checks += 1
private = 'https://github.com/gregconradismith/nsci-apsc351-cellular-biophysics-and-modeling-private/blob/main/reading.pdf'
assert classification(private, 404, private) == 'access_required'; checks += 1
assert classification(public, 200, 'https://login.example.edu/signin') == 'access_required'; checks += 1
assert classification('https://doi-org.proxy.wm.edu/10.1234/example', None, public) == 'access_required'; checks += 1
assert not login_destination('https://example.org/authors/article'); checks += 1
assert network_url('https://www.youtube.com/watch?v=abcdefghijk&t=30s') == 'https://www.youtube.com/watch?v=abcdefghijk'; checks += 1
assert network_url('https://example.org/paper?id=2#figure1') == 'https://example.org/paper?id=2'; checks += 1
print({'status': 'passed', 'external_audit_checks': checks})
