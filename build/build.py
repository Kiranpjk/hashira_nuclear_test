#!/usr/bin/env python3
"""Builds the invite pages: v1/v2 x English/Telugu, from one template.
Edit CONFIG + TEXT below, then run:  python3 build.py  (writes into ../site2)."""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..')

# ---------------------------------------------------------------- content
CONFIG = {
    'name_partner': {'en': 'Shailu', 'te': 'శైలు'},
    'name_groom':   {'en': 'Mahesh Babu', 'te': 'మహేష్ బాబు'},
    'nick_partner': {'en': 'Pandu', 'te': 'పండు'},
    'nick_groom':   {'en': 'Mahesh', 'te': 'మహేష్'},
    'date_iso': '2026-12-21T10:00:00+05:30',         # Monday 21 December 2026, 10:00 IST
    'cal_dates': '20261221T043000Z/20261221T083000Z',
    'place_q': 'Kurnool, Andhra Pradesh',
}
MAPS = 'https://www.google.com/maps/dir/?api=1&travelmode=driving&destination=' + CONFIG['place_q'].replace(' ', '+').replace(',', '%2C')

TEXT = {
 'en': {
  'title': '{names} · Engagement Ceremony',
  'gate1': '॥ Srirasthu · Subhamasthu ॥', 'gate2': 'An invitation awaits you',
  'gate3': 'Tap to receive your invitation', 'gate4': 'Best experienced with sound on 🔔',
  'om_v': '॥ OM NAMO VENKATESAYA ॥', 'union': 'A union blessed<br>in the heavens…', 'skip': 'Skip ›',
  'seal1': 'TAP THE SEAL', 'seal2': 'to unroll ♡',
  'om': '॥ Om Shri Ganeshaya Namah ॥', 'bless': 'With the divine blessings of Lord Venkateswara',
  'cordially': 'WE CORDIALLY INVITE YOU TO THE', 'engagement': 'Engagement Ceremony', 'of': 'OF',
  'scroll': 'SCROLL DOWN',
  'kids_head': 'These kids are going<br>to be engaged!', 'kids_little': 'Little did they know…',
  'kids_btn': 'TAP THE LITTLE ONES ✦',
  'bub_l': "Hi, I'm {ng}!<br>{np}, I'll always hold<br>the umbrella for you.",
  'bub_r': "Hi, I'm {np}!<br>Aww… then carry<br>my bag too! 😌",
  'bubbles': [["Hi, I'm {ng}!<br>{np}, I'll always hold<br>the umbrella for you.", "Hi, I'm {np}!<br>Aww… then carry<br>my bag too! 😌"],
              ["{np}, when we grow up<br>I'll give you ALL<br>my chocolates!", "All of them?<br>Then sign here<br>first. ✍️😏"],
              ["I promise I'll always<br>say “Yes, {np}”.", "Good boy.<br>Practice starts<br>right now. 😌"],
              ["{np}, you're my<br>favourite person!", "Obviously.<br>Now where's my<br>ice cream? 🍦"],
              ["Will you share your<br>snacks with me?", "After the<br>engagement…<br>maybe. 😜"]],
  'std': 'SAVE THE DATE', 'promise': 'A Promise<br>of Forever', 'tapbox': 'Tap the ring box to open ✦',
  'month': 'DECEMBER', 'weekday': 'MONDAY', 'day': '21', 'year': '2026', 'time': '10:00 AM ONWARDS',
  'cant': "{np} &amp; {ng} can't<br>wait to celebrate with you!", 'glow': 'Thank you for<br>your blessings',
  'cd_head': 'Counting down to the big day', 'cd': ['Days', 'Hours', 'Mins', 'Secs'], 'cd_done': 'The celebration has begun ♡',
  'venue': 'VENUE', 'venue_name': 'Kurnool', 'venue_addr': 'Andhra Pradesh, India', 'directions': 'Get directions',
  'ritual': 'A LITTLE RITUAL, FROM WHEREVER YOU ARE', 'send': 'Send your blessings', 'tapbelow': 'TAP BELOW',
  'bless_btn': '✦ Bless the couple ✦', 'bless_again': '✦ Bless them once more ✦',
  'cal': 'Add to Google Calendar', 'share': 'Share invite',
  'thanks': 'Thank you for your blessings.<br>It means a lot to us ♡', 'sig': '— {names_caps}',
  'withlove': 'WITH LOVE,', 'nicks': '({np} &amp; {ng})',
  'share_text': 'Two hearts, two families, one beautiful promise', 'copied': 'Invite link copied!',
  'bride_par': 'D/o Sri Chakali Krishnudu &amp; Smt. Chakali Krishnaveni', 'gotram': 'MANDALA GOTRAM',
  'groom_par': 'S/o Sri Paibogula Maddilety &amp; Smt. Paibogula Madhavi', 'gotram2': 'TELLAKULA GOTRAM',
  'sr': 'Om Shri Ganeshaya Namah. With the divine blessings of Lord Venkateswara, we cordially invite you to the Engagement Ceremony of Shailu (daughter of Sri Chakali Krishnudu and Smt. Chakali Krishnaveni, Mandala Gotram) with Mahesh Babu (son of Sri Paibogula Maddilety and Smt. Paibogula Madhavi, Tellakula Gotram). Monday, 21 December 2026, 10:00 AM onwards. Venue: Kurnool, Andhra Pradesh.',
 },
 'te': {
  'title': '{names} · నిశ్చితార్థ మహోత్సవం',
  'gate1': '॥ శ్రీరస్తు · శుభమస్తు ॥', 'gate2': 'మీకోసం ఒక ఆహ్వానం ఎదురుచూస్తోంది',
  'gate3': 'ఆహ్వానాన్ని అందుకోవడానికి తాకండి', 'gate4': 'సౌండ్ ఆన్ చేసి చూడండి 🔔',
  'om_v': '॥ ఓం నమో వేంకటేశాయ ॥', 'union': 'స్వర్గంలో ఆశీర్వదించబడిన<br>పవిత్ర బంధం…', 'skip': 'దాటవేయి ›',
  'seal1': 'ముద్రను తాకండి', 'seal2': 'తెరవడానికి ♡',
  'om': '॥ ఓం శ్రీ గణేశాయ నమః ॥', 'bless': 'శ్రీ వేంకటేశ్వర స్వామి వారి దివ్య ఆశీస్సులతో',
  'cordially': 'మిమ్మల్ని సాదరంగా ఆహ్వానిస్తున్నాము', 'engagement': 'నిశ్చితార్థ మహోత్సవానికి', 'of': '',
  'scroll': 'కిందకు స్క్రోల్ చేయండి',
  'kids_head': 'ఈ చిన్నారులకే<br>నిశ్చితార్థం!', 'kids_little': 'అప్పుడు వీళ్లకు తెలియదు…',
  'kids_btn': 'చిన్నారులను తాకండి ✦',
  'bub_l': 'హాయ్, నేను {ng}!<br>{np}, నీకు ఎప్పుడూ<br>నేనే గొడుగు పడతాను.',
  'bub_r': 'హాయ్, నేను {np}!<br>అయ్యో… అయితే నా<br>బ్యాగ్ కూడా మోయి! 😌',
  'bubbles': [['హాయ్, నేను {ng}!<br>{np}, నీకు ఎప్పుడూ<br>నేనే గొడుగు పడతాను.', 'హాయ్, నేను {np}!<br>అయ్యో… అయితే నా<br>బ్యాగ్ కూడా మోయి! 😌'],
              ['{np}, పెద్దయ్యాక<br>నా చాక్లెట్లన్నీ<br>నీకే!', 'అన్నీనా?<br>అయితే ముందు ఇక్కడ<br>సంతకం పెట్టు ✍️😏'],
              ['ఎప్పుడూ “సరే {np}”<br>అనే అంటాను,<br>ప్రామిస్!', 'గుడ్ బాయ్.<br>ప్రాక్టీస్ ఇప్పటి<br>నుంచే మొదలు 😌'],
              ['{np}, నువ్వే నా<br>ఫేవరెట్!', 'అది తెలిసిందే.<br>మరి నా ఐస్ క్రీమ్<br>ఎక్కడ? 🍦'],
              ['నీ స్నాక్స్ నాతో<br>షేర్ చేసుకుంటావా?', 'నిశ్చితార్థం<br>అయ్యాక…<br>చూద్దాం 😜']],
  'std': 'తేదీ గుర్తుంచుకోండి', 'promise': 'ఎప్పటికీ నిలిచే<br>ఒక వాగ్దానం', 'tapbox': 'ఉంగరపు పెట్టెను తెరవడానికి తాకండి ✦',
  'month': 'డిసెంబర్', 'weekday': 'సోమవారం', 'day': '21', 'year': '2026', 'time': 'ఉదయం 10:00 గంటల నుండి',
  'cant': 'మీతో కలిసి వేడుక చేసుకోవాలని<br>{np} &amp; {ng} ఎదురుచూస్తున్నారు!', 'glow': 'మీ ఆశీస్సులకు<br>ధన్యవాదాలు',
  'cd_head': 'శుభ ముహూర్తానికి ఇంకా', 'cd': ['రోజులు', 'గంటలు', 'నిమిషాలు', 'సెకన్లు'], 'cd_done': 'వేడుక మొదలైంది ♡',
  'venue': 'వేదిక', 'venue_name': 'కర్నూలు', 'venue_addr': 'ఆంధ్రప్రదేశ్, భారతదేశం', 'directions': 'దారి చూపించు',
  'ritual': 'మీరు ఎక్కడ ఉన్నా, ఒక చిన్న సంప్రదాయం', 'send': 'మీ ఆశీస్సులు పంపండి', 'tapbelow': 'కింద తాకండి',
  'bless_btn': '✦ జంటను ఆశీర్వదించండి ✦', 'bless_again': '✦ మరోసారి ఆశీర్వదించండి ✦',
  'cal': 'గూగుల్ క్యాలెండర్‌లో చేర్చండి', 'share': 'ఆహ్వానం పంచుకోండి',
  'thanks': 'మీ ఆశీస్సులకు ధన్యవాదాలు.<br>అవి మాకు ఎంతో విలువైనవి ♡', 'sig': '— {names}',
  'withlove': 'ప్రేమతో,', 'nicks': '({np} &amp; {ng})',
  'share_text': 'రెండు హృదయాలు, రెండు కుటుంబాలు, ఒక అందమైన వాగ్దానం', 'copied': 'ఆహ్వాన లింక్ కాపీ అయింది!',
  'bride_par': 'శ్రీ చాకలి కృష్ణుడు &amp; శ్రీమతి చాకలి కృష్ణవేణి గార్ల కుమార్తె', 'gotram': 'మండల గోత్రం',
  'groom_par': 'శ్రీ పైబోగుల మద్దిలేటి &amp; శ్రీమతి పైబోగుల మాధవి గార్ల కుమారుడు', 'gotram2': 'తెల్లకుల గోత్రం',
  'sr': 'ఓం శ్రీ గణేశాయ నమః. {names} నిశ్చితార్థ మహోత్సవానికి మిమ్మల్ని సాదరంగా ఆహ్వానిస్తున్నాము. సోమవారం, 21 డిసెంబర్ 2026, ఉదయం 10:00 గంటల నుండి. వేదిక: కర్నూలు, ఆంధ్రప్రదేశ్.',
 },
}

# ---------------------------------------------------------------- layout
# Text boxes on the 480-unit stage: (key, x0, y0, x1, y1, class, font-size, extra css). y is local to the section.
HERO = [('om', 20, 226, 460, 257, 'cz g', 23, ''), ('bless', 30, 262, 450, 290, 'cg i g', 19.5, ''),
        ('cordially', 30, 336, 450, 356, 'cz w6 dk', 15.5, 'letter-spacing:.11em'), ('engagement', 30, 358, 450, 384, 'cz w5 g', 25.5, 'letter-spacing:.05em'),
        ('of', 30, 388, 450, 408, 'cz w6 dk', 13.5, 'letter-spacing:.12em'),
        ('@name1', 50, 410, 430, 492, 'gv g name', 80, ''), ('bride_par', 20, 492, 460, 512, 'cg i dk', 16, ''), ('gotram', 30, 512, 450, 528, 'cz w6 gd', 11.5, 'letter-spacing:.16em'),
        ('@name2', 50, 600, 430, 680, 'gv g name', 80, ''), ('groom_par', 20, 680, 460, 700, 'cg i dk', 16, ''), ('gotram2', 30, 700, 450, 716, 'cz w6 gd', 11.5, 'letter-spacing:.16em'),
        ('scroll', 30, 750, 450, 770, 'cz w6 dk', 14.5, 'letter-spacing:.16em')]
KIDS = [('kids_head', 10, 938 - 850, 470, 1080 - 850, 'gv g ml', 55, 'line-height:1.08'),
        ('kids_little', 20, 1082 - 850, 460, 1116 - 850, 'cg i dk', 24, '')]
DATE_C = [('std', 30, 76, 450, 99, 'cz w6 g', 21, 'letter-spacing:.13em'), ('promise', 30, 110, 450, 238, 'cg i g ml', 55, 'line-height:1.05'),
          ('tapbox', 30, 490, 450, 517, 'cg i gr', 18.5, '')]
DATE_O = [('std', 30, 76, 450, 99, 'cz w6 g', 21, 'letter-spacing:.13em'), ('promise', 30, 110, 450, 238, 'cg i g ml', 55, 'line-height:1.05'),
          ('month', 30, 242, 450, 269, 'cz w6 g', 26, 'letter-spacing:.3em;text-indent:.3em'),
          ('weekday', 43, 312, 170, 349, 'cz w6 gd', 16, 'letter-spacing:.06em'), ('day', 176, 280, 306, 372, 'cz w5 g', 96, 'line-height:1'),
          ('year', 310, 312, 437, 349, 'cz w6 gd', 16, 'letter-spacing:.06em'),
          ('time', 30, 398, 450, 424, 'cz w6 g', 23.5, 'letter-spacing:.1em'), ('cant', 20, 456, 460, 546, 'cg i g ml', 30, 'line-height:1.15'),
          ('glow', 30, 566, 450, 670, 'cg i glow ml v1only', 38, 'line-height:1.2')]
C0 = 2365
C = [('venue', 100, 2676 - C0, 380, 2694 - C0, 'cz gd', 13.5, 'letter-spacing:.14em'),
     ('venue_name', 95, 2702 - C0, 385, 2782 - C0, 'cz w6 g', 36, 'line-height:1.12'),
     ('venue_addr', 95, 2789 - C0, 385, 2868 - C0, 'cg gr2 ml', 20, 'line-height:1.3'),
     ('ritual', 10, 3620 - C0, 470, 3641 - C0, 'cz gr3', 13.8, 'letter-spacing:.09em'),
     ('send', 10, 3644 - C0, 470, 3705 - C0, 'cg i g', 44, ''),
     ('tapbelow', 30, 3727 - C0, 450, 3747 - C0, 'cz gr4', 13, 'letter-spacing:.14em'),
     ('@mono', 170, 4296 - C0, 316, 4368 - C0, 'gv g mono', 58, ''),
     ('withlove', 30, 4423 - C0, 450, 4442 - C0, 'cz gr3', 13.5, 'letter-spacing:.14em'),
     ('@names', 30, 4440 - C0, 450, 4503 - C0, 'gv g', 46, ''),
     ('nicks', 30, 4501 - C0, 450, 4529 - C0, 'cg i gd2', 21, '')]
BLESSED = [('thanks', 60, 503, 420, 578, 'cg dk ml', 21, 'line-height:1.55'), ('@sig', 60, 588, 420, 612, 'cz gd', 13.5, 'letter-spacing:.1em')]


HEART = '<svg class="hrt" viewBox="0 0 32 28" aria-hidden="true"><path d="M16 26S2 17 2 9a7 7 0 0 1 14-2 7 7 0 0 1 14 2c0 8-14 17-14 17z" fill="none" stroke="currentColor" stroke-width="2.6"/></svg>'


def build(v2):
    def ctx(lang):
        T = TEXT[lang]; g = lambda k: CONFIG[k][lang]
        np_, ng = g('nick_partner'), g('nick_groom')
        names = ' & '.join(n for n in (g('name_partner'), g('name_groom')) if n)
        def fill(s):
            s = s.replace('{np}', np_).replace('{ng}', ng).replace('{names}', html.escape(names)).replace('{names_caps}', html.escape(names.upper() if lang == 'en' else names))
            return s.replace('♡', HEART)
        special = {'@name1': html.escape(g('name_partner')), '@name2': html.escape(g('name_groom')), '@names': html.escape(names), '@sig': fill(T['sig']),
                   '@mono': '<span>' + '</span><span class="amp">&amp;</span><span>'.join(html.escape(n[0]) for n in (CONFIG['name_partner']['en'], CONFIG['name_groom']['en']) if n) + '</span>'}
        get = lambda k: special[k] if k.startswith('@') else fill(T[k])
        return T, fill, get, names
    C_ = {l: ctx(l) for l in ('en', 'te')}
    bi = lambda f: ''.join(f'<span class="l-{l}">{f(l)}</span>' for l in ('en', 'te'))

    def boxes(spec, extra_cls=''):
        out = []
        for key, x0, y0, x1, y1, cls, fs, css in spec:
            inner = bi(lambda l: C_[l][2](key))
            out.append(f'<div class="tx {cls} {extra_cls}" data-k="{key.strip("@")}" style="--x0:{x0};--y0:{y0};--x1:{x1};--y1:{y1};--fs:{fs};{css}">{inner}</div>')
        return '\n      '.join(out)

    names_en = C_['en'][3]
    cal = ('https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + html.escape(names_en).replace(' ', '%20') + '%20%E2%80%93%20Engagement%20Ceremony'
           f"&dates={CONFIG['cal_dates']}&details=Two%20hearts%2C%20two%20families%2C%20one%20beautiful%20promise&location=" + CONFIG['place_q'].replace(' ', '%20').replace(',', '%2C'))
    tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
    deep = lambda f, v: f(v) if isinstance(v, str) else [deep(f, x) for x in v] if isinstance(v, list) else v
    jt = {l: {k: deep(C_[l][1], v) for k, v in TEXT[l].items()} for l in ('en', 'te')}
    rep = {
        '{{V2}}': 'true' if v2 else 'false', '{{VCLASS}}': 'v2' if v2 else 'v1',
        '{{TITLE}}': html.escape(C_['en'][1](TEXT['en']['title'])), '{{SR}}': C_['en'][1](TEXT['en']['sr']),
        '{{CSS}}': open(os.path.join(HERE, 'css_base.css'), encoding='utf-8').read(),
        '{{MUSIC}}': open(os.path.join(HERE, 'music.js'), encoding='utf-8').read(),
        '{{PETALS}}': open(os.path.join(HERE, 'petals_v2.js' if v2 else 'petals_v1.js'), encoding='utf-8').read(),
        '{{HERO}}': boxes(HERO, 'hw'), '{{KIDS}}': boxes(KIDS), '{{DATE_C}}': boxes(DATE_C), '{{DATE_O}}': boxes(DATE_O),
        '{{C}}': boxes(C), '{{BLESSED}}': boxes(BLESSED),
        '{{MAPS}}': html.escape(MAPS), '{{CAL}}': html.escape(cal), '{{DATE_ISO}}': CONFIG['date_iso'],
        '{{JS_T}}': json.dumps(jt, ensure_ascii=False),
        '{{NG}}': CONFIG['nick_groom']['en'], '{{NP}}': CONFIG['nick_partner']['en'],
    }
    for k in ['gate1', 'gate2', 'gate3', 'gate4', 'om_v', 'union', 'skip', 'seal1', 'seal2', 'kids_btn', 'directions', 'bless_btn', 'cal', 'share', 'cd_head', 'bub_l', 'bub_r', 'tapbox']:
        rep['{{T.' + k + '}}'] = bi(lambda l, k=k: C_[l][1](TEXT[l][k]))
        rep['{{A.' + k + '}}'] = html.escape(TEXT['en'][k].replace('<br>', ' ').replace('{np}', CONFIG['nick_partner']['en']).replace('{ng}', CONFIG['nick_groom']['en']))
    for i in range(4):
        rep['{{T.cd%d}}' % i] = bi(lambda l: TEXT[l]['cd'][i])
    for a, c in rep.items():
        tpl = tpl.replace(a, c)
    assert '{{' not in tpl, tpl[tpl.index('{{'):tpl.index('{{') + 40]
    fn = f"v{2 if v2 else 1}.html"
    open(os.path.join(OUT, fn), 'w', encoding='utf-8').write(tpl)
    return fn


if __name__ == '__main__':
    for v2 in (False, True):
        print('wrote', build(v2))
