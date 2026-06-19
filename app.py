<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🔥 Chảo Lửa World Cup 2026</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #0a0a1a; color: #e0e0e0; min-height: 100vh; }
  .navbar {
    background: linear-gradient(135deg, #c0392b, #8e44ad);
    padding: 12px 20px;
    display: flex; align-items: center; justify-content: space-between;
    box-shadow: 0 2px 10px rgba(0,0,0,0.5);
    position: sticky; top: 0; z-index: 100;
  }
  .navbar h1 { font-size: 1.2rem; color: #fff; letter-spacing: 1px; }
  .navbar a { color: #ffd700; text-decoration: none; font-size: 0.9rem; margin-left: 15px; }
  .navbar a:hover { text-decoration: underline; }
  .container { max-width: 900px; margin: 0 auto; padding: 20px 15px; }
  .card {
    background: #16213e;
    border: 1px solid #1a1a3e;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 16px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3);
  }
  h2 { color: #ffd700; margin-bottom: 16px; font-size: 1.1rem; }
  .btn {
    display: inline-block; padding: 10px 20px; border-radius: 8px;
    border: none; cursor: pointer; font-size: 0.95rem; font-weight: 600;
    text-decoration: none; transition: all 0.2s;
  }
  .btn-primary { background: linear-gradient(135deg, #c0392b, #8e44ad); color: #fff; }
  .btn-primary:hover { opacity: 0.9; transform: translateY(-1px); }
  .btn-success { background: #27ae60; color: #fff; }
  .btn-gold { background: linear-gradient(135deg, #f39c12, #e67e22); color: #fff; }
  .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 0.78rem; font-weight: 600; }
  .badge-T { background: #c0392b; color: #fff; }
  .badge-D { background: #2980b9; color: #fff; }
  .badge-thang { background: #27ae60; color: #fff; }
  .badge-thua { background: #c0392b; color: #fff; }
  .badge-cho { background: #7f8c8d; color: #fff; }
  input[type=number], input[type=password], input[type=text] {
    background: #0a0a1a; border: 1px solid #444; color: #e0e0e0;
    padding: 8px 12px; border-radius: 6px; font-size: 0.9rem;
  }
  input:focus { outline: none; border-color: #ffd700; }
  table { width: 100%; border-collapse: collapse; }
  th { background: #1a1a3e; color: #ffd700; padding: 10px 8px; font-size: 0.85rem; text-align: left; }
  td { padding: 9px 8px; border-bottom: 1px solid #1a1a3e; font-size: 0.88rem; }
  tr:hover td { background: rgba(255,255,255,0.04); }
  .alert { padding: 12px 16px; border-radius: 8px; margin-bottom: 16px; font-size: 0.9rem; }
  .alert-warning { background: #7d4e0c; border-left: 4px solid #f39c12; }
  .alert-success { background: #0d4d2e; border-left: 4px solid #27ae60; }
  .locked-badge { background: #555; color: #aaa; padding: 3px 8px; border-radius: 4px; font-size: 0.75rem; }
</style>
{% block head %}{% endblock %}
</head>
<body>
<nav class="navbar">
  <h1>🔥 Chảo Lửa World Cup 2026</h1>
  <div>
    <a href="/chon">⚽ Nhập kèo</a>
    <a href="/xem">🏆 BXH</a>
    <a href="/admin">⚙️ Admin</a>
  </div>
</nav>
<div class="container">
{% block content %}{% endblock %}
</div>
</body>
</html>
