# REVIEW CANDIDATE ONLY. Default disabled. No order or account interfaces.
# Do not deploy: native graph/spec/notification/durability gates remain open.
import asyncio
from binance.strategy.runtime import node, workflow, ctx
from binance.strategy.node.capabilities import datahub_futures_market_data, datahub_futures_symbol_list, notify
# REVIEW ONLY: offline core, no workflow, market fetch, real notification or export.
class _Module:
    pass


def _make_six_field():
    'Independent six-field engineering adapter; no trade count or taker fabrication.'
    import math
    import json
    import numpy as np
    from collections import deque
    class HourState:
    
        def __init__(self, state=None):
            self.s = dict(state) if state is not None else dict(run=0, d=-1, cnt=0, a=0.0, u=0.0, b=0.0, prev=0.0, last_st=0, last_atr=None)
    
        def update(self, h, l, c, ok):
            s = self.s
            prior_st = s['last_st']
            prior_atr = s['last_atr']
            if not ok:
                s.update(run=0, cnt=0, d=-1, a=0.0, last_st=0, last_atr=None)
                return (0, math.nan, math.nan, 0, 0, 0)
            h, l, c = map(float, (h, l, c))
            run, d, cnt, a, u, b, prev = (s[k] for k in ('run', 'd', 'cnt', 'a', 'u', 'b', 'prev'))
            tr = h - l if run == 0 else max(h - l, abs(h - prev), abs(l - prev))
            mid = (h + l) / 2
            run += 1
            badside = 0
            if run <= 10:
                a += tr
                if run == 10:
                    a /= 10.0
                    u = mid + 3 * a
                    b = mid - 3 * a
                    d = -1
                    cnt = 0
            else:
                a = (9 * a + tr) / 10.0
                bu = mid + 3 * a
                bl = mid - 3 * a
                u = min(u, bu) if d == -1 else bu if bu < u or prev > u else u
                b = max(b, bl) if d == 1 else bl if bl > b or prev < b else b
                good = c > u if d == -1 else c < b
                if good:
                    badside = d
                cnt = cnt + 1 if good else 0
                if cnt >= 2:
                    d = -d
                    cnt = 0
            st = d if run >= 101 else 0
            atr = a if st else math.nan
            band = (b if d == 1 else u) if st else math.nan
            breach = badside if st else 0
            flip = st if st and prior_st and (st != prior_st) else 0
            e3 = st if st and breach == st and (run >= 21) and (prior_atr is not None) and (prior_atr > 0) and (-st * (c - band) / prior_atr >= 0.5) else 0
            s.update(run=run, d=d, cnt=cnt, a=a, u=u, b=b, prev=c, last_st=st, last_atr=a if st else None)
            return (st, atr, band, breach, flip, e3)
    MODULES = ('A01', 'B01', 'B02', 'B03', 'C01', 'C02', 'C03')
    class EMAFirst:
    
        def __init__(self):
            self.run = 0
            self.e20 = 0.0
            self.e50 = 0.0
            self.diff = 0.0
            self.hi = None
            self.lo = None
            self.hh = []
            self.ll = []
            self.prev = 0.0
            self.armed = False
            self.prev_st = 0
    
        def step(self, h, l, c, ok, st):
            if not ok:
                self.__init__()
                return (0, 0)
            h, l, c = map(float, (h, l, c))
            self.run += 1
            n = self.run
            ema = 0
            raw = 0
            if n <= 20:
                self.e20 += c
                if n == 20:
                    self.e20 /= 20
            else:
                self.e20 += (c - self.e20) * 2 / 21
            if n <= 50:
                self.e50 += c
                if n == 50:
                    self.e50 /= 50
            else:
                self.e50 += (c - self.e50) * 2 / 51
            if n >= 50:
                nd = self.e20 - self.e50
                if n > 50:
                    if self.diff <= 0 and nd > 0:
                        ema = 1
                    elif self.diff >= 0 and nd < 0:
                        ema = -1
                self.diff = nd
            if n >= 6:
                a, b = (self.hh, self.ll)
                if all((a[2] > a[i] for i in (0, 1, 3, 4))):
                    self.hi = a[2]
                if all((b[2] < b[i] for i in (0, 1, 3, 4))):
                    self.lo = b[2]
            if n >= 2:
                if self.hi is not None and self.prev <= self.hi and (c > self.hi):
                    raw = 1
                    self.hi = None
                if self.lo is not None and self.prev >= self.lo and (c < self.lo):
                    raw = -1
                    self.lo = None
            first = 0
            if st == 0:
                self.armed = False
            elif st != self.prev_st:
                self.armed = self.prev_st != 0
            elif self.armed and raw == st:
                first = raw
                self.armed = False
            self.prev_st = int(st)
            self.prev = c
            self.hh = (self.hh + [h])[-5:]
            self.ll = (self.ll + [l])[-5:]
            return (ema, first)
    def safe(a):
        return np.where(np.isfinite(a), a, None).tolist()
    def unpack(x):
        return np.asarray(x, dtype=float)
    class Stream:
    
        def __init__(self, syms, ban):
            self.syms = list(syms)
            self.ban = np.array(ban, dtype=np.int64)
            self.m = len(syms)
            if self.syms != sorted(set(syms)) or self.ban.shape != (self.m,):
                raise ValueError('roster')
            m = self.m
            self.t = 0
            self.cs = np.zeros(m)
            self.bad = np.zeros(m, np.int64)
            self.prefix = deque([(self.cs.copy(), self.bad.copy())], maxlen=13)
            self.rows = deque(maxlen=13)
            self.hour = deque(maxlen=4)
            self.h = [HourState() for _ in syms]
            self.f = [HourState() for _ in syms]
            self.e = [EMAFirst() for _ in syms]
            self.rh = np.zeros((m, 8))
            self.rf = np.zeros((m, 6))
            self.rank = np.zeros((3, m), np.int8)
            self.prev = np.zeros(m, np.int8)
            self.same = np.zeros(m, bool)
            self.lead = np.zeros(m, bool)
            self.epoch = np.full(m, -1, np.int64)
    
        def step(self, i, row, active):
            row = np.asarray(row, float)
            active = np.asarray(active, bool)
            m = self.m
            if i != self.t or row.shape != (m, 6) or active.shape != (m,):
                raise ValueError('nonsequential or shape')
            present = np.isfinite(row).all(1)
            if np.any(active & (~present | (row[:, 5] <= 0) | (row[:, 4] <= 0))):
                raise ValueError('invalid active row')
            q = i + 1
            out = np.zeros((7, m), np.int8)
            s = self.rh[:, 0].astype(np.int8)
            f = self.rf[:, 0].astype(np.int8)
            flip = self.rh[:, 4].astype(np.int8)
            depth = self.rh[:, 5].astype(np.int8) if q % 4 == 1 else np.zeros(m, np.int8)
            ok = q < self.ban
            if q % 4 == 1:
                for n, r in ((0, 0), (1, 1), (4, 2)):
                    out[n] = np.where(ok & (flip == self.rank[r]), flip, 0)
                for n, col in ((5, 6), (6, 7)):
                    raw = self.rh[:, col].astype(np.int8)
                    g = (raw != 0) & (raw == s) & (raw == self.rank[0]) & ok & (depth != raw) & np.isfinite(self.rh[:, 1]) & (self.rh[:, 1] > 0) & np.isfinite(self.rh[:, 2]) & (self.rh[:, 2] - raw * self.rh[:, 1] > 0)
                    out[n] = np.where(g, raw, 0)
            if q >= 5:
                changed = s != self.prev
                self.same[changed] = (s[changed] != 0) & (self.prev[changed] != 0)
                self.lead[changed] = self.same[changed]
                self.epoch[changed] = q
                self.prev = s.copy()
                fflip = self.rf[:, 4] != 0
                g = fflip & (f == self.rank[0]) & ok & (q > self.epoch)
                same = g & self.same & (f == s) & (depth != f) & np.isfinite(self.rh[:, 1]) & (self.rh[:, 1] > 0) & np.isfinite(self.rh[:, 2]) & (self.rh[:, 2] - f * self.rh[:, 1] > 0)
                lead = g & self.lead & (f != s) & np.isfinite(self.rf[:, 1]) & (self.rf[:, 1] > 0) & np.isfinite(self.rf[:, 2]) & (self.rf[:, 2] - f * self.rf[:, 1] > 0)
                out[2] = np.where(same, f, 0)
                out[3] = np.where(lead, f, 0)
                self.same[same] = False
                self.lead[lead] = False
            self.rf = np.array([x.update(row[z, 1], row[z, 2], row[z, 3], bool(active[z])) for z, x in enumerate(self.f)], float)
            self.cs += np.where(active, row[:, 5], 0)
            self.bad += ~active
            self.hour.append((row.copy(), active.copy()))
            self.t = q
            if q % 4 == 0:
                a = np.stack([x[0] for x in self.hour])
                okh = np.stack([x[1] for x in self.hour]).all(0)
                h = a[:, :, 1].max(0)
                l = a[:, :, 2].min(0)
                c = a[-1, :, 3]
                rs = []
                for z, x in enumerate(self.h):
                    r = x.update(h[z], l[z], c[z], bool(okh[z]))
                    rs.append((*r, *self.e[z].step(h[z], l[z], c[z], bool(okh[z]), r[0])))
                self.rh = np.array(rs, float)
            if q % 16 == 0:
                self.prefix.append((self.cs.copy(), self.bad.copy()))
                self.rows.append((row[:, 3].copy(), present.copy()))
                self.rank[:] = 0
                for lb, idx in ((192, 0), (96, 2)):
                    if q < max(112, lb + 1):
                        continue
                    p = self.prefix[-(lb // 16 + 1)]
                    p96 = self.prefix[-7]
                    old = self.rows[-(lb // 16 + 1)]
                    last = self.rows[-1]
                    ids = np.flatnonzero((q < self.ban) & (self.cs - p96[0] >= 5000000.0) & (self.bad - p[1] == 0) & self.rows[-7][1] & old[1])
                    r = last[0][ids] / old[0][ids] - 1
                    for n, cap in ((idx, 10), *([(1, math.ceil(len(ids) * 0.1))] if idx == 0 else [])):
                        u = np.lexsort((ids, -r))[:cap]
                        b = np.lexsort((ids, r))[:cap]
                        self.rank[n, ids[u[r[u] > 0]]] = 1
                        self.rank[n, ids[b[r[b] < 0]]] = -1
            return out
    
        def checkpoint(self):
            return dict(syms=self.syms, ban=self.ban.tolist(), t=self.t, cs=self.cs.tolist(), bad=self.bad.tolist(), prefix=[(a.tolist(), b.tolist()) for a, b in self.prefix], rows=[(safe(a), b.tolist()) for a, b in self.rows], hour=[(safe(a), b.tolist()) for a, b in self.hour], h=[x.s for x in self.h], f=[x.s for x in self.f], e=[x.__dict__ for x in self.e], rh=safe(self.rh), rf=safe(self.rf), rank=self.rank.tolist(), prev=self.prev.tolist(), same=self.same.tolist(), lead=self.lead.tolist(), epoch=self.epoch.tolist())
    
        @classmethod
        def restore(cls, s):
            x = cls(s['syms'], s['ban'])
            x.t = s['t']
            x.cs = unpack(s['cs'])
            x.bad = np.array(s['bad'], np.int64)
            x.prefix = deque([(unpack(a), np.array(b, np.int64)) for a, b in s['prefix']], maxlen=13)
            x.rows = deque([(unpack(a), np.array(b, bool)) for a, b in s['rows']], maxlen=13)
            x.hour = deque([(unpack(a), np.array(b, bool)) for a, b in s['hour']], maxlen=4)
            x.h = [HourState(a) for a in s['h']]
            x.f = [HourState(a) for a in s['f']]
            x.e = [EMAFirst() for _ in x.syms]
            for e, d in zip(x.e, s['e']):
                e.__dict__.update(d)
            for k, d in [('rh', float), ('rf', float), ('rank', np.int8), ('prev', np.int8), ('same', bool), ('lead', bool), ('epoch', np.int64)]:
                setattr(x, k, np.array(s[k], dtype=d))
            return x
    out = _Module()
    out.HourState = HourState
    out.MODULES = MODULES
    out.EMAFirst = EMAFirst
    out.safe = safe
    out.unpack = unpack
    out.Stream = Stream
    return out
M_six_field = _make_six_field()


def _make_shadow():
    'Closed-bar shadow evaluator. Unit nominal, original archived proxies, never actual execution.\nA q-slot result is released only at closed-bar receipt q+1 or later. Model open != live executable price.\n'
    import math
    import json
    MODULES = ('A01', 'B01', 'B02', 'B03', 'C01', 'C02', 'C03')
    def good(x):
        return math.isfinite(x) and x > 0
    def stop_level(level, side):
        d, a, b = level[:3]
        x = b - side * a
        return float(x) if d == side and good(a) and good(x) else None
    def threshold(x, q):
        s = x['side']
        return x['entry'] * (s - 0.5 + 0.001 * (q - x['q']) / 96) / (s - 0.005 - 0.002)
    def choose(x, q, p, low=None, high=None):
        s = x['side']
        l = threshold(x, q)
        k = x['stop']
        levels = []
        if good(l):
            levels.append((l, 'MARGIN_PROXY'))
        if k is not None:
            levels.append((k, 'HARD_STOP'))
        if low is None:
            if good(l) and s * (p - l) <= 0:
                return (p, 'MARGIN_PROXY_GAP')
            if k is not None and s * (p - k) <= 0:
                return (p, 'HARD_STOP_GAP')
        else:
            extreme = low if s == 1 else high
            for level, why in sorted(levels, key=lambda a: s * a[0], reverse=True):
                if s * (extreme - level) <= 0:
                    return (level, why)
        return None
    class Shadow:
    
        def __init__(self, syms, ban, settle, exit_at):
            self.syms = list(syms)
            self.ban = list(map(int, ban))
            self.settle = list(map(int, settle))
            self.exit_at = list(map(int, exit_at))
            self.last = 0
            self.pending = {}
            self.finished = {}
            self.handoffs = 0
    
        def record(self, key, x, reason, ex=None, carry=None, price=None, available=None):
            p = x['entry']
            s = x['side']
            q = x['q']
            net = None if ex is None else s * (price / p - 1) - 0.002 * (1 + price / p) - 0.001 * (carry - q) / 96
            self.finished[key] = dict(entry=p, native=net, native_reason=reason, exit=ex, exit_price=price, carry_q=carry, available=available)
    
        def step(self, q, row, active, rh, rf, tags, available):
            if q != self.last + 1 or available < q + 1:
                raise ValueError('noncausal slot or receipt')
            self.last = q
            for z, s, ts in tags:
                key = (q, int(z), int(s))
                z = int(z)
                s = int(s)
                if key in self.pending or key in self.finished:
                    raise ValueError('duplicate entry')
                p = float(row[z, 0])
                x = dict(q=q, z=z, side=s, entry=p, aligned=ts[0] != 'B03', stop=None)
                if not active[z] or q >= self.ban[z] or (not good(p)):
                    x['entry'] = None
                    self.record(key, x, 'UNKNOWN_ENTRY', available=available)
                    continue
                self.pending[key] = x
            for key, x in list(self.pending.items()):
                z = x['z']
                s = x['side']
                p = float(row[z, 0])
                entry = x['q'] == q
                if not active[z] or q >= self.settle[z]:
                    self.record(key, x, 'UNKNOWN_HELD', available=available)
                    del self.pending[key]
                    continue
                if not x['aligned'] and rh[z, 0] == s:
                    x['aligned'] = True
                    self.handoffs += 1
                if x['aligned']:
                    x['stop'] = stop_level(rh[z], s)
                else:
                    k = stop_level(rf[z], s)
                    if k is not None:
                        x['stop'] = k
                found = choose(x, q, p)
                carry = q
                if found is None and (not entry):
                    why = 'NOTICE' if q >= self.exit_at[z] else ('FLIP' if q % 4 == 1 and rh[z, 0] == -s else 'E3' if q % 4 == 1 and rh[z, 5] == s else None) if x['aligned'] else 'LEAD_15M_REVERSE' if rf[z, 0] == -s else None
                    if why:
                        found = (p, why)
                if found is None:
                    found = choose(x, q + 1, p, float(row[z, 2]), float(row[z, 1]))
                    carry = q + 1
                if found is not None:
                    self.record(key, x, found[1], q, carry, float(found[0]), available)
                    del self.pending[key]
    
        def tail(self):
            for key, x in list(self.pending.items()):
                self.record(key, x, 'TAIL', available=self.last + 1)
            self.pending.clear()
    
        def checkpoint(self):
            return dict(syms=self.syms, ban=self.ban, settle=self.settle, exit_at=self.exit_at, last=self.last, pending=[[list(k), v] for k, v in sorted(self.pending.items())], finished=[[list(k), v] for k, v in sorted(self.finished.items())], handoffs=self.handoffs)
    
        @classmethod
        def restore(cls, x):
            y = cls(x['syms'], x['ban'], x['settle'], x['exit_at'])
            y.last = x['last']
            y.pending = {tuple(k): v for k, v in x['pending']}
            y.finished = {tuple(k): v for k, v in x['finished']}
            y.handoffs = x['handoffs']
            return y
    out = _Module()
    out.MODULES = MODULES
    out.good = good
    out.stop_level = stop_level
    out.threshold = threshold
    out.choose = choose
    out.Shadow = Shadow
    return out
M_shadow = _make_shadow()


def _make_journal():
    'Local deterministic protocol prototype. No platform, network, storage or delivery calls.'
    import json
    import hashlib
    MODULES = ('A01', 'B01', 'B02', 'B03', 'C01', 'C02', 'C03')
    ARMS = {'reference': ('A01',), 'core': ('A01', 'B03'), 'core_plus': ('A01', 'B03', 'C02'), 'extended': ('A01', 'B03', 'C02', 'C03'), 'all': MODULES}
    SLOT = 900000
    def canonical(value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
    def digest(value):
        return hashlib.sha256(canonical(value)).hexdigest()
    def events_at(identity, cut, rows):
        merged = {}
        for r in rows:
            s = r['symbol']
            side = r['side']
            tags = r['tags']
            if not isinstance(s, str) or not s or type(side) is not int or (side not in (-1, 1)) or (not tags) or any((t not in MODULES for t in tags)):
                raise ValueError('invalid event')
            key = (s, side)
            if key not in merged:
                merged[key] = set()
            merged[key].update(tags)
        out = []
        for (s, side), tags in sorted(merged.items()):
            ts = [t for t in MODULES if t in tags]
            out.append(dict(id=digest([identity, cut, s, side, ts]), symbol=s, side=side, tags=ts))
        return out
    class Lifecycle:
        """Consumes only explicit causal exit facts from separate evaluator, never guesses exits."""
    
        def __init__(self, identity):
            self.identity = identity
            self.active = {a: {} for a in ARMS}
            self.last = None
            self.blocked = False
    
        def step(self, cut, events, exits, complete=True):
            if self.last is not None and cut != self.last + SLOT:
                raise ValueError('missing cut record')
            if self.blocked:
                raise ValueError('lifecycle continuity unknown')
            if not complete:
                if events or exits:
                    raise ValueError('incomplete cut cannot score')
                self.last = cut
                self.blocked = True
                return []
            nxt = {a: {k: dict(v) for k, v in self.active[a].items()} for a in ARMS}
            known = set()
            for fact in exits:
                a = fact['arm']
                k = (fact['symbol'], fact['side'])
                e = nxt[a].get(k)
                if not e or e['episode'] != fact['episode'] or fact['available_cut'] != cut or ((a, k) in known):
                    raise ValueError('unknown exit or causal clock')
                known.add((a, k))
                del nxt[a][k]
            result = []
            for e in events_at(self.identity, cut, events):
                k = (e['symbol'], e['side'])
                opp = (k[0], -k[1])
                tags = e['tags']
                for a, modules in ARMS.items():
                    if not any((t in modules for t in tags)):
                        continue
                    old = nxt[a].get(k)
                    conflict = opp in nxt[a]
                    if old:
                        formal = 'A01' in tags and (not old['formal']) and (old['initiator'] == 'B03')
                        if formal:
                            old['formal'] = True
                        kind = 'CONFIRM' if formal else 'UPDATE'
                        episode = old['episode']
                        init = old['initiator']
                    else:
                        init = next((t for t in MODULES if t in tags and t in modules))
                        episode = e['id']
                        kind = 'NEW'
                        nxt[a][k] = dict(episode=episode, initiator=init, formal='A01' in tags)
                    push = 'IMMEDIATE' if kind == 'NEW' and init in ('A01', 'B03') or kind == 'CONFIRM' else 'CONFIGURABLE' if kind == 'NEW' and init == 'C02' else 'DIGEST' if kind == 'NEW' and init == 'C03' else 'LOG_ONLY'
                    result.append(dict(arm=a, event=e['id'], symbol=k[0], side=k[1], episode=episode, kind=kind, initiator=init, conflict=conflict, push=push))
            self.active = nxt
            self.last = cut
            return result
    def cut_record(identity, cut, received_ms, rows, complete, reason=''):
        if type(cut) is not int or cut % SLOT or type(received_ms) is not int or (received_ms < cut):
            raise ValueError('clock')
        if not complete and (rows or not reason):
            raise ValueError('gap evidence')
        return dict(identity=identity, cut=cut, received_ms=received_ms, status='COMPLETE' if complete else 'GAP', reason=reason, events=events_at(identity, cut, rows), late=received_ms >= cut + SLOT)
    def export_ack(record, external_readback):
        """Caller must supply actual external readback, not log success or local echo."""
        if canonical(record) != canonical(external_readback):
            raise ValueError('export differs')
        return dict(identity=record['identity'], cut=record['cut'], hash=digest(record))
    def allow_overwrite(record, ack):
        if ack != dict(identity=record['identity'], cut=record['cut'], hash=digest(record)):
            raise ValueError('unexported cut')
        return True
    def delivery_intent(record, event_id, kind, existing=None):
        if record['status'] != 'COMPLETE' or record['late'] or kind not in ('NEW', 'CONFIRM') or (event_id not in [e['id'] for e in record['events']]):
            raise ValueError('not eligible for immediate delivery')
        intent = dict(id=digest([record['identity'], event_id, kind]), event=event_id, kind=kind, status='PENDING')
        if existing is not None:
            if existing['id'] != intent['id']:
                raise ValueError('different intent')
            return (dict(existing), False)
        return (intent, True)
    class ExportGuard:
        """Adapter for frozen V3.7C Store; ack stored with bank, cleared when bank replaced.
        Caller must supply genuine independent export readback. No transport implemented.
        """
    
        def __init__(self, store):
            self.store = store
    
        def acknowledge(self, cut, external):
            st = self.store
            cur, health = st.read()
            if 'INVALID' in health:
                raise ValueError('degraded store')
            for bank in ('a', 'b'):
                pair, status = st._load_bank(bank)
                if pair and pair[0]['cut'] == cut:
                    record = pair[1]['cut']
                    ack = export_ack(record, external)
                    key = bank + ':ack'
                    value = canonical(ack).decode('utf-8')
                    proposed = dict(st.kv)
                    proposed[key] = value
                    if st.size(proposed) > st.TOTAL or len(key.encode()) + len(value.encode()) > st.KEY:
                        raise ValueError('ack capacity')
                    st.kv[key] = value
                    if st.kv.get(key) != value:
                        raise ValueError('ack readback')
                    return ack
            raise ValueError('cut unavailable')
    
        def commit(self, state, record, expected):
            st = self.store
            cur, health = st.read()
            if 'INVALID' in health:
                raise ValueError('degraded store')
            if cur and record['q'] != cur[0]['cut']:
                bank = 'b' if cur[0]['bank'] == 'a' else 'a'
                pair, status = st._load_bank(bank)
                if pair:
                    raw = st.kv.get(bank + ':ack')
                    ack = json.loads(raw) if isinstance(raw, str) else None
                    allow_overwrite(pair[1]['cut'], ack)
            return st.commit(state, record, expected)
    out = _Module()
    out.MODULES = MODULES
    out.ARMS = ARMS
    out.SLOT = SLOT
    out.canonical = canonical
    out.digest = digest
    out.events_at = events_at
    out.Lifecycle = Lifecycle
    out.cut_record = cut_record
    out.export_ack = export_ack
    out.allow_overwrite = allow_overwrite
    out.delivery_intent = delivery_intent
    out.ExportGuard = ExportGuard
    return out
M_journal = _make_journal()


def _make_pilot_codec():
    'Local qualification prototype, no network. Typed arrays + exact IEEE64 values.'
    import json
    import hashlib
    import math
    import heapq
    from collections import Counter
    import numpy as np
    def canonical(x):
        return json.dumps(x, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
    def digest(b):
        return hashlib.sha256(b).hexdigest()
    def state_identity(state):
        return digest(canonical(['V37B-typed-v1', state['syms'], state['ban']]))
    def typed(state):
        blocks = []
    
        def node(x):
            if isinstance(x, dict):
                return ['d', [[k, node(v)] for k, v in x.items()]]
            if isinstance(x, list):
                if x and isinstance(x[0], dict) and all((isinstance(v, dict) and list(v) == list(x[0]) for v in x)):
                    return ['c', [[k, node([v[k] for v in x])] for k in x[0]]]
                try:
                    a = np.asarray(x, dtype=object)
                except ValueError as exc:
                    ctx.log("INFO", "CODEC_ARRAY_FALLBACK", {"error_type": type(exc).__name__, "detail": str(exc)[:160]})
                    a = None
                if a is not None and a.size and a.ndim and all((type(v) in (float, int, bool, type(None)) for v in a.flat)):
                    types = {type(v) for v in a.flat}
                    valid = types - {type(None)}
                    if len(valid) == 1:
                        ty = next(iter(valid))
                        dt = {float: '<f8', int: '<i8', bool: 'u1'}[ty]
                        null = np.fromiter((v is None for v in a.flat), bool, a.size)
                        ar = np.array([0 if v is None else v for v in a.flat], dtype=dt)
                        raw = ar.view(np.uint8).reshape(-1, ar.dtype.itemsize).T.copy().tobytes()
                        i = len(blocks)
                        blocks.append(raw)
                        j = None
                        if null.any():
                            j = len(blocks)
                            blocks.append(np.packbits(null).tobytes())
                        return ['a', dt, list(a.shape), i, j]
                return ['l', [node(v) for v in x]]
            return ['v', x]
        meta = node(state)
        header = canonical([meta, [len(b) for b in blocks]])
        return len(header).to_bytes(4, 'little') + header + b''.join(blocks)
    def untyped(raw):
        n = int.from_bytes(raw[:4], 'little')
        meta, sizes = json.loads(raw[4:4 + n])
        pos = 4 + n
        blocks = []
        for size in sizes:
            if not isinstance(size, int) or size < 0 or pos + size > len(raw):
                raise ValueError('block boundary')
            blocks.append(raw[pos:pos + size])
            pos += size
        if pos != len(raw):
            raise ValueError('trailing data')
    
        def node(x):
            typ = x[0]
            if typ == 'd':
                return {k: node(v) for k, v in x[1]}
            if typ == 'c':
                cols = [(k, node(v)) for k, v in x[1]]
                return [dict(zip([k for k, _ in cols], vs)) for vs in zip(*(v for _, v in cols), strict=True)]
            if typ == 'l':
                return [node(v) for v in x[1]]
            if typ == 'v':
                return x[1]
            if typ == 'a':
                _, dt, shape, i, j = x
                dtype = np.dtype(dt)
                count = math.prod(shape)
                if dt not in ('<f8', '<i8', 'u1') or count > 2000000 or len(blocks[i]) != count * dtype.itemsize:
                    raise ValueError('array boundary')
                ar = np.frombuffer(blocks[i], np.uint8).reshape(dtype.itemsize, count).T.copy().reshape(-1).view(dtype)
                if dt == 'u1':
                    ar = ar.astype(bool)
                if j is not None:
                    ar = ar.astype(object)
                    ar[np.unpackbits(np.frombuffer(blocks[j], np.uint8))[:count].astype(bool)] = None
                return ar.reshape(shape).tolist()
            raise ValueError('node type')
        return node(meta)
    def rle(b):
        a = np.frombuffer(b, np.uint8)
        starts = np.r_[0, np.flatnonzero(a[1:] != a[:-1]) + 1]
        ends = np.r_[starts[1:], len(a)]
        out = bytearray()
        last = 0
        for i, j in zip(starts, ends):
            i = int(i)
            j = int(j)
            n = j - i
            v = b[i]
            if n >= 4 or v == 255:
                out.extend(b[last:i])
                last = j
                while n:
                    k = min(n, 255)
                    out.extend((255, k, v))
                    n -= k
        out.extend(b[last:])
        return bytes(out)
    def unrle(b, limit):
        out = bytearray()
        i = 0
        while i < len(b):
            v = b[i]
            i += 1
            if v == 255:
                if i + 2 > len(b) or b[i] == 0:
                    raise ValueError('rle')
                out.extend(bytes([b[i + 1]]) * b[i])
                i += 2
            else:
                out.append(v)
            if len(out) > limit:
                raise ValueError('rle limit')
        if len(out) != limit:
            raise ValueError('rle length')
        return bytes(out)
    def codes(lengths):
        pairs = sorted(((n, v) for v, n in enumerate(lengths) if n))
        res = {}
        code = 0
        last = 0
        for n, v in pairs:
            code <<= n - last
            if code >= 1 << n:
                raise ValueError('invalid tree')
            res[v] = (code, n)
            code += 1
            last = n
        return res
    def huff(b):
        heap = [(n, v, v) for v, n in Counter(b).items()]
        heapq.heapify(heap)
        i = 256
        while len(heap) > 1:
            a = heapq.heappop(heap)
            c = heapq.heappop(heap)
            heapq.heappush(heap, (a[0] + c[0], i, (a[2], c[2])))
            i += 1
        lengths = [0] * 256
    
        def visit(x, n):
            if type(x) == int:
                lengths[x] = max(1, n)
            else:
                visit(x[0], n + 1)
                visit(x[1], n + 1)
        visit(heap[0][2], 0)
        cc = codes(lengths)
        out = bytearray()
        acc = 0
        bits = 0
        for v in b:
            c, n = cc[v]
            acc = acc << n | c
            bits += n
            while bits >= 8:
                bits -= 8
                out.append(acc >> bits)
                acc &= (1 << bits) - 1
        if bits:
            out.append(acc << 8 - bits)
        return len(b).to_bytes(4, 'little') + bytes(lengths) + bytes(out)
    def unhuff(b):
        n = int.from_bytes(b[:4], 'little')
        cc = {pair: v for v, pair in codes(b[4:260]).items()}
        out = bytearray()
        c = 0
        k = 0
        if n > 8000000:
            raise ValueError('huff limit')
        for v in b[260:]:
            for shift in range(7, -1, -1):
                c = c << 1 | v >> shift & 1
                k += 1
                if (c, k) in cc:
                    out.append(cc[c, k])
                    c = k = 0
                    if len(out) == n:
                        return bytes(out)
                if k > 32:
                    raise ValueError('huff invalid')
        raise ValueError('huff truncated')
    ALPH = ''.join((chr(i) for i in range(33, 127) if chr(i) not in ('"', '\\')))
    RADIX = len(ALPH)
    REV = {c: i for i, c in enumerate(ALPH)}
    def text_encode(b):
        out = [str(len(b)) + ':']
        for i in range(0, len(b), 32):
            z = b[i:i + 32]
            n = int.from_bytes(z, 'big')
            count = math.ceil(len(z) * 8 / math.log2(RADIX))
            s = []
            for _ in range(count):
                n, k = divmod(n, RADIX)
                s.append(ALPH[k])
            if n:
                raise ValueError('radix')
            out.append(''.join(reversed(s)))
        return ''.join(out)
    def text_decode(s):
        ns, s = s.split(':', 1)
        size = int(ns)
        out = bytearray()
        pos = 0
        if not 0 < size <= 8000000:
            raise ValueError('text size')
        for i in range(0, size, 32):
            nbytes = min(32, size - i)
            count = math.ceil(nbytes * 8 / math.log2(RADIX))
            n = 0
            if len(s[pos:pos + count]) != count:
                raise ValueError('text truncated')
            for v in s[pos:pos + count]:
                n = n * RADIX + REV[v]
            out.extend(n.to_bytes(nbytes, 'big'))
            pos += count
        if pos != len(s):
            raise ValueError('text trailing')
        return bytes(out)
    def encode(state):
        raw = typed(state)
        b = len(raw).to_bytes(4, 'little') + huff(rle(raw))
        return (text_encode(b), len(raw), len(b))
    def decode(s):
        b = text_decode(s)
        n = int.from_bytes(b[:4], 'little')
        if n > 8000000:
            raise ValueError('raw limit')
        return untyped(unrle(unhuff(b[4:]), n))
    def lzpack(b):
        table = {}
        out = bytearray()
        i = 0
        n = len(b)
        while i < n:
            tagpos = len(out)
            out.append(0)
            tag = 0
            for bit in range(8):
                if i >= n:
                    break
                k = b[i:i + 4]
                p = table.get(k, -1)
                m = 0
                if len(k) == 4 and p >= 0 and (0 < i - p <= 262144):
                    m = 4
                    limit = min(67, n - i)
                    while m < limit and b[p + m] == b[i + m]:
                        m += 1
                if m >= 4:
                    tag |= 1 << bit
                    out.extend((i - p - 1 << 6 | m - 4).to_bytes(3, 'little'))
                    step = m
                else:
                    out.append(b[i])
                    step = 1
                for j in range(i, min(i + step, n - 3)):
                    if len(table) >= 262144:
                        table.clear()
                    table[b[j:j + 4]] = j
                i += step
            out[tagpos] = tag
        return bytes(out)
    def lzunpack(b, limit):
        out = bytearray()
        i = 0
        while i < len(b) and len(out) < limit:
            tag = b[i]
            i += 1
            for bit in range(8):
                if len(out) == limit:
                    break
                if i >= len(b):
                    raise ValueError('dictionary truncation')
                if tag & 1 << bit:
                    if i + 3 > len(b):
                        raise ValueError('dictionary reference truncation')
                    z = int.from_bytes(b[i:i + 3], 'little')
                    i += 3
                    dist = (z >> 6) + 1
                    m = (z & 63) + 4
                    if dist > len(out) or len(out) + m > limit:
                        raise ValueError('dictionary reference')
                    for _ in range(m):
                        out.append(out[-dist])
                else:
                    out.append(b[i])
                    i += 1
        if len(out) != limit or i != len(b):
            raise ValueError('dictionary length')
        return bytes(out)
    def encode_dict(state):
        raw = typed(state)
        b = len(raw).to_bytes(4, 'little') + huff(lzpack(raw))
        return (text_encode(b), len(raw), len(b))
    def decode_dict(s):
        b = text_decode(s)
        n = int.from_bytes(b[:4], 'little')
        if n > 8000000:
            raise ValueError('raw limit')
        return untyped(lzunpack(unhuff(b[4:]), n))
    out = _Module()
    out.canonical = canonical
    out.digest = digest
    out.state_identity = state_identity
    out.typed = typed
    out.untyped = untyped
    out.rle = rle
    out.unrle = unrle
    out.codes = codes
    out.huff = huff
    out.unhuff = unhuff
    out.ALPH = ALPH
    out.RADIX = RADIX
    out.REV = REV
    out.text_encode = text_encode
    out.text_decode = text_decode
    out.encode = encode
    out.decode = decode
    out.lzpack = lzpack
    out.lzunpack = lzunpack
    out.encode_dict = encode_dict
    out.decode_dict = decode_dict
    return out
M_pilot_codec = _make_pilot_codec()


def _make_schema_codec():
    'Lossless state schema transform. Numeric views only; no prohibited imports.'
    import copy
    import numpy as np
    encode_dict = M_pilot_codec.encode_dict
    decode_dict = M_pilot_codec.decode_dict
    canonical = M_pilot_codec.canonical
    def pack_series(a, kind):
        o = np.asarray(a, dtype=object)
        shape = list(o.shape)
        if kind == 'b':
            if any((type(v) is not bool for v in o.flat)):
                raise ValueError('boolean type')
            return ['b', shape, np.packbits(np.array(o, bool).reshape(-1)).tolist()]
        typ = float if kind == 'f' else int
        if any((v is not None and type(v) is not typ for v in o.flat)):
            raise ValueError('numeric type')
        mask = np.array([v is None for v in o.flat], bool).reshape(o.shape)
        raw = np.asarray(np.where(mask, 0, o), dtype='<f8' if kind == 'f' else '<i8').view('<i8')
        d = raw.copy()
        d[1:] = np.bitwise_xor(raw[1:], raw[:-1])
        return [kind, shape, d.tolist(), np.packbits(mask.reshape(-1)).tolist() if mask.any() else []]
    def unpack_series(s):
        k, shape = s[:2]
        if k == 'b':
            return np.unpackbits(np.array(s[2], np.uint8))[:np.prod(shape)].astype(bool).reshape(shape).tolist()
        a = np.asarray(s[2], dtype='<i8')
        raw = np.bitwise_xor.accumulate(a, axis=0)
        if k == 'f':
            raw = raw.view('<f8')
        if s[3]:
            raw = raw.astype(object)
            raw.reshape(-1)[np.unpackbits(np.asarray(s[3], np.uint8))[:raw.size].astype(bool)] = None
        return raw.reshape(shape).tolist()
    def transform(p):
        p = copy.deepcopy(p)
        st = p['state']
        s = st['stream']
        for k in ('syms', 'ban'):
            if s[k] != st[k]:
                raise ValueError('roster redundancy mismatch')
            s[k] = None
        for k, kind in [('prefix', 'i'), ('rows', 'b'), ('hour', 'b')]:
            arr = s[k]
            s[k] = [pack_series([a[0] for a in arr], 'f'), pack_series([a[1] for a in arr], kind)] if arr else []
        return p
    def inverse(p):
        st = p['state']
        s = st['stream']
        for k in ('syms', 'ban'):
            if s[k] is not None:
                raise ValueError('roster marker')
            s[k] = copy.deepcopy(st[k])
        for k in ('prefix', 'rows', 'hour'):
            if s[k]:
                s[k] = [list(z) for z in zip(*(unpack_series(x) for x in s[k]), strict=True)]
        return p
    def encode(p):
        return encode_dict(transform(p))
    def decode(text):
        return inverse(decode_dict(text))
    out = _Module()
    out.encode_dict = encode_dict
    out.decode_dict = decode_dict
    out.canonical = canonical
    out.pack_series = pack_series
    out.unpack_series = unpack_series
    out.transform = transform
    out.inverse = inverse
    out.encode = encode
    out.decode = decode
    return out
M_schema_codec = _make_schema_codec()


def _make_alias_codec():
    'Exact within-bank aliases, never crosses independent generations.'
    import copy
    import numpy as np
    transform = M_schema_codec.transform
    inverse = M_schema_codec.inverse
    canonical = M_schema_codec.canonical
    encode_dict = M_schema_codec.encode_dict
    decode_dict = M_schema_codec.decode_dict
    def candidates(s):
        for k in ('h', 'f'):
            yield (k + '-atr', s[k], 'last_atr', [r['a'] for r in s[k]])
        yield ('e-prev', s['e'], 'prev', [r['prev'] for r in s['h']])
        for k, src in [('rh', 'h'), ('rf', 'f')]:
            rows = s[src]
            yield (k + '-direction', s[k], 0, [float(r['last_st']) for r in rows])
            yield (k + '-atr', s[k], 1, [r['last_atr'] for r in rows])
            yield (k + '-band', s[k], 2, [r['b'] if r['last_st'] == 1 else r['u'] if r['last_st'] == -1 else None for r in rows])
    def aliases(p):
        p = copy.deepcopy(p)
        s = p['state']['stream']
        masks = {}
        for name, rows, k, pred in list(candidates(s)):
            flags = [r[k] is not None and canonical(r[k]) == canonical(v) for r, v in zip(rows, pred, strict=True)]
            masks[name] = np.packbits(flags).tolist()
            for r, flag in zip(rows, flags, strict=True):
                if flag:
                    r[k] = None
        p['alias_masks'] = masks
        return p
    def unalias(p):
        s = p['state']['stream']
        masks = p.pop('alias_masks')
        for name, rows, k, pred in candidates(s):
            flags = np.unpackbits(np.asarray(masks.pop(name), np.uint8))[:len(rows)].astype(bool)
            for r, v, flag in zip(rows, pred, flags, strict=True):
                if flag:
                    if r[k] is not None or v is None:
                        raise ValueError('alias marker')
                    r[k] = v
        if masks:
            raise ValueError('unexpected alias')
        return p
    def encode(p):
        return encode_dict(transform(aliases(p)))
    def decode(text):
        return unalias(inverse(decode_dict(text)))
    out = _Module()
    out.transform = transform
    out.inverse = inverse
    out.canonical = canonical
    out.encode_dict = encode_dict
    out.decode_dict = decode_dict
    out.candidates = candidates
    out.aliases = aliases
    out.unalias = unalias
    out.encode = encode
    out.decode = decode
    return out
M_alias_codec = _make_alias_codec()


def _make_alias_store():
    'Independent local alias codec store; no native calls.'
    import json
    encode = M_alias_codec.encode
    decode = M_alias_codec.decode
    canonical = M_alias_codec.canonical
    digest = M_pilot_codec.digest
    state_identity = M_pilot_codec.state_identity
    class AliasStore:
        """Assumes single writer, atomic individual string replacement, consistent reads; mocked only."""
        TOTAL = 921600
        KEY = 196608
        CHUNK = 160000
    
        def __init__(self, kv, identity):
            self.kv = kv
            self.identity = identity
    
        def _get(self, k):
            return self.kv.get(k)
    
        def _manifest(self, b):
            return f'{b}:m'
    
        def _chunk(self, b, i):
            return f'{b}:{i}'
    
        def _load_bank(self, b):
            raw = self._get(self._manifest(b))
            if raw is None:
                return (None, 'ABSENT')
            try:
                m = json.loads(raw)
                if m['identity'] != self.identity:
                    raise RuntimeError('identity mismatch')
                if m['bank'] != b or not isinstance(m['gen'], int) or m['gen'] < 1 or (not 1 <= m['n'] <= 6):
                    raise ValueError('manifest')
                chunks = [self._get(self._chunk(b, i)) for i in range(m['n'])]
                if any((not isinstance(c, str) for c in chunks)):
                    raise ValueError('missing chunk')
                packed = ''.join(chunks).encode('ascii')
                if len(packed) != m['bytes'] or digest(packed) != m['hash']:
                    raise ValueError('digest')
                p = decode(packed.decode('ascii'))
                if state_identity(p['state']) != self.identity:
                    raise RuntimeError('roster/notice identity mismatch')
                if p['state']['t'] != m['cut'] or p['cut']['q'] != m['cut'] or p['identity'] != self.identity:
                    raise ValueError('cut binding')
                return ((m, p), 'VALID')
            except (ValueError, KeyError, TypeError, IndexError, OverflowError):
                return (None, 'INVALID')
    
        def read(self):
            a, sa = self._load_bank('a')
            b, sb = self._load_bank('b')
            valid = [v for v in (a, b) if v]
            if not valid:
                if sa == sb == 'ABSENT' and (not any((k.startswith(('a:', 'b:')) for k in self.kv))):
                    return (None, (sa, sb))
                raise ValueError('no valid generation')
            if len(valid) == 2:
                if abs(a[0]['gen'] - b[0]['gen']) != 1:
                    raise ValueError('generation conflict')
                old, new = sorted(valid, key=lambda v: v[0]['gen'])
                if old[0]['cut'] >= new[0]['cut']:
                    raise ValueError('cut conflict')
            return (max(valid, key=lambda v: v[0]['gen']), (sa, sb))
    
        @staticmethod
        def size(kv):
            return sum((len(k.encode()) + len(v.encode()) for k, v in kv.items()))
    
        def commit(self, state, cut, expected):
            cur, health = self.read()
            g = cur[0]['gen'] if cur else 0
            if state_identity(state) != self.identity:
                raise RuntimeError('roster/notice identity mismatch')
            if state['t'] != cut['q']:
                raise ValueError('cut mismatch')
            payload = {'identity': self.identity, 'state': state, 'cut': cut}
            if cur and cut['q'] == cur[0]['cut']:
                if canonical(payload) != canonical(cur[1]):
                    raise ValueError('same cut different payload')
                return 'IDEMPOTENT'
            if expected != g or (cur and cut['q'] != cur[0]['cut'] + 1):
                raise ValueError('stale or noncontiguous')
            if 'INVALID' in health:
                raise ValueError('degraded bank requires audit')
            b = 'b' if cur and cur[0]['bank'] == 'a' else 'a'
            s, _, _ = encode(payload)
            packed = s.encode('ascii')
            chunks = [s[i:i + self.CHUNK] for i in range(0, len(s), self.CHUNK)]
            if len(chunks) > 6:
                raise ValueError('chunk count')
            m = canonical(dict(identity=self.identity, bank=b, gen=g + 1, cut=cut['q'], n=len(chunks), bytes=len(packed), hash=digest(packed))).decode()
            proposal = {k: v for k, v in self.kv.items() if not k.startswith(b + ':')}
            proposal.update({self._chunk(b, i): v for i, v in enumerate(chunks)})
            proposal[self._manifest(b)] = m
            if self.size(proposal) > self.TOTAL or any((len(k.encode()) + len(v.encode()) > self.KEY for k, v in proposal.items())):
                raise ValueError('capacity')
            for k in [self._manifest(b)] + [k for k in self.kv if k.startswith(b + ':') and k != self._manifest(b)]:
                if k in self.kv:
                    del self.kv[k]
            for i, c in enumerate(chunks):
                self.kv[self._chunk(b, i)] = c
            if any((self._get(self._chunk(b, i)) != c for i, c in enumerate(chunks))):
                raise ValueError('readback mismatch')
            self.kv[self._manifest(b)] = m
            chk, _ = self.read()
            if chk[0]['gen'] != g + 1 or canonical(chk[1]) != canonical(payload):
                raise ValueError('commit readback')
            return 'COMMITTED'
    out = _Module()
    out.encode = encode
    out.decode = decode
    out.canonical = canonical
    out.digest = digest
    out.state_identity = state_identity
    out.AliasStore = AliasStore
    return out
M_alias_store = _make_alias_store()


def _make_strict_codec():
    'Local strict boundary around unchanged lossless format. No native execution.'
    import json
    import math
    import numpy as np
    p = M_pilot_codec
    sc = M_schema_codec
    ac = M_alias_codec
    MAX = 8000000
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    def invalid_constant(x):
        raise ValueError('nonfinite JSON')
    def load(s):
        return json.loads(s, object_pairs_hook=pairs, parse_constant=invalid_constant)
    def need(ok, why):
        if not ok:
            raise ValueError(why)
    def integer(x, lo, hi):
        return type(x) is int and lo <= x <= hi
    def text_decode(s):
        need(type(s) is str and 0 < len(s) <= 1000000, 'text bound')
        prefix, sep, body = s.partition(':')
        need(sep and prefix.isascii() and prefix.isdecimal() and (len(prefix) <= 7) and (prefix == str(int(prefix))), 'text prefix')
        n = int(prefix)
        need(0 < n <= MAX, 'text size')
        need(all((c in p.REV for c in body)), 'text alphabet')
        return p.text_decode(s)
    def unhuff(b):
        need(len(b) >= 261, 'huff header')
        n = int.from_bytes(b[:4], 'little')
        need(0 < n <= MAX, 'huff count')
        ls = b[4:260]
        need(max(ls) <= 32 and max(ls) > 0, 'huff lengths')
        cc = {v: k for k, v in p.codes(ls).items()}
        out = bytearray()
        c = k = 0
        for i, v in enumerate(b[260:]):
            for shift in range(7, -1, -1):
                c = c << 1 | v >> shift & 1
                k += 1
                if (c, k) in cc:
                    out.append(cc[c, k])
                    c = k = 0
                    if len(out) == n:
                        need(i == len(b) - 261 and v & (1 << shift) - 1 == 0, 'huff trailing/pad')
                        return bytes(out)
                need(k <= 32, 'huff code')
        raise ValueError('huff truncated')
    def lzunpack(b, n):
        need(0 < n <= MAX, 'raw bound')
        out = bytearray()
        i = 0
        while i < len(b) and len(out) < n:
            tag = b[i]
            i += 1
            for bit in range(8):
                if len(out) == n:
                    need(tag >> bit == 0, 'dictionary pad')
                    break
                need(i < len(b), 'dictionary truncation')
                if tag & 1 << bit:
                    need(i + 3 <= len(b), 'dictionary token')
                    z = int.from_bytes(b[i:i + 3], 'little')
                    i += 3
                    dist = (z >> 6) + 1
                    m = (z & 63) + 4
                    need(dist <= len(out) and len(out) + m <= n, 'dictionary reference')
                    for _ in range(m):
                        out.append(out[-dist])
                else:
                    out.append(b[i])
                    i += 1
        need(i == len(b) and len(out) == n, 'dictionary length')
        return bytes(out)
    def typed(raw):
        need(4 <= len(raw) <= MAX, 'typed length')
        n = int.from_bytes(raw[:4], 'little')
        need(0 < n <= len(raw) - 4, 'header length')
        h = load(raw[4:4 + n])
        need(type(h) is list and len(h) == 2, 'header')
        meta, sizes = h
        need(type(sizes) is list and len(sizes) <= 100000, 'block list')
        pos = 4 + n
        blocks = []
        for size in sizes:
            need(integer(size, 1, MAX) and pos + size <= len(raw), 'block size')
            blocks.append(raw[pos:pos + size])
            pos += size
        need(pos == len(raw), 'trailing bytes')
        used = set()
        nodes = 0
    
        def block(i, size):
            need(integer(i, 0, len(blocks) - 1) and i not in used and (len(blocks[i]) == size), 'block reference')
            used.add(i)
            return blocks[i]
    
        def node(x, depth=0):
            nonlocal nodes
            nodes += 1
            need(nodes <= 500000 and depth <= 64 and (type(x) is list) and (len(x) >= 2), 'node bound')
            t = x[0]
            if t in ('d', 'c'):
                need(len(x) == 2 and type(x[1]) is list, 'column shape')
                ks = set()
                for y in x[1]:
                    need(type(y) is list and len(y) == 2 and (type(y[0]) is str) and (y[0] not in ks), 'duplicate or malformed field')
                    ks.add(y[0])
                    node(y[1], depth + 1)
            elif t == 'l':
                need(len(x) == 2 and type(x[1]) is list, 'list shape')
                for y in x[1]:
                    node(y, depth + 1)
            elif t == 'v':
                need(len(x) == 2 and (x[1] is None or type(x[1]) in (int, str, bool, float)), 'literal')
                need(type(x[1]) is not float or math.isfinite(x[1]), 'nonfinite literal')
            elif t == 'a':
                need(len(x) == 5, 'array fields')
                _, dt, shape, i, j = x
                need(dt in ('<f8', '<i8', 'u1') and type(shape) is list and (1 <= len(shape) <= 8) and all((integer(z, 1, 2000000) for z in shape)), 'array shape')
                count = math.prod(shape)
                need(count <= 2000000, 'array count')
                b = block(i, count * (1 if dt == 'u1' else 8))
                if dt == 'u1':
                    need(all((z <= 1 for z in b)), 'bool value')
                if j is not None:
                    mask = block(j, (count + 7) // 8)
                    need(count % 8 == 0 or mask[-1] & (1 << 8 - count % 8) - 1 == 0, 'null padding')
                    need(any(mask), 'empty null mask')
            else:
                raise ValueError('node type')
        node(meta)
        need(len(used) == len(blocks), 'unused block')
        return p.untyped(raw)
    def mask(xs, n, allow_empty=False):
        need(type(xs) is list and (allow_empty and (not xs) or len(xs) == (n + 7) // 8) and all((integer(z, 0, 255) for z in xs)), 'mask size/type')
        need(not xs or n % 8 == 0 or xs[-1] & (1 << 8 - n % 8) - 1 == 0, 'mask padding')
    def schema(q):
        s = q['state']['stream']
        m = len(q['state']['syms'])
        need(1 <= m <= 1000, 'roster count')
        need(s['syms'] is None and s['ban'] is None, 'roster alias')
        for name, kind in [('prefix', 'i'), ('rows', 'b'), ('hour', 'b')]:
            v = s[name]
            need(type(v) is list and len(v) in (0, 2), 'series columns')
            for i, x in enumerate(v):
                k = 'f' if i == 0 else kind
                need(type(x) is list and len(x) == (3 if k == 'b' else 4) and (x[0] == k), 'series kind')
                shape = x[1]
                need(type(shape) is list and len(shape) == (3 if name == 'hour' and i == 0 else 2) and integer(shape[0], 1, 512) and (shape[1] == m) and (len(shape) == 2 or shape[2] == 6), 'series shape')
                n = math.prod(shape)
                if k == 'b':
                    mask(x[2], n)
                else:
    
                    def valid_bits(a, d):
                        return integer(a, -2 ** 63, 2 ** 63 - 1) if not d else type(a) is list and len(a) == d[0] and all((valid_bits(v, d[1:]) for v in a))
                    need(valid_bits(x[2], shape), 'series integer bits')
                    mask(x[3], n, True)
        names = ['h-atr', 'f-atr', 'e-prev', 'rh-direction', 'rh-atr', 'rh-band', 'rf-direction', 'rf-atr', 'rf-band']
        mm = q['alias_masks']
        need(type(mm) is dict and set(mm) == set(names), 'alias keys')
        for z in mm.values():
            mask(z, m)
        return ac.unalias(sc.inverse(q))
    def decode(s):
        b = text_decode(s)
        need(len(b) > 4, 'dictionary header')
        n = int.from_bytes(b[:4], 'little')
        q = typed(lzunpack(unhuff(b[4:]), n))
        out = schema(q)
        p.canonical(out)
        return out
    out = _Module()
    out.MAX = MAX
    out.pairs = pairs
    out.invalid_constant = invalid_constant
    out.load = load
    out.need = need
    out.integer = integer
    out.text_decode = text_decode
    out.unhuff = unhuff
    out.lzunpack = lzunpack
    out.typed = typed
    out.mask = mask
    out.schema = schema
    out.decode = decode
    return out
M_strict_codec = _make_strict_codec()


def _make_strict_store():
    'Local strict manifest boundary; uses same independent-bank commit protocol.'
    import hashlib
    AliasStore = M_alias_store.AliasStore
    state_identity = M_pilot_codec.state_identity
    decode = M_strict_codec.decode
    load = M_strict_codec.load
    integer = M_strict_codec.integer
    need = M_strict_codec.need
    class StrictStore(AliasStore):
    
        def _load_bank(self, b):
            raw = self._get(self._manifest(b))
            if raw is None:
                return (None, 'ABSENT')
            try:
                need(type(raw) is str and len(raw) <= 4096, 'manifest bound')
                m = load(raw)
                need(type(m) is dict and set(m) == {'identity', 'bank', 'gen', 'cut', 'n', 'bytes', 'hash'}, 'manifest schema')
                if m['identity'] != self.identity:
                    raise RuntimeError('identity mismatch')
                need(m['bank'] == b and integer(m['gen'], 1, 2 ** 63 - 1) and integer(m['cut'], 1, 2 ** 63 - 1) and integer(m['n'], 1, 6) and integer(m['bytes'], 1, 6 * self.CHUNK), 'manifest fields')
                h = m['hash']
                need(type(h) is str and len(h) == 64 and all((z in '0123456789abcdef' for z in h)), 'manifest hash')
                need(m['n'] == (m['bytes'] + self.CHUNK - 1) // self.CHUNK, 'manifest chunk count')
                parts = [self._get(self._chunk(b, i)) for i in range(m['n'])]
                need(all((type(c) is str and len(c) == min(self.CHUNK, m['bytes'] - i * self.CHUNK) for i, c in enumerate(parts))), 'chunk lengths')
                need(all((self._get(self._chunk(b, i)) is None for i in range(m['n'], 6))), 'orphan chunk in committed bank')
                packed = ''.join(parts).encode('ascii')
                need(hashlib.sha256(packed).hexdigest() == h, 'digest')
                p = decode(packed.decode('ascii'))
                need(type(p) is dict and set(p) == {'identity', 'state', 'cut'}, 'payload shape')
                if p['identity'] != self.identity or state_identity(p['state']) != self.identity:
                    raise RuntimeError('roster/notice identity mismatch')
                need(type(p['state']['t']) is int and type(p['cut']['q']) is int and (p['state']['t'] == m['cut'] == p['cut']['q']), 'cut binding')
                return ((m, p), 'VALID')
            except (ValueError, KeyError, TypeError, IndexError, OverflowError, RecursionError):
                return (None, 'INVALID')
    
        def read(self):
            cur, health = super().read()
            if health == ('VALID', 'VALID'):
                a, _ = self._load_bank('a')
                b, _ = self._load_bank('b')
                need(abs(a[0]['cut'] - b[0]['cut']) == 1, 'noncontiguous cut')
            return (cur, health)
    out = _Module()
    out.AliasStore = AliasStore
    out.state_identity = state_identity
    out.decode = decode
    out.load = load
    out.integer = integer
    out.need = need
    out.StrictStore = StrictStore
    return out
M_strict_store = _make_strict_store()


def _make_integrated():
    'Read-only local integration. No exchange APIs. All transport is external and unqualified.'
    import copy
    import json
    import math
    import numpy as np
    Stream = M_six_field.Stream
    MODULES = M_six_field.MODULES
    safe = M_six_field.safe
    Shadow = M_shadow.Shadow
    Lifecycle = M_journal.Lifecycle
    ARMS = M_journal.ARMS
    SLOT = M_journal.SLOT
    events_at = M_journal.events_at
    cut_record = M_journal.cut_record
    digest = M_journal.digest
    canonical = M_journal.canonical
    Store = M_strict_store.StrictStore
    state_identity = M_pilot_codec.state_identity
    def norm(x):
        return json.loads(canonical(x))
    class Runner:
    
        def __init__(self, config):
            self.config = norm(config)
            self.identity = digest(self.config)
            s = config['syms']
            b = config['ban']
            if config['epoch_ms'] % SLOT or not config['run_id'] or (not config['version']):
                raise ValueError('identity')
            self.stream = Stream(s, b)
            self.shadow = Shadow(s, b, config['settle'], config['exit_at'])
            self.lc = Lifecycle(self.identity)
            self.q = 0
            self.last_tags = []
            self.levels = []
            self.blocked = False
            self.qualified = True
    
        def snapshot(self):
            lc = {a: [[list(k), v] for k, v in sorted(self.lc.active[a].items())] for a in ARMS}
            return norm(dict(syms=self.config['syms'], ban=self.config['ban'], t=self.q, identity=self.identity, stream=self.stream.checkpoint(), shadow=self.shadow.checkpoint(), lc=lc, lc_last=self.lc.last, lc_blocked=self.lc.blocked, last_tags=self.last_tags, levels=self.levels, blocked=self.blocked, qualified=self.qualified))
    
        @classmethod
        def restore(cls, config, s):
            x = cls(config)
            if s['identity'] != x.identity:
                raise ValueError('run identity mismatch')
            x.stream = Stream.restore(s['stream'])
            x.shadow = Shadow.restore(s['shadow'])
            x.q = s['t']
            x.lc.active = {a: {tuple(k): v for k, v in s['lc'][a]} for a in ARMS}
            x.lc.last = s['lc_last']
            x.lc.blocked = s['lc_blocked']
            x.last_tags = s['last_tags']
            x.levels = s['levels']
            x.blocked = s['blocked']
            x.qualified = s['qualified']
            if x.shadow.finished or (not x.blocked and (x.stream.t != x.q or x.shadow.last != max(0, x.q - 1))):
                raise ValueError('checkpoint continuity')
            return x
    
        def step(self, q, row, active, received_ms, complete=True, reason=''):
            if self.blocked or q != self.q + 1:
                raise ValueError('blocked or nonsequential')
            cut = self.config['epoch_ms'] + q * SLOT
            if received_ms < cut:
                raise ValueError('premature receipt')
            if not complete:
                rec = cut_record(self.identity, cut, received_ms, [], False, reason)
                self.q = q
                self.blocked = True
                self.qualified = False
                self.lc.step(cut, [], [], False)
                return dict(rec, q=q, exits=[], lifecycle=[], intents=[], qualified=False)
            row = np.asarray(row, float)
            active = np.asarray(active, bool)
            outcomes = []
            facts = []
            if q >= 2:
                m = len(self.config['syms'])
                rh = np.full((m, 8), np.nan)
                rf = np.full((m, 6), np.nan)
                for z, h, f in self.levels:
                    rh[z] = h
                    rf[z] = f
                self.shadow.step(q - 1, row, active, rh, rf, self.last_tags, q)
                for (start, z, side), out in sorted(self.shadow.finished.items()):
                    sym = self.config['syms'][z]
                    unknown = out['exit'] is None
                    if unknown:
                        self.qualified = False
                    outcomes.append(dict(start_q=start, symbol=sym, side=side, model=out, observed_ms=received_ms, censored=unknown))
                    for arm in ARMS:
                        ep = self.lc.active[arm].get((sym, side))
                        if ep and ep['episode'] == self._episode_id(start, z, side):
                            facts.append(dict(arm=arm, symbol=sym, side=side, episode=ep['episode'], available_cut=cut))
                self.shadow.finished.clear()
            rh = self.stream.rh.copy()
            rf = self.stream.rf.copy()
            out = self.stream.step(q - 1, row, active)
            merged = {}
            if self.config['entry_start'] <= q < self.config['entry_end']:
                for k, z in np.argwhere(out != 0):
                    merged.setdefault((int(z), int(out[k, z])), []).append(MODULES[k])
            if any(('B03' in ts and len(ts) > 1 for ts in merged.values())):
                raise ValueError('mixed B03 exit model unqualified')
            tags = [[z, side, ts] for (z, side), ts in sorted(merged.items())]
            rows = [dict(symbol=self.config['syms'][z], side=side, tags=ts) for z, side, ts in tags]
            rec = cut_record(self.identity, cut, received_ms, rows, True)
            life = self.lc.step(cut, rows, facts)
            self.ids = {k: v for k, v in getattr(self, 'ids', {}).items() if k in self.shadow.pending}
            for z, side, ts in tags:
                self.ids[q, z, side] = events_at(self.identity, cut, [dict(symbol=self.config['syms'][z], side=side, tags=ts)])[0]['id']
            keep = sorted({x['z'] for x in self.shadow.pending.values()} | {z for z, _, _ in tags})
            self.levels = [[z, safe(rh[z]), safe(rf[z])] for z in keep]
            self.last_tags = tags
            self.q = q
            intents = []
            if not rec['late']:
                for e in life:
                    if e['arm'] == 'core_plus' and (e['push'] == 'IMMEDIATE' or (self.config.get('push_b', False) and e['push'] == 'CONFIGURABLE')):
                        intents.append(dict(id=digest([self.identity, e['event'], e['kind']]), event=e['event'], kind=e['kind']))
            return dict(rec, q=q, exits=outcomes, lifecycle=life, intents=intents, qualified=self.qualified)
    
        def _episode_id(self, start, z, side):
            return self.ids.get((start, z, side))
    
        def state(self):
            s = self.snapshot()
            s['ids'] = [[list(k), v] for k, v in sorted(getattr(self, 'ids', {}).items())]
            return s
    
        @classmethod
        def from_state(cls, config, s):
            x = cls.restore(config, s)
            x.ids = {tuple(k): v for k, v in s['ids']}
            return x
    class Durable:
        """Local dict-backed protocol. External readback/transport are caller obligations."""
    
        def __init__(self, kv, config):
            self.kv = kv
            self.config = norm(config)
            self.identity = digest(self.config)
            self.store = Store(kv, state_identity(config))
    
        def read(self):
            cur, health = self.store.read()
            if cur and cur[1]['state']['identity'] != self.identity:
                raise ValueError('foreign capture')
            return (cur, health)
    
        def _bank(self, q):
            cur, health = self.read()
            if 'INVALID' in health:
                raise ValueError('degraded')
            for b in ('a', 'b'):
                pair, _ = self.store._load_bank(b)
                if pair and pair[0]['cut'] == q:
                    return (b, pair[1]['cut'])
            raise ValueError('cut unavailable')
    
        def _statuses(self, b, r):
            v = self.kv.get(b + ':delivery')
            s = json.loads(v) if v is not None else dict(cut=r['q'], items={})
            if s['cut'] != r['q'] or any((k not in {i['id'] for i in r['intents']} or v not in ('IN_FLIGHT', 'SENT', 'UNKNOWN', 'EXPIRED') for k, v in s['items'].items())):
                raise ValueError('delivery identity')
            return s
    
        def _write(self, k, value):
            v = canonical(value).decode()
            p = dict(self.kv)
            p[k] = v
            if self.store.size(p) > self.store.TOTAL or len(k.encode()) + len(v.encode()) > self.store.KEY:
                raise ValueError('capacity')
            self.kv[k] = v
            if self.kv.get(k) != v:
                raise ValueError('readback')
    
        def claim(self, q, ident, now_ms):
            b, r = self._bank(q)
            s = self._statuses(b, r)
            if self.kv.get(b + ':ack') is not None:
                raise ValueError('export sealed')
            if ident not in {i['id'] for i in r['intents']}:
                raise ValueError('intent')
            if type(now_ms) is not int or now_ms < r['received_ms']:
                raise ValueError('claim clock')
            if ident in s['items']:
                return False
            if now_ms >= r['cut'] + SLOT:
                s['items'][ident] = 'EXPIRED'
                self._write(b + ':delivery', s)
                return False
            s['items'][ident] = 'IN_FLIGHT'
            self._write(b + ':delivery', s)
            return True
    
        def finish(self, q, ident, status):
            b, r = self._bank(q)
            s = self._statuses(b, r)
            if self.kv.get(b + ':ack') is not None:
                raise ValueError('export sealed')
            if status not in ('SENT', 'UNKNOWN') or s['items'].get(ident) != 'IN_FLIGHT':
                raise ValueError('delivery transition')
            s['items'][ident] = status
            self._write(b + ':delivery', s)
    
        def bundle(self, q):
            b, r = self._bank(q)
            s = self._statuses(b, r)
            if any((s['items'].get(i['id']) not in ('SENT', 'UNKNOWN', 'EXPIRED') for i in r['intents'])):
                raise ValueError('unresolved delivery')
            return dict(record=r, delivery=s)
    
        def ack(self, q, external):
            b, r = self._bank(q)
            v = self.bundle(q)
            if canonical(v) != canonical(external):
                raise ValueError('external readback mismatch')
            self._write(b + ':ack', dict(q=q, hash=digest(v)))
    
        def commit(self, state, record, expected):
            cur, health = self.read()
            if 'INVALID' in health or state['identity'] != self.identity or record['identity'] != self.identity:
                raise ValueError('identity/degraded')
            if cur and record['q'] != cur[0]['cut']:
                b = 'b' if cur[0]['bank'] == 'a' else 'a'
                old, _ = self.store._load_bank(b)
                if old:
                    q = old[0]['cut']
                    v = self.bundle(q)
                    if self.kv.get(b + ':ack') != canonical(dict(q=q, hash=digest(v))).decode():
                        raise ValueError('unexported cut')
            return self.store.commit(state, record, expected)
    
        def advance(self, q, row, active, received_ms, complete=True, reason=''):
            cur, health = self.read()
            if 'INVALID' in health:
                raise ValueError('degraded')
            if cur and cur[0]['cut'] == q:
                return cur[1]['cut']
            x = Runner.from_state(self.config, cur[1]['state']) if cur else Runner(self.config)
            record = x.step(q, row, active, received_ms, complete, reason)
            self.commit(x.state(), record, cur[0]['gen'] if cur else 0)
            return record
    out = _Module()
    out.Stream = Stream
    out.MODULES = MODULES
    out.safe = safe
    out.Shadow = Shadow
    out.Lifecycle = Lifecycle
    out.ARMS = ARMS
    out.SLOT = SLOT
    out.events_at = events_at
    out.cut_record = cut_record
    out.digest = digest
    out.canonical = canonical
    out.Store = Store
    out.state_identity = state_identity
    out.norm = norm
    out.Runner = Runner
    out.Durable = Durable
    return out
M_integrated = _make_integrated()


def _make_boundary():
    'Offline native boundary prototype; never calls SDK. Empty string tombstones only.\nRequires independently verified get/set/keys, single writer and atomic string writes.\n'
    import json
    Durable = M_integrated.Durable
    Runner = M_integrated.Runner
    SLOT = M_integrated.SLOT
    canonical = M_integrated.canonical
    digest = M_integrated.digest
    Store = M_strict_store.StrictStore
    class SetOnly:
    
        def __init__(self, state):
            self.state = state
            self._physical()
    
        @staticmethod
        def allowed(k):
            return k in {f'{b}:{i}' for b in ('a', 'b') for i in ('m', 'delivery', 'ack', *range(6))}
    
        def _physical(self):
            d = {}
            for k in self.state.keys():
                if not self.allowed(k):
                    raise ValueError('foreign key')
                v = self.state.get(k)
                if not isinstance(v, str):
                    raise ValueError('unknown physical value')
                d[k] = v
            return d
    
        @staticmethod
        def sizes(d):
            enc = lambda x: json.dumps(x, ensure_ascii=True, separators=(',', ':')).encode()
            return (len(enc(d)), max((len(enc({k: v})) for k, v in d.items()), default=0))
    
        def keys(self):
            return [k for k, v in self._physical().items() if v != '']
    
        def __iter__(self):
            return iter(self.keys())
    
        def __len__(self):
            return len(self.keys())
    
        def get(self, k, default=None):
            if not self.allowed(k):
                raise ValueError('foreign key')
            v = self.state.get(k)
            if v is None or v == '':
                return default
            if not isinstance(v, str):
                raise ValueError('unknown physical value')
            return v
    
        def __getitem__(self, k):
            v = self.get(k)
            if v is None:
                raise KeyError(k)
            return v
    
        def __contains__(self, k):
            return self.get(k) is not None
    
        def items(self):
            return [(k, self[k]) for k in self.keys()]
    
        def __setitem__(self, k, v):
            if not self.allowed(k) or not isinstance(v, str):
                raise ValueError('key/value')
            d = self._physical()
            d[k] = v
            total, key = self.sizes(d)
            if total > Store.TOTAL or key > Store.KEY:
                raise ValueError('physical capacity')
            self.state[k] = v
            if self.state.get(k) != v:
                raise ValueError('physical readback')
    
        def __delitem__(self, k):
            if k not in self:
                raise KeyError(k)
            self[k] = ''
    class BoundDurable(Durable):
    
        def read(self):
            cur, health = super().read()
            for b in ('a', 'b'):
                pair, _ = self.store._load_bank(b)
                if pair:
                    p = pair[1]
                    if p['state']['identity'] != self.identity or p['cut']['identity'] != self.identity:
                        raise ValueError('foreign run bank')
                    Runner.from_state(self.config, p['state'])
            return (cur, health)
    def bootstrap_window(epoch, cut, now):
        if any((type(v) is not int for v in (epoch, cut, now))) or epoch % (16 * SLOT) or cut % SLOT or (now < cut):
            raise ValueError('epoch/cut/receipt')
        n = (cut - epoch) // SLOT
        required = (now // SLOT * SLOT - epoch) // SLOT + 1
        if n < 404 or required > 500:
            raise ValueError('warmup/access window')
        return n
    def catalog_guard(expected, actual):
        if expected != sorted(set(expected)) or len(set(actual)) != len(actual) or sorted(actual) != expected:
            raise ValueError('roster changed')
    out = _Module()
    out.Durable = Durable
    out.Runner = Runner
    out.SLOT = SLOT
    out.canonical = canonical
    out.digest = digest
    out.Store = Store
    out.SetOnly = SetOnly
    out.BoundDurable = BoundDurable
    out.bootstrap_window = bootstrap_window
    out.catalog_guard = catalog_guard
    return out
M_boundary = _make_boundary()


def _make_txn_store():
    'Operation-local memoization; single writer, consistent raw reads assumed.'
    import copy
    StrictStore = M_strict_store.StrictStore
    BoundDurable = M_boundary.BoundDurable
    state_identity = M_pilot_codec.state_identity
    class TxStore(StrictStore):
    
        def __init__(self, kv, identity):
            super().__init__(kv, identity)
            self.depth = 0
            self.cache = {}
            self.snapshot = None
            self.loads = 0
            self.hits = 0
    
        def _get(self, k):
            if self.snapshot is not None and k in self.snapshot:
                return self.snapshot[k]
            return super()._get(k)
    
        def _load_bank(self, b):
            if not self.depth:
                self.loads += 1
                return super()._load_bank(b)
            keys = [self._manifest(b)] + [self._chunk(b, i) for i in range(6)]
            raw = tuple((super(TxStore, self)._get(k) for k in keys))
            hit = self.cache.get(b)
            if hit is not None and hit[0] == raw:
                self.hits += 1
                return copy.deepcopy(hit[1])
            self.snapshot = dict(zip(keys, raw))
            try:
                self.loads += 1
                out = super()._load_bank(b)
            finally:
                self.snapshot = None
            self.cache[b] = (raw, out)
            return copy.deepcopy(out)
    
        def call(self, fn, *a, **kw):
            self.depth += 1
            try:
                return fn(*a, **kw)
            finally:
                self.depth -= 1
                if not self.depth:
                    self.cache.clear()
                    self.snapshot = None
    def scoped(fn):
    
        def method(self, *a, **kw):
            return self.store.call(fn, self, *a, **kw)
        return method
    class TxDurable(BoundDurable):
    
        def __init__(self, kv, config):
            super().__init__(kv, config)
            self.store = TxStore(kv, state_identity(config))
    
        @scoped
        def read(self, *a, **kw):
            return super().read(*a, **kw)
    
        @scoped
        def _bank(self, *a, **kw):
            return super()._bank(*a, **kw)
    
        @scoped
        def claim(self, *a, **kw):
            return super().claim(*a, **kw)
    
        @scoped
        def finish(self, *a, **kw):
            return super().finish(*a, **kw)
    
        @scoped
        def bundle(self, *a, **kw):
            return super().bundle(*a, **kw)
    
        @scoped
        def ack(self, *a, **kw):
            return super().ack(*a, **kw)
    
        @scoped
        def commit(self, *a, **kw):
            return super().commit(*a, **kw)
    
        @scoped
        def advance(self, *a, **kw):
            return super().advance(*a, **kw)
    out = _Module()
    out.StrictStore = StrictStore
    out.BoundDurable = BoundDurable
    out.state_identity = state_identity
    out.TxStore = TxStore
    out.scoped = scoped
    out.TxDurable = TxDurable
    return out
M_txn_store = _make_txn_store()


Runner = M_integrated.Runner
TxDurable = M_txn_store.TxDurable
SetOnly = M_boundary.SetOnly
canonical = M_journal.canonical
SLOT = M_journal.SLOT


class _CoreRefs:
    pass
core=_CoreRefs()
core.canonical=canonical
core.M_journal=M_journal
core.SLOT=SLOT
core.SetOnly=SetOnly
core.TxDurable=TxDurable
core.Runner=Runner

"""Offline operational-only profile. No actual transport or SDK."""
import json
PROFILE='OPERATIONAL_ONLY_V1'
TERMINAL={'SENT','UNKNOWN','EXPIRED'}
canonical=core.canonical
digest=core.M_journal.digest
SLOT=core.SLOT
class OperationalKV(core.SetOnly):
 @staticmethod
 def allowed(k):return core.SetOnly.allowed(k) or k in ('a:retire','b:retire')
class Operational(core.TxDurable):
 def __init__(self,kv,cfg):
  if cfg.get('profile')!=PROFILE or cfg.get('research_capture') is not False:raise ValueError('distinct operational identity required')
  super().__init__(kv,cfg)
 def ack(self,*a,**kw):raise ValueError('operational-only: no external export acknowledgement')
 def commit(self,state,record,expected):return self.store.call(self._commit_ops,state,record,expected)
 def _commit_ops(self,state,record,expected):
  cur,health=self.read()
  if 'INVALID' in health or state['identity']!=self.identity or record['identity']!=self.identity:raise ValueError('identity/degraded')
  q=record['q'];rec=dict(record)
  if 'operational_retention' in rec:raise ValueError('caller cannot inject retention')
  if cur and q==cur[0]['cut']:
   old=dict(cur[1]['cut']);old.pop('operational_retention')
   if canonical(old)!=canonical(rec) or canonical(cur[1]['state'])!=canonical(state):raise ValueError('same cut different payload')
   return 'IDEMPOTENT'
  g=cur[0]['gen'] if cur else 0
  if expected!=g or (cur and q!=cur[0]['cut']+1):raise ValueError('stale/noncontiguous')
  info=dict(profile=PROFILE,research_capture=False,retired_count=0,last_retired=None)
  if cur:
   prev=cur[1]['cut']['operational_retention']
   if prev['profile']!=PROFILE or prev['research_capture'] is not False:raise ValueError('profile mismatch')
   info=dict(prev);b=cur[0]['bank'];target='b' if b=='a' else 'a';mk=b+':retire';raw=self.kv.get(mk);marker=json.loads(raw) if raw is not None else None
   old,_=self.store._load_bank(target)
   if old:
    bundle=self.bundle(old[0]['cut']) # unresolved intents block retirement
    want=dict(identity=self.identity,next_q=q,retired_q=old[0]['cut'],digest=digest(bundle),count=prev['retired_count']+1)
    if marker is not None and marker!=want:raise ValueError('retirement marker mismatch')
    marker=want
    if raw is None:self._write(mk,marker)
   elif g>=2:
    if marker is None:raise ValueError('missing retirement evidence')
   elif marker is not None:raise ValueError('unexpected retirement marker')
   if marker is not None:
    if set(marker)!={'identity','next_q','retired_q','digest','count'} or marker['identity']!=self.identity or marker['next_q']!=q or marker['retired_q']!=q-2 or marker['count']!=prev['retired_count']+1 or type(marker['digest']) is not str or len(marker['digest'])!=64 or any(c not in '0123456789abcdef' for c in marker['digest']):raise ValueError('retirement marker invalid')
    info.update(retired_count=marker['count'],last_retired={'q':marker['retired_q'],'digest':marker['digest']})
  rec['operational_retention']=info
  return self.store.commit(state,rec,expected)
 def advance(self,q,row,active,received_ms,complete=True,reason=''):
  super().advance(q,row,active,received_ms,complete,reason)
  cur,_=self.read()
  if cur[0]['cut']!=q:raise ValueError('advance readback')
  return cur[1]['cut']
 def consume(self,q,now_ms,send):
  """Local mock only. SENT means interface-reported true, not device receipt."""
  b,rec=self._bank(q)
  for intent in rec['intents']:
   ident=intent['id'];status=self._statuses(b,rec)['items'].get(ident)
   if status in TERMINAL:continue
   if status=='IN_FLIGHT':self.finish(q,ident,'UNKNOWN');continue
   if not self.claim(q,ident,now_ms):continue
   try:
    result=send(intent,rec);status='SENT' if type(result) is dict and result.get('delivered') is True else 'UNKNOWN'
   except Exception:status='UNKNOWN'
   self.finish(q,ident,status)
  return self.bundle(q)

import math
import numpy as np
from datetime import datetime, timezone
SLOT_MS=900000
DAY_MS=86400000
FIELDS=("open","high","low","close","volume","quoteVolume")
def iso_ms(s):
    if not isinstance(s,str) or not s.endswith('Z'):raise ValueError('UTC timestamp required')
    d=datetime.fromisoformat(s[:-1]+'+00:00')-datetime(1970,1,1,tzinfo=timezone.utc)
    if d.microseconds%1000:raise ValueError('submillisecond time')
    return d.days*DAY_MS+d.seconds*1000+d.microseconds//1000

def parse_batch(items, syms, start, cut):
    """Return full fixed grid or raise. No missing-row or unknown-quote imputation."""
    if not (isinstance(start,int) and isinstance(cut,int) and start%SLOT_MS==cut%SLOT_MS==0 and 0<cut-start<=500*SLOT_MS):raise ValueError('window')
    if not 1<=len(syms)<=20 or len(set(syms))!=len(syms):raise ValueError('batch roster')
    if not isinstance(items,list):raise ValueError('items')
    mapped={}
    for item in items:
        symbol=item.get('symbol')
        if symbol not in syms or symbol in mapped:raise ValueError('unexpected/duplicate symbol')
        bars=(item.get('kline') or {}).get('bars')
        if not isinstance(bars,list):raise ValueError('bars missing')
        seen=set();selected={};prev=None
        for b in bars:
            t=iso_ms(b.get('openTime'));close=iso_ms(b.get('closeTime'))
            if t%SLOT_MS or close!=t+SLOT_MS-1 or t in seen or (prev is not None and t<=prev):raise ValueError('grid/duplicate/order')
            seen.add(t);prev=t
            if not start<=t<cut:continue
            vals=[b.get(k) for k in FIELDS]
            if any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in vals):raise ValueError('nonfinite/missing field')
            o,h,l,c,v,q=vals
            if not(0<l<=min(o,c)<=max(o,c)<=h and v>=0 and q>=0 and ((v==0)==(q==0))):raise ValueError('invalid OHLCV/quote')
            selected[t]=vals
        expected=list(range(start,cut,SLOT_MS))
        if list(selected)!=expected:raise ValueError('incomplete grid '+symbol)
        mapped[symbol]=np.asarray([selected[t] for t in expected],float)
    if set(mapped)!=set(syms):raise ValueError('incomplete batch')
    v=np.stack([mapped[s] for s in syms],axis=1)
    return v,(v[:,:,4]>0)&(v[:,:,5]>0)

"""Operational native adapter draft. All I/O injected; no market or notification calls on import."""
import math
import json
import numpy as np
from datetime import datetime, timezone
SLOT_MS=900000
WARM=404
MAX_POSTBOOT=2

def validate(cfg):
    if cfg.get('approved') is not True or cfg.get('profile')!=PROFILE or cfg.get('research_capture') is not False:
        raise ValueError('CONFIG_NOT_APPROVED')
    s=cfg['syms']; m=len(s); e=cfg['epoch_ms']; base=cfg['base_map']
    if not 1<=m<=662 or s!=sorted(set(s)) or set(base)!=set(s) or any(type(base[x]) is not str or not base[x] or base[x]+'USDT'!=x for x in s):
        raise ValueError('ROSTER_IDENTITY')
    if type(e) is not int or e<0 or e%(16*SLOT_MS) or cfg['entry_start']!=WARM+1 or type(cfg['entry_end']) is not int or cfg['entry_end']<=WARM+1:
        raise ValueError('EPOCH_OR_ENTRY_CLOCK')
    for k in ('ban','settle','exit_at'):
        if len(cfg[k])!=m or any(type(x) is not int or x<=0 for x in cfg[k]):raise ValueError('NOTICE_PLAN')
    if not cfg.get('notice_evidence') or type(cfg.get('notice_valid_until_ms')) is not int or cfg['notice_valid_until_ms']<=e+WARM*SLOT_MS:
        raise ValueError('NOTICE_EVIDENCE_REQUIRED')
    if type(cfg.get('push_configured')) is not bool:raise ValueError('CHANNEL_CONFIG')
    if not cfg.get('run_id') or not cfg.get('version'):raise ValueError('RUN_IDENTITY')
    return cfg

def check_catalog(items,cfg):
    if not isinstance(items,list) or len(items)>=1000:raise ValueError('CATALOG_PAGINATION_UNKNOWN')
    live={}
    for it in items:
        if not isinstance(it,dict):raise ValueError('CATALOG_ROW')
        if it.get('quoteAsset')=='USDT' and it.get('contractType')=='PERPETUAL' and it.get('status')=='TRADING':
            s=it.get('symbol');b=it.get('baseAsset')
            if type(s) is not str or type(b) is not str or s in live:raise ValueError('CATALOG_DUPLICATE_OR_INVALID')
            live[s]=b
    if live!=cfg['base_map']:raise ValueError('ROSTER_DRIFT_BLOCKED')

def request_params(cfg,syms,start,cut,now,boot):
    if type(now) is not int or now<cut:raise ValueError('CLOCK_BEHIND_CUT')
    required=(now//SLOT_MS*SLOT_MS-start)//SLOT_MS+1
    if not 1<=required<=500:raise ValueError('WINDOW_UNAVAILABLE')
    return {'symbols':[{'base':cfg['base_map'][s],'quote':'USDT'} for s in syms], 'kline':{'enabled':True,'interval':'15m','limit':500 if boot else max(8,required)}}

def message_for(rec,intent):
    e=next(e for e in rec['events'] if e['id']==intent['event'])
    l=next(l for l in rec['lifecycle'] if l['event']==e['id'] and l['arm']=='core_plus' and l['kind']==intent['kind'])
    ts=datetime.fromtimestamp(rec['cut']/1000,timezone.utc).isoformat()
    return f"{e['symbol']} {'LONG' if e['side']==1 else 'SHORT'} {intent['kind']} {'/'.join(e['tags'])}; initiator={l['initiator']} conflict={l['conflict']}; UTC {ts} id={intent['id'][:12]} (signal only)"

def _now_ms():
    return int(datetime.now(timezone.utc).timestamp() * 1000)

def _why(exc):
    return f"{type(exc).__name__}: {str(exc)[:160]}"

@node("std:fetch")
async def fetch_catalog(contract_type, limit):
    error = ""
    result = {}
    try:
        result = datahub_futures_symbol_list(contract_type=contract_type, limit=limit)
    except Exception as exc:
        ctx.exception(exc, reason="CATALOG_FETCH_FAILED")
        error = _why(exc)
    return {"items": result.get("items") or [], "error": error}

@node("std:fetch", step_key=lambda params, seq: seq)
async def fetch_batch(params, seq):
    error = ""
    result = {}
    try:
        result = datahub_futures_market_data(params=params)
    except Exception as exc:
        ctx.exception(exc, reason="DATAHUB_BATCH_FAILED")
        error = _why(exc)
    return {"items": result.get("items") or [], "error": error, "received_ms": _now_ms(), "seq": seq}

def seconds_to_next_round(now_ms, delay_s):
    target = now_ms // SLOT_MS * SLOT_MS + delay_s * 1000
    if target <= now_ms:
        target += SLOT_MS
    return (target - now_ms) / 1000.0

# Disabled until separate review of exact approved roster, notice plan, epoch and SDK graph.
APPROVED_CONFIG = None
ALIGN_DELAY_S = 30

@node("std:notify", step_key=lambda message, title, channel, ident: ident)
async def push_intent(message, title, channel, ident):
    try:
        return notify(message=message, title=title, channel=channel)
    except Exception as exc:
        ctx.exception(exc, reason="NOTIFY_RESULT_UNKNOWN")
        return {"delivered": False, "channel": channel}

def _log(event,fields):
    ctx.log("INFO",event,fields)

@workflow
async def execute_strategy():
    if APPROVED_CONFIG is None:
        return {"status":"DISABLED","reason":"CONFIG_NOT_APPROVED","orders":0}
    try:
        cfg=validate(APPROVED_CONFIG)
        d=Operational(OperationalKV(ctx.state),cfg)
        epoch=cfg['epoch_ms']; scans=0; postboot=0; catalog_checked=False
        for _round_slot in range(MAX_POSTBOOT+2):
            # Drain both committed cuts before idle, catalog checks or next scan.
            cur,health=d.read()
            if 'INVALID' in health:raise ValueError('DEGRADED_STATE')
            cuts=[]
            for bank in ('a','b'):
                payload,_=d.store._load_bank(bank)
                if payload:cuts.append(payload[0]['cut'])
            for q in sorted(cuts):
                bank,rec=d._bank(q)
                for intent in rec['intents']:
                    ident=intent['id']; st=d._statuses(bank,rec)['items'].get(ident)
                    if st in TERMINAL:continue
                    if st=='IN_FLIGHT':
                        d.finish(q,ident,'UNKNOWN')
                        _log('delivery',{'q':q,'id':ident,'status':'UNKNOWN','reason':'RECOVERED_IN_FLIGHT'})
                        continue
                    if not d.claim(q,ident,_now_ms()):
                        _log('delivery',{'q':q,'id':ident,'status':d._statuses(bank,rec)['items'].get(ident),'reason':'NOT_CLAIMED'})
                        continue
                    status='UNKNOWN';reason='NOT_CONFIGURED';now=_now_ms()
                    if now<rec['received_ms'] or now>=rec['cut']+SLOT_MS:
                        reason='CLOCK_OR_EXPIRED_AFTER_CLAIM'
                    elif now>=cfg['notice_valid_until_ms']:
                        reason='NOTICE_PLAN_EXPIRED'
                    elif cfg['push_configured']:
                        reason='AMBIGUOUS'
                        try:
                            result=await push_intent(message=message_for(rec,intent),title='MarketLab Signal V3',channel='PUSH',ident=ident)
                            if type(result) is dict and result.get('delivered') is True:
                                status='SENT';reason='INTERFACE_REPORT_ONLY'
                        except Exception as exc:
                            ctx.exception(exc,reason='NOTIFY_RESULT_UNKNOWN')
                    d.finish(q,ident,status)
                    _log('delivery',{'q':q,'id':ident,'status':status,'reason':reason})
            cur,health=d.read();now=_now_ms();now_q=(now-epoch)//SLOT_MS
            if cur and (cur[0]['cut']>now_q or cur[1]['state']['blocked']):raise ValueError('STATE_CLOCK_OR_GAP')
            if now>=cfg['notice_valid_until_ms']:raise ValueError('NOTICE_PLAN_EXPIRED')
            if postboot>=MAX_POSTBOOT or (cur and now_q==cur[0]['cut']):
                return {'status':'OBSERVED' if scans else 'IDLE','q':cur[0]['cut'],'scans':scans,'orders':0}
            if not cur and now_q<WARM:return {'status':'WARMUP_NOT_READY','q':now_q,'scans':0,'orders':0}
            boot=not cur
            q=WARM if boot else cur[0]['cut']+1
            start=epoch if boot else epoch+(q-1)*SLOT_MS
            cut=epoch+q*SLOT_MS
            request_params(cfg,cfg['syms'][:20],start,cut,now,boot)
            if not catalog_checked:
                cat=await fetch_catalog(contract_type='PERPETUAL',limit=1000)
                if cat.get('error'):raise ValueError('CATALOG_FETCH_FAILED')
                check_catalog(cat['items'],cfg);catalog_checked=True
            # Stage all batches, validate exact grid and receipts, then commit.
            n=(cut-start)//SLOT_MS;m=len(cfg['syms']);v=np.empty((n,m,6));a=np.empty((n,m),bool);received=cut
            for j in range(0,m,20):
                syms=cfg['syms'][j:j+20];params=request_params(cfg,syms,start,cut,_now_ms(),boot)
                seq=f'{cut}-{j}';requested=_now_ms()
                result=await fetch_batch(params=params,seq=seq)
                if result.get('error'):raise ValueError('BATCH_FETCH_FAILED')
                r=result['received_ms'];now=_now_ms()
                if result.get('seq')!=seq or type(r) is not int or not max(cut,requested)<=r<=now:raise ValueError('RECEIPT_CLOCK_OR_SEQ')
                x,y=parse_batch(result['items'],syms,start,cut)
                if not y.all():raise ValueError('ZERO_ACTIVITY_UNQUALIFIED')
                v[:,j:j+len(syms)]=x;a[:,j:j+len(syms)]=y;received=max(received,r)
            if _now_ms()>=cfg['notice_valid_until_ms']:raise ValueError('NOTICE_PLAN_EXPIRED')
            if boot:
                runner=core.Runner(cfg)
                for i in range(1,WARM+1):
                    rec=runner.step(i,v[i-1],a[i-1],received)
                    if rec['events'] or rec['intents']:raise ValueError('WARMUP_EMISSION')
                if _now_ms()>=cfg['notice_valid_until_ms']:raise ValueError('NOTICE_PLAN_EXPIRED')
                d.commit(runner.state(),rec,0);scans+=1
                _log('warmup_commit',{'q':WARM,'received_ms':received})
            else:
                rec=d.advance(q,v[0],a[0],received);scans+=1;postboot+=1
                _log('cut_committed',{'q':q,'events':len(rec['events']),'exits':len(rec['exits']),'late':rec['late']})
                for e in rec['events']:_log('signal',dict(e,q=q,late=rec['late'],cut_ms=rec['cut'],received_ms=rec['received_ms']))
        raise ValueError("ROUND_BOUND_EXCEEDED")
    except Exception as exc:
        ctx.exception(exc,reason="SIGNAL_ROUND_BLOCKED")
        return {"status":"BLOCKED","reason":_why(exc),"orders":0}

async def main():
    while True:
        await asyncio.sleep(seconds_to_next_round(_now_ms(),ALIGN_DELAY_S))
        try:
            await execute_strategy()
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            ctx.exception(exc,reason="SIGNAL_LOOP_BLOCKED")
