#!/usr/bin/env python3
"""Refresh GitHub profile art. Uses only Python's standard library."""
import os, json, urllib.request, datetime, html, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
USER = os.getenv('GITHUB_REPOSITORY_OWNER', 'moumenbt')
TOKEN = os.getenv('GH_TOKEN', '')

def esc(s): return html.escape(str(s), quote=True)
def api(url, data=None):
    headers = {'Accept':'application/vnd.github+json','User-Agent':'pixel-robotics-studio'}
    if TOKEN: headers['Authorization'] = 'Bearer ' + TOKEN
    if data is not None: headers['Content-Type'] = 'application/json'
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp: return json.load(resp)

def monitor(events):
    lines=[]
    for event in events:
        kind=event.get('type',''); repo=event.get('repo',{}).get('name','').split('/')[-1]
        payload=event.get('payload',{})
        if kind=='PushEvent':
            commits=payload.get('commits',[])
            if commits:
                for c in reversed(commits): lines.append(f'{repo}: {c.get("message", "").splitlines()[0] if c.get("message") else "Push"}')
            else: lines.append(f'{repo}: push to {payload.get("ref", "branch").split("/")[-1]}')
        elif kind in ('CreateEvent','PullRequestEvent','IssuesEvent','ReleaseEvent'):
            lines.append(f'{repo}: {kind.removesuffix("Event")}')
    return lines[:5]

def studio(lines):
    if not lines: lines=['No recent public events available.','Research workspace ready.','ROS 2 / MATLAB / Python','Isaac Lab / PyTorch','Awaiting next activity...']
    content=''.join(f'<text x="355" y="{224+i*14}" fill="{"#a7c7c5" if i else "#8de6b2"}">{esc(s[:39])}</text>' for i,s in enumerate(lines[:5]))
    template=(ASSETS/'studio-template.svg').read_text()
    (ASSETS/'studio.svg').write_text(template.replace('{{MONITOR}}',content))

def activity(days=None):
    vals={d['date']:d['contributionCount'] for d in (days or [])}
    end=datetime.datetime.now(datetime.timezone.utc).date(); start=end-datetime.timedelta(days=363); start-=datetime.timedelta(days=(start.weekday()+1)%7)
    weeks=((end-start).days//7)+1
    palette=['#25313d','#18583d','#238450','#38b76b','#79e5a5']
    p=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="216" viewBox="0 0 960 216" role="img" aria-label="GitHub contribution activity">','<rect x="1" y="1" width="958" height="214" rx="12" fill="#151f2c" stroke="#2e3b4b"/>','<g font-family="monospace"><text x="25" y="33" font-size="16" fill="#79e5a5">&gt; CONTRIBUTION ACTIVITY</text>']
    for n in range(weeks*7):
        d=start+datetime.timedelta(days=n)
        if d>end: break
        value=vals.get(d.isoformat(),0)
        level=0 if value==0 else 1 if value<=2 else 2 if value<=5 else 3 if value<=9 else 4
        x=25+(n//7)*12; y=59+(n%7)*12
        p.append(f'<rect x="{x}" y="{y}" width="9" height="9" rx="1" fill="{palette[level]}"><title>{d}: {value if days is not None else "not synced"}</title></rect>')
    shown=[v for k,v in vals.items() if start.isoformat()<=k<=end.isoformat()]
    total=str(sum(shown)) if days is not None else '—'
    active=str(sum(v>0 for v in shown)) if days is not None else '—'
    p.extend([f'<text x="710" y="65" fill="#9fb0c2" font-size="11">CONTRIBUTIONS</text><text x="710" y="95" font-size="30" font-weight="bold" fill="#f1f5f9">{total}</text>',f'<text x="710" y="120" fill="#9fb0c2" font-size="11">ACTIVE DAYS</text><text x="710" y="149" font-size="24" fill="#f1f5f9">{active}</text>',f'<text x="25" y="185" font-size="12" fill="#9fb0c2">{"Public contribution calendar · " + end.isoformat() if days is not None else "Awaiting first GitHub Actions sync"}</text>','<text x="710" y="185" font-size="11" fill="#9fb0c2">LESS</text>'])
    for i,c in enumerate(palette): p.append(f'<rect x="746" y="175" width="10" height="10" fill="{c}" rx="1"/>') if i==0 else p.append(f'<rect x="{746+i*13}" y="175" width="10" height="10" fill="{c}" rx="1"/>')
    p.append('<text x="815" y="185" font-size="11" fill="#9fb0c2">MORE</text></g></svg>')
    (ASSETS/'activity.svg').write_text(''.join(p))

if __name__=='__main__':
    if '--demo' in sys.argv:
        studio(['Autonomous navigation research','Control systems & estimation','Robotics simulation workspace','Python / MATLAB / ROS 2','Awaiting first GitHub sync...']); activity(); sys.exit(0)
    result=api(f'https://api.github.com/users/{USER}/events/public?per_page=30')
    studio(monitor(result))
    query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    result=api('https://api.github.com/graphql',{'query':query,'variables':{'login':USER}})
    if result.get('errors'): raise RuntimeError(result['errors'])
    weeks=result['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    activity([day for week in weeks for day in week['contributionDays']])
