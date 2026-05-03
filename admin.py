from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from functools import wraps
import sqlite3
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'inkstudio_admin_secret_key_2024'

# Configurações
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'inkstudio2024'

def admin_required(f):
    """Decorador para exigir login de administrador"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_db_connection():
    """Conexão com o banco de dados"""
    conn = sqlite3.connect('inkstudio.db')
    conn.row_factory = sqlite3.Row
    return conn

# ===== ROTAS DE ADMINISTRAÇÃO =====

@app.route('/admin')
def admin_index():
    """Página inicial do admin"""
    if 'admin_logged_in' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/admin/login', methods=['GET', 'POST'])
def login():
    """Login do administrador"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            flash('Login realizado com sucesso!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuário ou senha incorretos!', 'error')
    
    return '''
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Login - Admin InkStudio</title>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #0A0A0A 0%, #1A1A1A 100%);
                min-height: 100vh;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            .login-container {
                background: rgba(26, 26, 26, 0.9);
                padding: 3rem;
                border-radius: 15px;
                border: 1px solid #D4AF37;
                box-shadow: 0 20px 40px rgba(0, 0, 0, 0.5);
                width: 100%;
                max-width: 400px;
            }
            h1 {
                color: #D4AF37;
                text-align: center;
                margin-bottom: 2rem;
                font-size: 2rem;
            }
            .form-group {
                margin-bottom: 1.5rem;
            }
            label {
                display: block;
                color: #D4AF37;
                margin-bottom: 0.5rem;
                font-weight: bold;
            }
            input {
                width: 100%;
                padding: 1rem;
                background: rgba(10, 10, 10, 0.5);
                border: 1px solid #2A2A2A;
                border-radius: 8px;
                color: #FFFFFF;
                font-size: 1rem;
            }
            input:focus {
                outline: none;
                border-color: #D4AF37;
                box-shadow: 0 0 15px rgba(212, 175, 55, 0.3);
            }
            .btn {
                width: 100%;
                padding: 1rem;
                background: linear-gradient(45deg, #D4AF37, #DC143C);
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                font-size: 1rem;
                font-weight: bold;
                cursor: pointer;
                transition: all 0.3s ease;
            }
            .btn:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 30px rgba(212, 175, 55, 0.5);
            }
            .flash {
                padding: 1rem;
                margin-bottom: 1rem;
                border-radius: 8px;
                text-align: center;
            }
            .flash.success {
                background: rgba(0, 255, 0, 0.1);
                border: 1px solid #00FF00;
                color: #00FF00;
            }
            .flash.error {
                background: rgba(220, 20, 60, 0.1);
                border: 1px solid #DC143C;
                color: #DC143C;
            }
        </style>
    </head>
    <body>
        <div class="login-container">
            <h1>InkStudio Admin</h1>
            
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="flash {{ category }}">{{ message }}</div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            <form method="post">
                <div class="form-group">
                    <label for="username">Usuário:</label>
                    <input type="text" id="username" name="username" required>
                </div>
                <div class="form-group">
                    <label for="password">Senha:</label>
                    <input type="password" id="password" name="password" required>
                </div>
                <button type="submit" class="btn">Entrar</button>
            </form>
        </div>
    </body>
    </html>
    '''

@app.route('/admin/logout')
def logout():
    """Logout do administrador"""
    session.clear()
    flash('Logout realizado com sucesso!', 'success')
    return redirect(url_for('login'))

@app.route('/admin/dashboard')
@admin_required
def dashboard():
    """Dashboard principal"""
    conn = get_db_connection()
    
    # Estatísticas
    total_bookings = conn.execute('SELECT COUNT(*) as count FROM bookings').fetchone()['count']
    pending_bookings = conn.execute('SELECT COUNT(*) as count FROM bookings WHERE status = "pending"').fetchone()['count']
    confirmed_bookings = conn.execute('SELECT COUNT(*) as count FROM bookings WHERE status = "confirmed"').fetchone()['count']
    total_clients = conn.execute('SELECT COUNT(*) as count FROM clients').fetchone()['count']
    
    # Agendamentos recentes
    recent_bookings = conn.execute('''
        SELECT * FROM bookings 
        ORDER BY created_at DESC 
        LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return f'''
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard - Admin InkStudio</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #0A0A0A 0%, #1A1A1A 100%);
                color: #FFFFFF;
                min-height: 100vh;
            }}
            .header {{
                background: rgba(0, 0, 0, 0.9);
                padding: 1rem 2rem;
                border-bottom: 1px solid #D4AF37;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .logo {{
                color: #D4AF37;
                font-size: 1.5rem;
                font-weight: bold;
            }}
            .nav-links a {{
                color: #FFFFFF;
                text-decoration: none;
                margin-left: 2rem;
                transition: color 0.3s ease;
            }}
            .nav-links a:hover {{
                color: #D4AF37;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                padding: 2rem;
            }}
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 2rem;
                margin-bottom: 3rem;
            }}
            .stat-card {{
                background: rgba(26, 26, 26, 0.9);
                padding: 2rem;
                border-radius: 15px;
                border: 1px solid #2A2A2A;
                text-align: center;
                transition: all 0.3s ease;
            }}
            .stat-card:hover {{
                border-color: #D4AF37;
                box-shadow: 0 10px 30px rgba(212, 175, 55, 0.2);
            }}
            .stat-number {{
                font-size: 3rem;
                color: #D4AF37;
                font-weight: bold;
                margin-bottom: 0.5rem;
            }}
            .stat-label {{
                color: #B0B0B0;
                text-transform: uppercase;
                letter-spacing: 1px;
            }}
            .recent-bookings {{
                background: rgba(26, 26, 26, 0.9);
                padding: 2rem;
                border-radius: 15px;
                border: 1px solid #2A2A2A;
            }}
            .section-title {{
                color: #D4AF37;
                font-size: 1.5rem;
                margin-bottom: 1.5rem;
                border-bottom: 2px solid #D4AF37;
                padding-bottom: 0.5rem;
            }}
            .booking-item {{
                background: rgba(10, 10, 10, 0.5);
                padding: 1rem;
                border-radius: 8px;
                margin-bottom: 1rem;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .booking-info h4 {{
                color: #D4AF37;
                margin-bottom: 0.5rem;
            }}
            .booking-info p {{
                color: #B0B0B0;
                font-size: 0.9rem;
            }}
            .status {{
                padding: 0.5rem 1rem;
                border-radius: 20px;
                font-size: 0.8rem;
                font-weight: bold;
                text-transform: uppercase;
            }}
            .status.pending {{
                background: rgba(255, 165, 0, 0.2);
                color: #FFA500;
                border: 1px solid #FFA500;
            }}
            .status.confirmed {{
                background: rgba(0, 255, 0, 0.2);
                color: #00FF00;
                border: 1px solid #00FF00;
            }}
            .status.cancelled {{
                background: rgba(220, 20, 60, 0.2);
                color: #DC143C;
                border: 1px solid #DC143C;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <div class="logo">InkStudio Admin</div>
            <div class="nav-links">
                <a href="/admin/dashboard">Dashboard</a>
                <a href="/admin/bookings">Agendamentos</a>
                <a href="/admin/gallery">Galeria</a>
                <a href="/admin/testimonials">Depoimentos</a>
                <a href="/admin/logout">Sair</a>
            </div>
        </div>
        
        <div class="container">
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-number">{total_bookings}</div>
                    <div class="stat-label">Total Agendamentos</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{pending_bookings}</div>
                    <div class="stat-label">Pendentes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{confirmed_bookings}</div>
                    <div class="stat-label">Confirmados</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">{total_clients}</div>
                    <div class="stat-label">Clientes</div>
                </div>
            </div>
            
            <div class="recent-bookings">
                <h2 class="section-title">Agendamentos Recentes</h2>
                {generate_booking_items(recent_bookings)}
            </div>
        </div>
    </body>
    </html>
    '''

def generate_booking_items(bookings):
    """Gera HTML dos itens de agendamento"""
    items_html = ""
    for booking in bookings:
        status_class = booking['status']
        items_html += f'''
        <div class="booking-item">
            <div class="booking-info">
                <h4>{booking['name']}</h4>
                <p>{booking['phone']} | {booking['preferred_date']}</p>
                <p>{booking['tattoo_description'][:50]}...</p>
            </div>
            <span class="status {status_class}">{booking['status']}</span>
        </div>
        '''
    return items_html

@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    """Gerenciamento de agendamentos"""
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT * FROM bookings 
        ORDER BY created_at DESC
    ''').fetchall()
    conn.close()
    
    return render_admin_template('bookings.html', bookings=bookings)

@app.route('/admin/bookings/<int:booking_id>/update', methods=['POST'])
@admin_required
def update_booking_status(booking_id):
    """Atualizar status do agendamento"""
    status = request.form.get('status')
    
    conn = get_db_connection()
    conn.execute('''
        UPDATE bookings 
        SET status = ?, updated_at = CURRENT_TIMESTAMP 
        WHERE id = ?
    ''', (status, booking_id))
    conn.commit()
    conn.close()
    
    flash('Status atualizado com sucesso!', 'success')
    return redirect(url_for('admin_bookings'))

def render_admin_template(template_name, **context):
    """Renderiza template de admin simples"""
    # Template HTML básico para admin
    html_template = f'''
    <!DOCTYPE html>
    <html lang="pt-br">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Admin - InkStudio Tattoo</title>
        <style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #0A0A0A 0%, #1A1A1A 100%);
                color: #FFFFFF;
                min-height: 100vh;
            }}
            .header {{
                background: rgba(0, 0, 0, 0.9);
                padding: 1rem 2rem;
                border-bottom: 1px solid #D4AF37;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }}
            .logo {{
                color: #D4AF37;
                font-size: 1.5rem;
                font-weight: bold;
            }}
            .nav-links a {{
                color: #FFFFFF;
                text-decoration: none;
                margin-left: 2rem;
                transition: color 0.3s ease;
            }}
            .nav-links a:hover {{
                color: #D4AF37;
            }}
            .container {{
                max-width: 1200px;
                margin: 0 auto;
                padding: 2rem;
            }}
            .page-title {{
                color: #D4AF37;
                font-size: 2rem;
                margin-bottom: 2rem;
                border-bottom: 2px solid #D4AF37;
                padding-bottom: 0.5rem;
            }}
            .booking-list {{
                display: flex;
                flex-direction: column;
                gap: 1rem;
            }}
            .booking-card {{
                background: rgba(26, 26, 26, 0.9);
                padding: 2rem;
                border-radius: 15px;
                border: 1px solid #2A2A2A;
                transition: all 0.3s ease;
            }}
            .booking-card:hover {{
                border-color: #D4AF37;
                box-shadow: 0 10px 30px rgba(212, 175, 55, 0.2);
            }}
            .booking-header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 1rem;
            }}
            .booking-title {{
                color: #D4AF37;
                font-size: 1.3rem;
                font-weight: bold;
            }}
            .booking-meta {{
                color: #B0B0B0;
                margin-bottom: 1rem;
            }}
            .booking-description {{
                color: #FFFFFF;
                margin-bottom: 1rem;
                line-height: 1.5;
            }}
            .booking-actions {{
                display: flex;
                gap: 1rem;
                align-items: center;
            }}
            .status-select {{
                padding: 0.5rem 1rem;
                background: rgba(10, 10, 10, 0.5);
                border: 1px solid #2A2A2A;
                border-radius: 8px;
                color: #FFFFFF;
                cursor: pointer;
            }}
            .btn {{
                padding: 0.5rem 1rem;
                background: linear-gradient(45deg, #D4AF37, #DC143C);
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                transition: all 0.3s ease;
                text-decoration: none;
                display: inline-block;
            }}
            .btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 10px 30px rgba(212, 175, 55, 0.5);
            }}
            .status {{
                padding: 0.5rem 1rem;
                border-radius: 20px;
                font-size: 0.8rem;
                font-weight: bold;
                text-transform: uppercase;
            }}
            .status.pending {{
                background: rgba(255, 165, 0, 0.2);
                color: #FFA500;
                border: 1px solid #FFA500;
            }}
            .status.confirmed {{
                background: rgba(0, 255, 0, 0.2);
                color: #00FF00;
                border: 1px solid #00FF00;
            }}
            .status.cancelled {{
                background: rgba(220, 20, 60, 0.2);
                color: #DC143C;
                border: 1px solid #DC143C;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            <div class="logo">InkStudio Admin</div>
            <div class="nav-links">
                <a href="/admin/dashboard">Dashboard</a>
                <a href="/admin/bookings">Agendamentos</a>
                <a href="/admin/gallery">Galeria</a>
                <a href="/admin/testimonials">Depoimentos</a>
                <a href="/admin/logout">Sair</a>
            </div>
        </div>
        
        <div class="container">
            <h1 class="page-title">Gerenciamento de Agendamentos</h1>
            
            <div class="booking-list">
                {generate_booking_cards(context.get('bookings', []))}
            </div>
        </div>
    </body>
    </html>
    '''
    
    return html_template

def generate_booking_cards(bookings):
    """Gera HTML dos cards de agendamento"""
    cards_html = ""
    for booking in bookings:
        status_class = booking['status']
        cards_html += f'''
        <div class="booking-card">
            <div class="booking-header">
                <div class="booking-title">{booking['name']}</div>
                <span class="status {status_class}">{booking['status']}</span>
            </div>
            <div class="booking-meta">
                <strong>Telefone:</strong> {booking['phone']} | 
                <strong>Data:</strong> {booking['preferred_date']} | 
                <strong>Estilo:</strong> {booking['style'] or 'Não especificado'} | 
                <strong>Tamanho:</strong> {booking['size'] or 'Não especificado'}
            </div>
            <div class="booking-description">
                <strong>Descrição:</strong> {booking['tattoo_description']}
            </div>
            <div class="booking-actions">
                <form method="post" action="/admin/bookings/{booking['id']}/update" style="display: flex; gap: 1rem; align-items: center;">
                    <select name="status" class="status-select">
                        <option value="pending" {'selected' if booking['status'] == 'pending' else ''}>Pendente</option>
                        <option value="confirmed" {'selected' if booking['status'] == 'confirmed' else ''}>Confirmado</option>
                        <option value="cancelled" {'selected' if booking['status'] == 'cancelled' else ''}>Cancelado</option>
                        <option value="completed" {'selected' if booking['status'] == 'completed' else ''}>Concluído</option>
                    </select>
                    <button type="submit" class="btn">Atualizar</button>
                </form>
            </div>
        </div>
        '''
    return cards_html

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
