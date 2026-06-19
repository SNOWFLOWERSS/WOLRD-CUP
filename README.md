from flask import Flask, render_template, request, jsonify, send_file, redirect, session
from openpyxl import load_workbook
import json, os, shutil, unicodedata
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'chaolua2026secret')

ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin2026')
PLAYER_PASSWORD = '1'
DATA_FILE = 'data/picks.json'
SCORES_FILE = 'data/scores.json'
TEMPLATE_FILE = 'template.xlsx'

os.makedirs('data', exist_ok=True)

# ─── Username generation ─────────────────────────────────────────────────────

def remove_accents(text):
    nfkd = unicodedata.normalize('NFKD', text)
    return ''.join(c for c in nfkd if not unicodedata.combining(c))

def gen_username(name):
    parts = name.strip().split()
    if not parts:
        return ''
    last = remove_accents(parts[-1]).lower()
    initials = ''.join(remove_accents(p[0]).lower() for p in parts[:-1])
    return last + initials

# ─── VN Time (no pytz dependency) ────────────────────────────────────────────

def now_vn():
    return datetime.utcnow() + timedelta(hours=7)

# ─── Data helpers ────────────────────────────────────────────────────────────

def load_picks():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_picks(picks):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(picks, f, ensure_ascii=False, indent=2)

def load_scores():
    if os.path.exists(SCORES_FILE):
        with open(SCORES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_scores(scores):
    with open(SCORES_FILE, 'w', encoding='utf-8') as f:
        json.dump(scores, f, ensure_ascii=False, indent=2)

def get_players():
    wb = load_workbook(TEMPLATE_FILE, read_only=True, data_only=True)
    ws = wb['👥 Người Chơi']
    players = []
    for row in ws.iter_rows(min_row=5, max_row=44, values_only=True):
        if row[2] and str(row[2]).strip():
            name = str(row[2]).strip()
            players.append({
                'stt': int(row[1]) if row[1] else 0,
                'name': name,
                'username': gen_username(name),
                'chucvu': str(row[3]).strip() if row[3] else '',
                'heso': float(row[4]) if row[4] else 1.0,
            })
    wb.close()
    return players

def get_matches():
    wb = load_workbook(TEMPLATE_FILE, read_only=True, data_only=True)
    ws = wb['📅 Lịch Thi Đấu']
    matches = []
    for row in ws.iter_rows(min_row=5, max_row=108, values_only=True):
        if not row[0] or not isinstance(row[0], int):
            continue
        ngay = row[1]
        ngay_str = ngay.strftime('%d/%m/%Y') if isinstance(ngay, datetime) else (str(ngay) if ngay else '')
        matches.append({
            'stt': row[0],
            'ngay': ngay_str,
            'thu': row[2] or '',
            'vong': row[3] or '',
            'home': row[4] or '',
            'keo': float(row[5]) if row[5] is not None and row[5] != '' else None,
            'away': row[10] or '',
            'mucCuoc': int(row[11]) if row[11] else 50000,
        })
    wb.close()
    return matches

def is_locked(match_ngay_str):
    now = now_vn()
    try:
        match_date = datetime.strptime(match_ngay_str, '%d/%m/%Y')
        weekday = match_date.weekday()  # 0=Mon, 5=Sat, 6=Sun
        if weekday in (5, 6):
            days_to_friday = (weekday - 4) % 7
            lock_date = match_date.replace(hour=18, minute=0, second=0) - timedelta(days=days_to_friday)
        else:
            lock_date = match_date.replace(hour=18, minute=0, second=0)
        return now >= lock_date
    except:
        return False

def calc_result(keo, score_home, score_away):
    if score_home is None or score_away is None or keo is None:
        return None
    diff = score_home - score_away
    if diff > keo:
        return 'TREN'
    elif diff < keo:
        return 'DUOI'
    else:
        return 'HOA'

def get_player_by_username(username):
    players = get_players()
    return next((p for p in players if p['username'] == username), None)

# ─── Auth helpers ────────────────────────────────────────────────────────────

def current_player():
    username = session.get('player_username')
    if not username:
        return None
    return get_player_by_username(username)

# ─── Routes: Player Auth ─────────────────────────────────────────────────────

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip().lower()
        password = request.form.get('password', '').strip()
        players = get_players()
        player = next((p for p in players if p['username'] == username), None)
        if player and password == PLAYER_PASSWORD:
            session['player_username'] = username
            return redirect('/chon')
        return render_template('login.html', error='Sai tên đăng nhập hoặc mật khẩu!')
    
    if session.get('player_username'):
        return redirect('/chon')
    return render_template('login.html', error=None)

@app.route('/logout')
def logout():
    session.pop('player_username', None)
    return redirect('/')

@app.route('/chon')
def chon():
    player = current_player()
    if not player:
        return redirect('/')
    
    matches = get_matches()
    picks = load_picks()
    scores = load_scores()
    player_picks = picks.get(str(player['stt']), {})

    for m in matches:
        stt = str(m['stt'])
        m['locked'] = is_locked(m['ngay'])
        m['pick'] = player_picks.get(stt, '')
        sc = scores.get(stt, {})
        m['score_home'] = sc.get('home')
        m['score_away'] = sc.get('away')
        m['ket_qua_keo'] = calc_result(m['keo'], m['score_home'], m['score_away'])

    return render_template('chon.html', player=player, matches=matches)

@app.route('/api/pick', methods=['POST'])
def api_pick():
    player = current_player()
    if not player:
        return jsonify({'ok': False, 'msg': 'Chưa đăng nhập'})
    
    data = request.json
    match_stt = str(data.get('match_stt'))
    pick = data.get('pick')

    matches = get_matches()
    match = next((m for m in matches if str(m['stt']) == match_stt), None)
    if not match:
        return jsonify({'ok': False, 'msg': 'Trận không tồn tại'})
    if is_locked(match['ngay']):
        return jsonify({'ok': False, 'msg': 'Đã quá giờ chốt kèo!'})
    if pick not in ('T', 'D', ''):
        return jsonify({'ok': False, 'msg': 'Pick không hợp lệ'})

    picks = load_picks()
    player_stt = str(player['stt'])
    if player_stt not in picks:
        picks[player_stt] = {}
    picks[player_stt][match_stt] = pick
    save_picks(picks)
    return jsonify({'ok': True})

# ─── Scoreboard (public) ─────────────────────────────────────────────────────

@app.route('/xem')
def xem():
    players = get_players()
    matches = get_matches()
    picks = load_picks()
    scores = load_scores()

    results = []
    for p in players:
        stt = str(p['stt'])
        player_picks = picks.get(stt, {})
        thang = thua = cho = 0
        tien_thua = 0
        for m in matches:
            mstt = str(m['stt'])
            sc = scores.get(mstt, {})
            ket_qua = calc_result(m['keo'], sc.get('home'), sc.get('away'))
            pick_val = player_picks.get(mstt, '')
            if ket_qua is None:
                cho += 1
            elif ket_qua == 'HOA':
                pass
            elif (pick_val == 'T' and ket_qua == 'TREN') or (pick_val == 'D' and ket_qua == 'DUOI'):
                thang += 1
            elif pick_val in ('T', 'D'):
                thua += 1
                tien_thua += int(m['mucCuoc'] / 1000 * p['heso'])
        results.append({**p, 'thang': thang, 'thua': thua, 'cho': cho, 'tien_thua': tien_thua})

    results.sort(key=lambda x: (-x['thang'], x['tien_thua']))
    return render_template('xem.html', results=results, matches=matches, picks=picks,
                           scores=scores, players=players, calc_result=calc_result)

# ─── Admin ───────────────────────────────────────────────────────────────────

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST' and 'password' in request.form:
        if request.form['password'] == ADMIN_PASSWORD:
            session['admin'] = True
        else:
            return render_template('admin_login.html', error='Sai mật khẩu!')
    if not session.get('admin'):
        return render_template('admin_login.html', error=None)
    matches = get_matches()
    scores = load_scores()
    return render_template('admin.html', matches=matches, scores=scores)

@app.route('/admin/users')
def admin_users():
    if not session.get('admin'):
        return redirect('/admin')
    players = get_players()
    return render_template('admin_users.html', players=players, password=PLAYER_PASSWORD)

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect('/admin')

@app.route('/api/score', methods=['POST'])
def api_score():
    if not session.get('admin'):
        return jsonify({'ok': False, 'msg': 'Unauthorized'})
    data = request.json
    match_stt = str(data.get('match_stt'))
    home = data.get('home')
    away = data.get('away')
    scores = load_scores()
    if home == '' and away == '':
        scores.pop(match_stt, None)
    else:
        scores[match_stt] = {
            'home': int(home) if home != '' else None,
            'away': int(away) if away != '' else None
        }
    save_scores(scores)
    return jsonify({'ok': True})

@app.route('/admin/export')
def admin_export():
    if not session.get('admin'):
        return redirect('/admin')
    players = get_players()
    matches = get_matches()
    picks = load_picks()
    scores = load_scores()

    shutil.copy(TEMPLATE_FILE, 'data/output.xlsx')
    wb = load_workbook('data/output.xlsx')

    ws_bd = wb['🏅 Bảng Dự Đoán']
    for p_idx, player in enumerate(players):
        col = 5 + p_idx * 2
        player_picks = picks.get(str(player['stt']), {})
        for m_idx, match in enumerate(matches):
            row = 6 + m_idx
            pick = player_picks.get(str(match['stt']), '')
            ws_bd.cell(row=row, column=col).value = pick if pick else None

    ws_ld = wb['📅 Lịch Thi Đấu']
    for m_idx, match in enumerate(matches):
        row = 5 + m_idx
        sc = scores.get(str(match['stt']), {})
        ws_ld.cell(row=row, column=7).value = sc.get('home')
        ws_ld.cell(row=row, column=9).value = sc.get('away')

    wb.save('data/output.xlsx')
    return send_file('data/output.xlsx', download_name='ChaoLua_WC2026_Export.xlsx', as_attachment=True)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
