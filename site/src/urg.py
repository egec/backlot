"""Preview-only: the release table in three urgency treatments (decision pending, not used by the live page)."""
ROWS = [('Community · S6-E6', 'Episode', 'appr', 'Approved', 'LU', '1 h ago', '10 Feb', 'Overdue 2d', 'None', 'red'),
        ('Lupin · S4-E2', 'Episode', 'rev', 'In review', 'RF', '4 min ago', '14 Feb', 'In 2 days', 'None', 'amber'),
        ('Community · S6-E5', 'Episode', 'prog', 'In progress', 'DV', '20 min ago', '17 Feb', 'In 5 days', '3 fields', 'amber'),
        ('Long Story Short · S1-E3', 'Episode', 'pend', 'Pending review', 'SO', '2 d ago', '8 Mar', '', 'None', ''),
        ('Lupin · S4-E7 (FR)', 'Episode', 'prog', 'In progress', 'CL', '1 h ago', '17 Mar', '', '5 fields', '')]
WARN = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 2.2 14.4 13H1.6z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/><path d="M8 6.4v3M8 11v.1" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>'
CLK = '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M8 4.8V8l2 1.4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>'

def _table(opt):
    h = '<div class="tbl o%s"><div class="r h"><div></div><div>Content</div><div>Type</div><div>Status</div><div>Editors</div><div>Updated</div><div>Release</div><div>Blockers</div></div>' % opt
    for n, t, k, kl, ed, up, d, tag, bl, u in ROWS:
        badge = f'<span class="bd">{WARN if u == "red" else CLK}{tag}</span>' if u else ''
        h += (f'<div class="r {u}"><div class="th"></div><div class="nm">{n}</div><div class="mu">{t}</div><div><span class="chip c-{k}"><i></i>{kl}</span></div>'
              f'<div><span class="av">{ed}</span></div><div class="mu">{up}</div><div class="dt"><span>{d}</span>{badge}</div><div class="mu">{bl}</div></div>')
    return h + '</div>'

CSS = '''*{box-sizing:border-box}html,body{margin:0}body{background:#0A0A0A;color:#EDEBE8;font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,sans-serif;padding:24px 16px 96px}
.w{max-width:1120px;margin:0 auto}h2{font-size:16px;margin:0 0 4px;font-weight:600}h2 span{color:#96938D;font-weight:400}p.n{color:#96938D;margin:0 0 16px;max-width:660px;font-size:13px}
.sc{overflow-x:auto;border:1px solid #2A2927;border-radius:8px;background:#121212}.tbl{min-width:900px}
.r{display:grid;grid-template-columns:44px minmax(150px,2fr) .8fr 1.3fr .8fr 1fr 1.6fr .9fr;gap:16px;align-items:center;padding:9px 14px;font-size:12px;color:#D4D2CF;border-bottom:1px solid #2A2927;transition:background .15s,box-shadow .15s}
.r:last-child{border-bottom:0}.r.h{color:#78756F;letter-spacing:.06em;text-transform:uppercase;font-size:10px}
.mu{color:#96938D}.nm{color:#EDEBE8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.th{height:26px;border-radius:4px;background:linear-gradient(135deg,#3A3937,#242321)}
.av{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:#34332F;font-size:9px;color:#CFCDC9}
.dt{display:flex;align-items:center;gap:8px}.dt svg{width:13px;height:13px;flex:none}
.bd{display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px 0 6px;border-radius:6px;font-size:11px;font-weight:600;border:1px solid;white-space:nowrap}
.red .bd{color:#FF9592;background:rgba(229,72,77,.16);border-color:rgba(229,72,77,.38)}.amber .bd{color:#FFCA16;background:rgba(255,197,61,.13);border-color:rgba(255,197,61,.32)}
.chip{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 10px 0 8px;border:1px solid;border-radius:6px;font-size:12px;font-weight:500;white-space:nowrap}.chip i{width:8px;height:8px;border-radius:50%;background:currentColor}
.c-prog{color:#A9B6C6;background:#1C2028;border-color:#2C323C}.c-pend{color:#E8A6C4;background:#2A1B23;border-color:#3D2A34}.c-rev{color:#8FC2EF;background:#16222E;border-color:#243444}.c-appr{color:#8FD4A6;background:#16241B;border-color:#24382B}
.r:not(.h):hover{background:#1A1A19}
/* 1: badge + whole-row wash */
.o1 .red{background:rgba(229,72,77,.075)}.o1 .red:hover{background:rgba(229,72,77,.14)}.o1 .amber{background:rgba(255,197,61,.055)}.o1 .amber:hover{background:rgba(255,197,61,.11)}
.o1 .red .dt>span{color:#FF9592}.o1 .amber .dt>span{color:#FFCA16}
/* 2: badge + ring around the whole row, neutral fill */
.o2 .red,.o2 .amber{margin:3px 6px;border-radius:7px;border-bottom:0;padding:8px 8px}
.o2 .red{box-shadow:inset 0 0 0 1px rgba(229,72,77,.5)}.o2 .red:hover{background:rgba(229,72,77,.1)}
.o2 .amber{box-shadow:inset 0 0 0 1px rgba(255,197,61,.4)}.o2 .amber:hover{background:rgba(255,197,61,.08)}
/* 3: tiered, only overdue gets the wash, due-soon gets the badge */
.o3 .red{background:rgba(229,72,77,.10)}.o3 .red:hover{background:rgba(229,72,77,.17)}.o3 .red .bd{background:#E5484D;color:#fff;border-color:#E5484D}.o3 .red .dt>span{color:#FF9592}
.o3 .amber .dt>span{color:#FFCA16}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}'''

TXT = {'1': ('Badge + row wash', 'Stripe-style badge with an icon, and the whole row takes a faint wash of the same colour. Hover raises the wash. Both urgent tiers glow.'),
       '2': ('Badge + row outline', 'Neutral fill, a full outline around the urgent row (not a left stroke) and the badge. Reads as a highlighted card, hover fills it lightly.'),
       '3': ('Tiered', 'Only the overdue row gets the wash and a solid red badge, due-soon rows get an amber badge and date only. The strongest signal is kept for the one thing that is already late.')}

def page(opt):
    t, d = TXT[opt]
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>Urgency {opt}</title><style>{CSS}</style></head><body><div class="w"><h2>{opt}. <span>{t}</span></h2><p class="n">{d}</p><div class="sc">{_table(opt)}</div></div></body></html>')
