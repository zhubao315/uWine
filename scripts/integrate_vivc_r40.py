#!/usr/bin/env python3
"""R40: integrate VIVC primary-source records into grape seed data.

Source: vivc.de passport database, accessed 2026-12-16 via headless browser
(script /tmp/vivc-probe/vivc-v4.mjs + v5.mjs). All pedigrees below are the
verbatim VIVC "Pedigree confirmed by markers" values with "Full pedigree: YES".
Verdejo: searched Verdejo/VERDEJO BLANCO/VERDEJO SHORT/RULO -> no record.
"""
import json

ACCESSED = '2026-12-16'
BASE = 'https://www.vivc.de/index.php?r=passport%2Fview&id='

VIVC = {
    'cabernet-sauvignon': dict(number=1929, prime='CABERNET SAUVIGNON', origin='FRANCE',
                               ped='CABERNET FRANC X SAUVIGNON',
                               note='VIVC 用旧名 SAUVIGNON（即长相思），与常见记载「品丽珠 × 长相思」一致'),
    'chardonnay': dict(number=2455, prime='CHARDONNAY BLANC', origin='FRANCE',
                       ped='HEUNISCH WEISS X PINOT',
                       note='HEUNISCH WEISS 即 Gouais Blanc（高莱斯），与常见记载「Pinot Noir × Gouais Blanc」一致'),
    'pinot-noir': dict(number=9279, prime='PINOT NOIR', origin='FRANCE',
                       ped='? X SAVAGNIN BLANC',
                       note='VIVC 记录标记确认亲本为 ? × Savagnin Blanc（full pedigree）；另有观点认为 Pinot 家系关系复杂'),
    'riesling': dict(number=10077, prime='RIESLING WEISS', origin='GERMANY',
                     ped='? X HEUNISCH WEISS',
                     note='HEUNISCH WEISS 即 Gouais Blanc；此前记载的「Traminer 家系」说未见于 VIVC 记录，保留待核'),
    'merlot': dict(number=7657, prime='MERLOT NOIR', origin='FRANCE',
                   ped='MAGDELEINE NOIRE DES CHARENTES X CABERNET FRANC', note=None),
    'sauvignon-blanc': dict(number=10790, prime='SAUVIGNON BLANC', origin='FRANCE',
                            ped='SAVAGNIN = TRAMINER X ?',
                            note='VIVC 将 SAVAGNIN 与 TRAMINER 等同记录，第二亲本未知'),
    'syrah': dict(number=11748, prime='SYRAH', origin='FRANCE',
                  ped='MONDEUSE BLANCHE X DUREZA', note=None),
}

# parents text upgrades (only where VIVC adds precision; faithful to source)
PARENTS = {
    'merlot': '玛德琳黑（Magdeleine Noire des Charentes）× 品丽珠（VIVC #7657 标记确认，full pedigree）',
    'pinot-noir': 'VIVC #9279 记录标记确认亲本为 ? × Savagnin Blanc（full pedigree）；另有观点认为 Pinot 家系关系复杂',
    'sauvignon-blanc': 'VIVC #10790 记录第一亲本为 Savagnin（= Traminer），第二亲本未知（标记确认）',
    'riesling': '一亲本确认为 Heunisch Weiss（即 Gouais Blanc），另一亲本未知（VIVC #10077 标记确认）；「Traminer 家系」说未见于 VIVC 记录',
}

OLD_TAIL = 'OIV/VIVC 一手复核为后续升级路径'

def integrate(path):
    d = json.load(open(path, encoding='utf-8'))
    vs = d['varieties'] if isinstance(d, dict) and 'varieties' in d else d
    changed = []
    for g in vs:
        gid = g.get('id')
        if gid in VIVC:
            v = VIVC[gid]
            rec = {
                'number': v['number'], 'prime_name': v['prime'], 'origin_country': v['origin'],
                'pedigree_markers': v['ped'], 'full_pedigree': True,
                'url': BASE + str(v['number']), 'accessed': ACCESSED,
            }
            if v['note']:
                rec['note'] = v['note']
            g['vivc'] = rec
            if gid in PARENTS:
                g['parents'] = PARENTS[gid]
            ev = g.get('verification_evidence') or ''
            if OLD_TAIL in ev:
                ev = ev.replace(OLD_TAIL, f'VIVC 一手源复核（#{v["number"]}，标记确认亲本，{ACCESSED}）；OIV 描述符复核仍为升级路径')
            g['verification_evidence'] = ev
            changed.append(gid)
        elif gid == 'verdejo':
            ev = g.get('verification_evidence') or ''
            marker = 'VIVC 查无记录'
            if marker not in ev:
                g['verification_evidence'] = ev + f'；{ACCESSED} 检索 VIVC passport 库（Verdejo/VERDEJO BLANCO/VERDEJO SHORT/RULO）无记录——一手核验仍待其他权威源'
            changed.append('verdejo(note)')
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    return changed

c1 = integrate('data/seed/grapes.json')
c2 = integrate('data/seed/grapes-betterwine.json')
print('grapes.json:', c1)
print('grapes-betterwine.json:', c2)
