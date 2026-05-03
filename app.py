from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
from flask_mail import Mail, Message
from datetime import datetime
import sqlite3
import json
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Configuração
app.config['SECRET_KEY'] = 'inkstudio_tattoo_secret_key_2024'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Configuração de e-mail (ajustar para seu servidor)
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'seu_email@gmail.com'
app.config['MAIL_PASSWORD'] = 'sua_senha_app'
app.config['MAIL_DEFAULT_SENDER'] = 'seu_email@gmail.com'

mail = Mail(app)

# Criar pasta de uploads se não existir
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ===== BANCO DE DADOS =====
def init_db():
    conn = sqlite3.connect('inkstudio.db')
    cursor = conn.cursor()
    
    # Tabela de agendamentos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uuid TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            tattoo_description TEXT NOT NULL,
            style TEXT,
            preferred_date TEXT NOT NULL,
            size TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de clientes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de estilos de tatuagem
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tattoo_styles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de galeria
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS gallery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            style TEXT NOT NULL,
            image_url TEXT NOT NULL,
            featured BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela de depoimentos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS testimonials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            tattoo_style TEXT,
            testimonial_text TEXT NOT NULL,
            rating INTEGER DEFAULT 5,
            client_image TEXT,
            approved BOOLEAN DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Inicializar banco de dados
init_db()

# ===== ROTAS DA API =====

@app.route('/')
def index():
    """Serve o arquivo HTML principal"""
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Serve arquivos estáticos (CSS, JS, imagens)"""
    return send_from_directory('.', filename)

@app.route('/api/bookings', methods=['POST'])
def create_booking():
    """Criar novo agendamento"""
    try:
        data = request.get_json()
        
        # Validação básica
        required_fields = ['name', 'phone', 'tattoo_description', 'preferred_date']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        # Gerar UUID único
        booking_uuid = str(uuid.uuid4())
        
        # Salvar no banco de dados
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO bookings (uuid, name, phone, email, tattoo_description, 
                                style, preferred_date, size)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            booking_uuid,
            data['name'],
            data['phone'],
            data.get('email', ''),
            data['tattoo_description'],
            data.get('style', ''),
            data['preferred_date'],
            data.get('size', '')
        ))
        
        booking_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Enviar e-mail de confirmação
        try:
            send_booking_confirmation(data, booking_uuid)
        except Exception as e:
            print(f"Erro ao enviar e-mail: {e}")
        
        # Salvar cliente se não existir
        save_client_if_new(data['name'], data['phone'], data.get('email', ''))
        
        return jsonify({
            'success': True,
            'booking_id': booking_id,
            'uuid': booking_uuid,
            'message': 'Agendamento criado com sucesso!'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bookings', methods=['GET'])
def get_bookings():
    """Listar todos os agendamentos"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM bookings 
            ORDER BY created_at DESC
        ''')
        
        bookings = cursor.fetchall()
        conn.close()
        
        # Converter para dicionário
        bookings_list = []
        for booking in bookings:
            bookings_list.append({
                'id': booking[0],
                'uuid': booking[1],
                'name': booking[2],
                'phone': booking[3],
                'email': booking[4],
                'tattoo_description': booking[5],
                'style': booking[6],
                'preferred_date': booking[7],
                'size': booking[8],
                'status': booking[9],
                'created_at': booking[10],
                'updated_at': booking[11]
            })
        
        return jsonify(bookings_list)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bookings/<uuid>', methods=['GET'])
def get_booking(uuid):
    """Obter agendamento específico por UUID"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM bookings WHERE uuid = ?', (uuid,))
        booking = cursor.fetchone()
        conn.close()
        
        if not booking:
            return jsonify({'error': 'Agendamento não encontrado'}), 404
        
        return jsonify({
            'id': booking[0],
            'uuid': booking[1],
            'name': booking[2],
            'phone': booking[3],
            'email': booking[4],
            'tattoo_description': booking[5],
            'style': booking[6],
            'preferred_date': booking[7],
            'size': booking[8],
            'status': booking[9],
            'created_at': booking[10],
            'updated_at': booking[11]
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/bookings/<uuid>', methods=['PUT'])
def update_booking(uuid):
    """Atualizar status do agendamento"""
    try:
        data = request.get_json()
        
        if 'status' not in data:
            return jsonify({'error': 'Status é obrigatório'}), 400
        
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE bookings 
            SET status = ?, updated_at = CURRENT_TIMESTAMP 
            WHERE uuid = ?
        ''', (data['status'], uuid))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Agendamento atualizado'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/gallery', methods=['GET'])
def get_gallery():
    """Obter imagens da galeria"""
    try:
        style_filter = request.args.get('style', '')
        
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        if style_filter and style_filter != 'all':
            cursor.execute('''
                SELECT * FROM gallery 
                WHERE style = ? 
                ORDER BY featured DESC, created_at DESC
            ''', (style_filter,))
        else:
            cursor.execute('''
                SELECT * FROM gallery 
                ORDER BY featured DESC, created_at DESC
            ''')
        
        gallery_items = cursor.fetchall()
        conn.close()
        
        gallery_list = []
        for item in gallery_items:
            gallery_list.append({
                'id': item[0],
                'title': item[1],
                'description': item[2],
                'style': item[3],
                'image_url': item[4],
                'featured': bool(item[5]),
                'created_at': item[6]
            })
        
        return jsonify(gallery_list)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/gallery', methods=['POST'])
def add_gallery_item():
    """Adicionar novo item à galeria"""
    try:
        data = request.get_json()
        
        required_fields = ['title', 'style', 'image_url']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO gallery (title, description, style, image_url, featured)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['title'],
            data.get('description', ''),
            data['style'],
            data['image_url'],
            data.get('featured', False)
        ))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Item adicionado à galeria'}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/testimonials', methods=['GET'])
def get_testimonials():
    """Obter depoimentos aprovados"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM testimonials 
            WHERE approved = 1 
            ORDER BY created_at DESC
        ''')
        
        testimonials = cursor.fetchall()
        conn.close()
        
        testimonials_list = []
        for testimonial in testimonials:
            testimonials_list.append({
                'id': testimonial[0],
                'client_name': testimonial[1],
                'tattoo_style': testimonial[2],
                'testimonial_text': testimonial[3],
                'rating': testimonial[4],
                'client_image': testimonial[5],
                'created_at': testimonial[7]
            })
        
        return jsonify(testimonials_list)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/testimonials', methods=['POST'])
def add_testimonial():
    """Adicionar novo depoimento"""
    try:
        data = request.get_json()
        
        required_fields = ['client_name', 'testimonial_text']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Campo {field} é obrigatório'}), 400
        
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO testimonials (client_name, tattoo_style, testimonial_text, rating, client_image)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['client_name'],
            data.get('tattoo_style', ''),
            data['testimonial_text'],
            data.get('rating', 5),
            data.get('client_image', '')
        ))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Depoimento enviado para aprovação'}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/styles', methods=['GET'])
def get_styles():
    """Obter estilos de tatuagem disponíveis"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM tattoo_styles ORDER BY name')
        styles = cursor.fetchall()
        conn.close()
        
        styles_list = []
        for style in styles:
            styles_list.append({
                'id': style[0],
                'name': style[1],
                'description': style[2],
                'image_url': style[3],
                'created_at': style[4]
            })
        
        return jsonify(styles_list)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Obter estatísticas do estúdio"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        # Total de agendamentos
        cursor.execute('SELECT COUNT(*) FROM bookings')
        total_bookings = cursor.fetchone()[0]
        
        # Agendamentos por status
        cursor.execute('SELECT status, COUNT(*) FROM bookings GROUP BY status')
        bookings_by_status = dict(cursor.fetchall())
        
        # Total de clientes
        cursor.execute('SELECT COUNT(*) FROM clients')
        total_clients = cursor.fetchone()[0]
        
        # Total de itens na galeria
        cursor.execute('SELECT COUNT(*) FROM gallery')
        total_gallery = cursor.fetchone()[0]
        
        # Depoimentos aprovados
        cursor.execute('SELECT COUNT(*) FROM testimonials WHERE approved = 1')
        total_testimonials = cursor.fetchone()[0]
        
        conn.close()
        
        return jsonify({
            'total_bookings': total_bookings,
            'bookings_by_status': bookings_by_status,
            'total_clients': total_clients,
            'total_gallery_items': total_gallery,
            'total_testimonials': total_testimonials
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ===== FUNÇÕES AUXILIARES =====

def save_client_if_new(name, phone, email):
    """Salvar cliente se não existir"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        # Verificar se cliente já existe
        cursor.execute('SELECT id FROM clients WHERE phone = ?', (phone,))
        existing = cursor.fetchone()
        
        if not existing:
            cursor.execute('''
                INSERT INTO clients (name, phone, email)
                VALUES (?, ?, ?)
            ''', (name, phone, email))
            conn.commit()
        
        conn.close()
    except Exception as e:
        print(f"Erro ao salvar cliente: {e}")

def send_booking_confirmation(booking_data, uuid):
    """Enviar e-mail de confirmação de agendamento"""
    try:
        msg = Message(
            'Nova Solicitação de Agendamento - InkStudio Tattoo',
            recipients=['contato@inkstudio.com.br']  # E-mail do estúdio
        )
        
        msg.body = f"""
        Nova solicitação de agendamento recebida!
        
        Dados do Cliente:
        Nome: {booking_data['name']}
        Telefone: {booking_data['phone']}
        E-mail: {booking_data.get('email', 'Não informado')}
        
        Detalhes da Tatuagem:
        Descrição: {booking_data['tattoo_description']}
        Estilo: {booking_data.get('style', 'Não especificado')}
        Tamanho: {booking_data.get('size', 'Não especificado')}
        Data Desejada: {booking_data['preferred_date']}
        
        Código do Agendamento: {uuid}
        
        Data da Solicitação: {datetime.now().strftime('%d/%m/%Y %H:%M')}
        
        Entre em contato com o cliente para confirmar o agendamento.
        """
        
        mail.send(msg)
        
        # Enviar cópia para o cliente (se e-mail foi informado)
        if booking_data.get('email'):
            client_msg = Message(
                'Sua Solicitação de Agendamento - InkStudio Tattoo',
                recipients=[booking_data['email']]
            )
            
            client_msg.body = f"""
            Olá {booking_data['name']},
            
            Recebemos sua solicitação de agendamento na InkStudio Tattoo!
            
            Resumo da sua solicitação:
            - Descrição: {booking_data['tattoo_description']}
            - Data desejada: {booking_data['preferred_date']}
            - Código: {uuid}
            
            Entraremos em contato em breve para confirmar os detalhes e agendar sua sessão.
            
            Atenciosamente,
            Equipe InkStudio Tattoo
            (11) 99999-9999
            contato@inkstudio.com.br
            """
            
            mail.send(client_msg)
            
    except Exception as e:
        print(f"Erro ao enviar e-mail: {e}")
        raise e

# ===== INICIALIZAÇÃO DE DADOS DEMO =====

def init_demo_data():
    """Inicializar dados de demonstração"""
    try:
        conn = sqlite3.connect('inkstudio.db')
        cursor = conn.cursor()
        
        # Adicionar estilos de tatuagem
        styles_data = [
            ('Blackwork', 'Preto puro em diferentes densidades, criando contrastes marcantes e designs impactantes.', ''),
            ('Fine Line', 'Linhas finas e delicadas, ideais para designs minimalistas e detalhes precisos.', ''),
            ('Realismo', 'Técnica avançada que reproduz imagens com fidelidade fotográfica impressionante.', ''),
            ('Old School', 'Estilo tradicional americano com linhas grossas, cores vibrantes e designs clássicos.', '')
        ]
        
        cursor.execute('SELECT COUNT(*) FROM tattoo_styles')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO tattoo_styles (name, description, image_url)
                VALUES (?, ?, ?)
            ''', styles_data)
        
        # Adicionar depoimentos
        testimonials_data = [
            ('Maria Silva', 'Blackwork Geométrico', 'A experiência foi incrível! O artista entendeu exatamente o que eu queria e superou minhas expectativas. A tatuagem ficou perfeita!', 5, ''),
            ('João Santos', 'Retrato Realista', 'Profissionalismo e talento em todos os detalhes. O ambiente é limpo e seguro, e o resultado final foi simplesmente impressionante.', 5, ''),
            ('Ana Costa', 'Fine Line Floral', 'Minha primeira tatuagem e não poderia ter escolhido melhor! O artista foi paciente, explicou tudo e o resultado ficou maravilhoso.', 5, '')
        ]
        
        cursor.execute('SELECT COUNT(*) FROM testimonials')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO testimonials (client_name, tattoo_style, testimonial_text, rating, client_image, approved)
                VALUES (?, ?, ?, ?, ?, 1)
            ''', testimonials_data)
        
        # Adicionar itens à galeria
        gallery_data = [
            ('Blackwork Geométrico', 'Design moderno e minimalista', 'blackwork', 'https://picsum.photos/seed/tattoo1/400/400', 1),
            ('Fine Line Floral', 'Linhas delicadas e precisas', 'fineline', 'https://picsum.photos/seed/tattoo2/400/400', 1),
            ('Retrato Realista', 'Detalhes impressionantes', 'realism', 'https://picsum.photos/seed/tattoo3/400/400', 1),
            ('Old School Anchor', 'Estilo clássico atemporal', 'oldschool', 'https://picsum.photos/seed/tattoo4/400/400', 1),
            ('Mandala Blackwork', 'Simetria perfeita', 'blackwork', 'https://picsum.photos/seed/tattoo5/400/400', 0),
            ('Fine Line Constelação', 'Estrelas e conexões', 'fineline', 'https://picsum.photos/seed/tattoo6/400/400', 0)
        ]
        
        cursor.execute('SELECT COUNT(*) FROM gallery')
        if cursor.fetchone()[0] == 0:
            cursor.executemany('''
                INSERT INTO gallery (title, description, style, image_url, featured)
                VALUES (?, ?, ?, ?, ?)
            ''', gallery_data)
        
        conn.commit()
        conn.close()
        print("Dados de demonstração inicializados com sucesso!")
        
    except Exception as e:
        print(f"Erro ao inicializar dados demo: {e}")

# Inicializar dados demo
init_demo_data()

# ===== TRATAMENTO DE ERROS =====

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Recurso não encontrado'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Erro interno do servidor'}), 500

if __name__ == '__main__':
    print("🚀 Iniciando servidor InkStudio Tattoo...")
    print("📍 API disponível em: http://localhost:5000/api")
    print("🌐 Site disponível em: http://localhost:5000")
    print("📊 Banco de dados SQLite criado em: inkstudio.db")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
