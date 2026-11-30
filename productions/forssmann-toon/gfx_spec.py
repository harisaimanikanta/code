# On-screen explainer graphics for "The Road Home" (v7). Every line of the voiceover gets a literal, readable cue:
# who is who (name tags), what the object is (labels), the key number (1929, 25, 1956, half a metre), the decision (NO!),
# what people say (speech bubbles) and where the tube is (rings / arrows that track the 3D anchors exported by film.py).
# Times are word onsets from align/words.json. Captions sit at v ~0.78, so graphics stay above v ~0.7.
EVENTS = [
    # S1 hook
    dict(kind='label', t0=1.40, t1=2.10, anchor='leadtip', text='RUBBER TUBE', oy=-260, ox=120),
    dict(kind='ring', t0=2.55, t1=3.60, anchor='heart', r=120, color='red'),
    dict(kind='label', t0=2.55, t1=3.60, anchor='heart', text='HIS HEART', oy=-330, ox=-120, color='red'),
    dict(kind='icon', t0=3.85, t1=5.00, at=[0.5, 0.2], icon='question', r=120),
    # S2 the belief
    dict(kind='title', t0=5.30, t1=6.70, at=[0.5, 0.2], text='1929', sub='GERMANY', size=230),
    dict(kind='title', t0=7.55, t1=10.30, at=[0.5, 0.13], text='TOUCH THE HEART', size=84),
    dict(kind='label', t0=8.80, t1=10.30, anchor='chart_heart', text='HEART', oy=-240, color='red'),
    dict(kind='icon', t0=9.60, t1=10.30, anchor='chart_heart', icon='x', r=110),
    dict(kind='title', t0=9.60, t1=10.30, at=[0.5, 0.22], text='= DEATH', size=96, color='white'),
    # S3 the refusal
    dict(kind='label', t0=10.75, t1=12.00, anchor='fo_head', text='WERNER FORSSMANN', oy=-260, color='blue'),
    dict(kind='label', t0=12.20, t1=13.20, anchor='fo_head', text='AGE 25', oy=-250, color='blue', size=60),
    dict(kind='bubble', t0=13.20, t1=14.30, anchor='fo_head', text='Can I try it?', oy=-260),
    dict(kind='label', t0=14.45, t1=15.15, anchor='chief_head', text='HIS BOSS', oy=-250),
    dict(kind='stamp', t0=15.15, t1=15.85, at=[0.5, 0.28], text='NO!', size=220),
    # S4 the nurse's rule
    dict(kind='label', t0=18.20, t1=19.10, anchor='cab', text='THE TOOLS', oy=-280),
    dict(kind='label', t0=19.30, t1=20.45, anchor='nurse_head', text='THE NURSE', oy=-250, color='green'),
    dict(kind='title', t0=20.50, t1=21.55, at=[0.5, 0.16], text='1 RULE', size=180, color='yellow'),
    dict(kind='bubble', t0=21.70, t1=23.30, anchor='nurse_head', text='Try it on ME first!', oy=-250, ox=-60),
    # S5 the deception
    dict(kind='title', t0=23.45, t1=25.20, at=[0.5, 0.12], text='HIS OWN MEMOIR SAYS...', size=62),
    dict(kind='label', t0=25.35, t1=26.56, anchor='strap', text='STRAPPED DOWN', oy=-260),
    dict(kind='label', t0=26.80, t1=28.00, anchor='syr', text='NUMBING SHOT', oy=-250),
    dict(kind='label', t0=28.70, t1=29.80, anchor='nurse_head', text='SHE WAITS', oy=-200, color='green'),
    dict(kind='label', t0=29.80, t1=30.57, anchor='fo_head', text='HE TURNS AWAY', oy=-220, color='blue'),
    dict(kind='label', t0=30.85, t1=32.00, anchor='fo_elbow', text='HIS OWN ARM', oy=-280, ox=-80, color='blue'),
    # S6 the catheter
    dict(kind='label', t0=33.60, t1=36.00, anchor='tip', text='THIN TUBE', oy=-260, ox=-160),
    dict(kind='label', t0=34.55, t1=36.00, anchor='entry', text='VEIN AT THE ELBOW', oy=280, ox=60, color='blue'),
    dict(kind='arrow', t0=36.20, t1=38.20, from_='tip', to='shoulder', text='PUSH', color='yellow'),
    dict(kind='bracket', t0=38.35, t1=40.00, from_='entry', to='tip', text='OVER 50 cm', tx=-170),
    # S7 the problem / walk
    dict(kind='icon', t0=42.25, t1=43.60, anchor='fo_chest', icon='question', r=100, dy=-40),
    dict(kind='label', t0=44.40, t1=46.40, anchor='fo_elbow', text='TUBE STILL INSIDE', oy=-300, size=46),
    dict(kind='label', t0=46.60, t1=47.60, anchor='door_sign', text='X-RAY ROOM', oy=-200),
    # S8 the reveal
    dict(kind='label', t0=48.30, t1=49.30, anchor='film', text='X-RAY', oy=-330),
    dict(kind='label', t0=49.55, t1=51.20, anchor='tipw', text='TUBE TIP', oy=-260, ox=-120),
    dict(kind='ring', t0=51.20, t1=52.95, anchor='tipw', r=80, color='yellow'),
    dict(kind='label', t0=51.80, t1=52.95, anchor='tipw', text='INSIDE HIS HEART', oy=-280, color='red'),
    dict(kind='title', t0=53.85, t1=55.00, at=[0.5, 0.16], text='STILL ALIVE', size=130, color='green'),
    # S9 the backlash
    dict(kind='title', t0=55.90, t1=56.85, at=[0.5, 0.16], text='A HERO?', size=150, color='yellow'),
    dict(kind='label', t0=57.75, t1=59.27, anchor='sur_head', text='FAMOUS SURGEON', oy=-250, color='red'),
    dict(kind='stamp', t0=59.80, t1=61.30, at=[0.5, 0.24], text='"CIRCUS STUNT!"', size=104, rot=-8),
    # S10 the exile
    dict(kind='title', t0=61.75, t1=62.75, at=[0.5, 0.14], text='YEARS LATER', size=96),
    dict(kind='label', t0=63.35, t1=64.45, anchor='old_head', text='NOT A HEART DOCTOR', oy=-250, color='red'),
    dict(kind='label', t0=65.00, t1=66.70, anchor='old_head', text='SMALL-TOWN BLADDER DOCTOR', oy=-260, size=44),
    # S11 the prize
    dict(kind='counter', t0=67.40, t1=69.95, at=[0.5, 0.18], **{'from': 1929, 'to': 1956}, size=200, sub='27 YEARS LATER', roll=1.8),
    dict(kind='title', t0=71.00, t1=72.30, at=[0.5, 0.15], text='NOBEL PRIZE', sub='1956', size=140, color='yellow'),
    # S12 today
    dict(kind='title', t0=72.45, t1=73.80, at=[0.5, 0.13], text='TODAY', size=150),
    dict(kind='label', t0=73.85, t1=76.20, anchor='monitor', text='TUBE IN A HEART', oy=-240, ox=-160),
    dict(kind='title', t0=74.80, t1=76.20, at=[0.5, 0.13], text='EVERY DAY', size=130, color='yellow'),
    # S13 the secret
    dict(kind='title', t0=76.65, t1=78.20, at=[0.5, 0.14], text='THE SECRET', size=120, color='yellow'),
    dict(kind='label', t0=78.55, t1=79.75, anchor='wrist', text='ARM VEIN', oy=-260, color='blue'),
    dict(kind='label', t0=79.75, t1=81.30, anchor='entry', text='= A ROAD', oy=-260, color='blue'),
    dict(kind='label', t0=81.30, t1=81.95, anchor='heart', text='HEART', oy=-260, color='red'),
    dict(kind='label', t0=83.50, t1=84.10, anchor='heart', text='HEART', oy=-260, color='red'),
    dict(kind='title', t0=85.30, t1=85.89, at=[0.5, 0.16], text='HOME', size=170, color='red'),
]
for e in EVENTS:   # 'from' is a Python keyword in dict(); arrows/brackets use from_
    if 'from_' in e: e['from'] = e.pop('from_')
