"""Audit built-site links without credentials or false private-PDF 404 reports.

Run after build.py. Reports separate definitive missing public URLs from login,
robot/rate limits, transient service failures and unverified network errors.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from html.parser import HTMLParser
import json
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == 'a' and values.get('href'):
            self.urls.append(values['href'])


def network_url(url):
    """Fragments are browser-only; timestamped YouTube links share one target."""
    parts = urlsplit(url)
    query = parts.query
    if parts.hostname in ('www.youtube.com', 'youtube.com') and parts.path == '/watch':
        query = urlencode([(key, value) for key, value in parse_qsl(query) if key != 't'])
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, ''))


def access_requirement(url):
    parts = urlsplit(url)
    host = (parts.hostname or '').lower()
    if host == 'blackboard.wm.edu':
        return 'Institutional Blackboard course access is required; not checked anonymously.'
    if host == 'github.com' and parts.path.split('/')[1:3] == ['gregconradismith', 'nsci-apsc351-cellular-biophysics-and-modeling-private']:
        return 'Private GitHub companion access is required; anonymous 404 is not a missing-file test.'
    if host.endswith('.proxy.wm.edu') or host == 'proxy.wm.edu':
        return 'W&M proxy sign-in is required; the institutional route is preserved.'
    return None


def login_destination(url):
    parts = urlsplit(url)
    host_labels = (parts.hostname or '').lower().split('.')
    return bool(set(host_labels) & {'login', 'signin', 'sso', 'auth', 'idp'}) or any(
        token in parts.path.lower() for token in ('/login', '/signin', '/shibboleth', '/saml')
    )


def classification(url, status, final_url):
    if access_requirement(url):
        return 'access_required'
    if login_destination(final_url) or status in (401, 402):
        return 'access_required'
    if status in (404, 410):
        return 'broken'
    if status == 403:
        return 'blocked_or_restricted'
    if status == 429:
        return 'rate_limited'
    if status is not None and status >= 500:
        return 'temporarily_unavailable'
    if status is not None and 200 <= status < 300:
        return 'reachable'
    return 'unverified'


class Redirects(HTTPRedirectHandler):
    def __init__(self):
        super().__init__()
        self.chain = []

    def redirect_request(self, request, fp, code, msg, headers, newurl):
        self.chain.append({'from': request.full_url, 'status': code, 'to': newurl})
        return super().redirect_request(request, fp, code, msg, headers, newurl)


def check(url, timeout):
    requirement = access_requirement(url)
    if requirement:
        return {'url': url, 'classification': 'access_required', 'checked': False, 'note': requirement}
    redirects = Redirects()
    opener = build_opener(redirects)
    status, final_url, content_type, error = None, url, None, None
    # GET avoids unreliable HEAD-only 404/405 responses. Read only a short prefix.
    for attempt in range(2):
        try:
            request = Request(url, headers={'User-Agent': 'CourseLinkAudit/1.0', 'Accept': '*/*'})
            with opener.open(request, timeout=timeout) as response:
                status = response.status
                final_url = response.url
                content_type = response.headers.get('Content-Type')
                response.read(4096)
            error = None
        except HTTPError as exc:
            status, final_url, error = exc.code, exc.url, str(exc)
        except (URLError, TimeoutError, OSError, ValueError) as exc:
            status, error = None, str(exc)
        if status not in (429, 500, 502, 503, 504) or attempt == 1:
            break
        time.sleep(1)
    return {'url': url, 'classification': classification(url, status, final_url), 'checked': True,
            'http_status': status, 'final_url': final_url, 'content_type': content_type,
            'attempts': attempt + 1, 'redirects': redirects.chain, 'error': error}


def inventory(root):
    site = json.loads((root / 'content/site.json').read_text())['url'].rstrip('/')
    targets = {}
    for page in sorted((root / 'dist').rglob('*.html')):
        parser = Links()
        parser.feed(page.read_text())
        for raw in parser.urls:
            if urlsplit(raw).scheme not in ('http', 'https') or raw == site or raw.startswith(site + '/'):
                continue
            url = network_url(raw)
            target = targets.setdefault(url, {'original_urls': set(), 'source_pages': set(), 'references': 0})
            target['original_urls'].add(raw)
            target['source_pages'].add(page.relative_to(root / 'dist').as_posix())
            target['references'] += 1
    return {url: {**values, 'original_urls': sorted(values['original_urls']), 'source_pages': sorted(values['source_pages'])}
            for url, values in targets.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, required=True, help='Save report outside dist; it is not student-facing output.')
    parser.add_argument('--workers', type=int, default=3, choices=range(1, 7))
    parser.add_argument('--timeout', type=float, default=12)
    args = parser.parse_args()
    if not 0 < args.timeout <= 30:
        parser.error('--timeout must be between 0 and 30 seconds')
    if not (args.root / 'dist/index.html').exists():
        parser.error('Build the site first with scripts/build.py')
    if (args.root / 'dist').resolve() in args.output.resolve().parents:
        parser.error('The audit report must stay outside dist')
    targets = inventory(args.root)
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        tasks = {executor.submit(check, url, args.timeout): url for url in targets}
        for future in as_completed(tasks):
            url = tasks[future]
            results.append({**future.result(), **targets[url]})
            if len(results) % 25 == 0:
                print(json.dumps({'checked': len(results), 'total': len(targets)}), flush=True)
    counts = Counter(result['classification'] for result in results)
    report = {'checked_at_utc': datetime.now(timezone.utc).isoformat(), 'unique_network_targets': len(targets),
              'summary': dict(sorted(counts.items())), 'scope': 'All external anchor destinations in the checked build; fragments ignored and YouTube timestamps deduplicated for requests only.',
              'interpretation': 'Reachable means an HTTP response, not full-text/student authorization. Public 404/410 are broken; blocked, transient and network-error results need separate review. Known protected destinations are not requested anonymously.',
              'results': sorted(results, key=lambda item: item['url'])}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'output': str(args.output), 'targets': len(targets), 'summary': report['summary']}))
    # A report includes ambiguous outcomes; it does not gate Pages deployment.
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
