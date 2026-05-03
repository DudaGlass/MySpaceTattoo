# InkStudio Tattoo - Website Profissional

Site profissional completo para estúdio de tatuagem com backend Python, frontend moderno e sistema de agendamento online.

## 🎨 **Características**

### **Frontend (HTML/CSS/JavaScript)**
- **Design Dark Elegante**: Tema preto com detalhes dourados e vermelhos
- **Totalmente Responsivo**: Funciona perfeitamente em mobile e desktop
- **Animações Suaves**: Efeitos de scroll, hover e transições impactantes
- **Galeria Interativa**: Filtros por estilo com efeito zoom
- **Formulário Inteligente**: Validação em tempo real e máscara de telefone
- **SEO Otimizado**: HTML5 semântico e meta tags

### **Backend (Python/Flask)**
- **API REST Completa**: Endpoints para gerenciamento de dados
- **Banco de Dados SQLite**: Armazenamento local de agendamentos
- **Sistema de E-mails**: Notificações automáticas para clientes
- **Painel Admin**: Interface para gerenciar agendamentos
- **Validação Robusta**: Segurança e tratamento de erros

### **Funcionalidades**
- ✅ Agendamento online com confirmação por e-mail
- ✅ Galeria de trabalhos filtrável por estilo
- ✅ Sistema de depoimentos com aprovação
- ✅ Dashboard administrativo
- ✅ Integração WhatsApp
- ✅ Estatísticas em tempo real
- ✅ Backup automático no localStorage

## 🚀 **Instalação Rápida**

### **Pré-requisitos**
- Python 3.8+
- npm (opcional, para desenvolvimento)

### **1. Clonar o Projeto**
```bash
git clone <repository-url>
cd MySpaceTattoo
```

### **2. Instalar Dependências Python**
```bash
pip install -r requirements.txt
```

### **3. Configurar E-mail (Opcional)**
Editar `app.py` ou `config.py`:
```python
MAIL_USERNAME = 'seu_email@gmail.com'
MAIL_PASSWORD = 'sua_senha_app'  # Senha de app do Gmail
```

### **4. Iniciar Servidor**
```bash
python app.py
```

### **5. Acessar o Site**
- **Site Principal**: http://localhost:5000
- **Painel Admin**: http://localhost:5001/admin
  - Usuário: `admin`
  - Senha: `inkstudio2024`

## 📁 **Estrutura do Projeto**

```
MySpaceTattoo/
├── index.html          # Página principal
├── style.css           # Estilos CSS
├── script.js           # JavaScript frontend
├── app.py              # Backend Flask
├── admin.py            # Painel administrativo
├── config.py           # Configurações
├── requirements.txt    # Dependências Python
├── README.md          # Documentação
├── inkstudio.db       # Banco de dados (criado automaticamente)
└── uploads/           # Uploads de imagens (criado automaticamente)
```

## 🔧 **Configuração Detalhada**

### **Variáveis de Ambiente (Produção)**
```bash
export SECRET_KEY='sua_chave_secreta'
export MAIL_USERNAME='seu_email@dominio.com'
export MAIL_PASSWORD='sua_senha'
export FLASK_ENV='production'
```

### **Configuração de E-mail**

#### **Gmail**
1. Ativar autenticação de dois fatores
2. Gerar senha de app
3. Usar senha de app no `MAIL_PASSWORD`

#### **Outros Provedores**
```python
# Outlook/Hotmail
MAIL_SERVER = 'smtp-mail.outlook.com'
MAIL_PORT = 587

# Yahoo
MAIL_SERVER = 'smtp.mail.yahoo.com'
MAIL_PORT = 587
```

## 📡 **API Endpoints**

### **Agendamentos**
- `POST /api/bookings` - Criar agendamento
- `GET /api/bookings` - Listar todos
- `GET /api/bookings/<uuid>` - Obter específico
- `PUT /api/bookings/<uuid>` - Atualizar status

### **Galeria**
- `GET /api/gallery` - Listar imagens
- `POST /api/gallery` - Adicionar imagem

### **Depoimentos**
- `GET /api/testimonials` - Listar aprovados
- `POST /api/testimonials` - Enviar depoimento

### **Estilos**
- `GET /api/styles` - Listar estilos disponíveis

### **Estatísticas**
- `GET /api/stats` - Dados do dashboard

## 🎯 **Uso do Sistema**

### **Para Clientes**
1. Acessar o site
2. Navegar pela galeria e estilos
3. Preencher formulário de agendamento
4. Receber e-mail de confirmação
5. Aguardar contato do estúdio

### **Para Administradores**
1. Acessar `/admin`
2. Fazer login com credenciais
3. Visualizar dashboard
4. Gerenciar agendamentos
5. Aprovar depoimentos
6. Atualizar galeria

## 🛠️ **Personalização**

### **Cores e Tema**
Editar `style.css`:
```css
:root {
    --primary-color: #D4AF37;  /* Dourado */
    --secondary-color: #DC143C; /* Vermelho */
    --dark-bg: #0A0A0A;        /* Fundo */
}
```

### **Informações do Estúdio**
Editar `index.html`:
- Nome e contato
- Endereço e horário
- WhatsApp e redes sociais

### **Conteúdo Inicial**
O sistema cria dados demo automaticamente:
- 4 estilos de tatuagem
- 6 imagens na galeria
- 3 depoimentos

## 🔒 **Segurança**

### **Backend**
- CSRF protection
- Input validation
- SQL injection prevention
- CORS configuration

### **Admin**
- Login protegido
- Session management
- Rate limiting (recomendado)

### **Frontend**
- XSS protection
- Form validation
- Secure headers

## 📱 **Deploy**

### **Produção (Heroku)**
```bash
# Instalar Heroku CLI
heroku create inkstudio-tattoo
heroku config:set FLASK_ENV=production
heroku config:set SECRET_KEY=sua_chave
git push heroku main
```

### **Produção (VPS)**
```bash
# Instalar Nginx + Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 🐛 **Troubleshooting**

### **Problemas Comuns**

#### **E-mail não funciona**
- Verificar configuração SMTP
- Usar senha de app (Gmail)
- Testar com diferentes provedores

#### **Banco de dados não cria**
- Verificar permissões de pasta
- Instalar sqlite3: `pip install pysqlite3`

#### **CSS não carrega**
- Verificar caminhos dos arquivos
- Limpar cache do navegador

#### **API não responde**
- Verificar se servidor Flask está rodando
- Testar endpoints com Postman/curl

### **Logs e Debug**
```bash
# Ativar debug mode
export FLASK_DEBUG=1

# Verificar logs
tail -f /var/log/nginx/error.log
```

## 🔄 **Atualizações e Manutenção**

### **Backup do Banco**
```bash
cp inkstudio.db backup_inkstudio_$(date +%Y%m%d).db
```

### **Atualizar Dependências**
```bash
pip freeze > requirements.txt
pip install -r requirements.txt --upgrade
```

### **Monitoramento**
- Configurar Uptime Robot
- Monitorar logs de erro
- Verificar espaço em disco

## 📞 **Suporte**

### **Documentação**
- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLite Documentation](https://sqlite.org/docs.html)
- [MDN Web Docs](https://developer.mozilla.org/)

### **Contato**
- E-mail: contato@inkstudio.com.br
- WhatsApp: (11) 99999-9999

## 📄 **Licença**

Este projeto é licenciado sob MIT License.

---

## 🎉 **Pronto para Usar!**

Após seguir os passos de instalação, seu site profissional da InkStudio Tattoo estará rodando com:

- ✅ Design moderno e responsivo
- ✅ Sistema completo de agendamentos
- ✅ Painel administrativo
- ✅ Notificações por e-mail
- ✅ Banco de dados funcional
- ✅ API REST completa

**Aproveite seu novo site profissional!** 🚀
