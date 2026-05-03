# Configurações do InkStudio Tattoo Backend

class Config:
    """Configurações base"""
    SECRET_KEY = 'inkstudio_tattoo_secret_key_2024'
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    
    # Configurações de e-mail (ajustar para seu servidor)
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'seu_email@gmail.com'
    MAIL_PASSWORD = 'sua_senha_app'
    MAIL_DEFAULT_SENDER = 'seu_email@gmail.com'
    
    # Configurações do banco de dados
    DATABASE = 'inkstudio.db'
    
    # Configurações de CORS
    CORS_ORIGINS = ["http://localhost:8080", "http://127.0.0.1:8080"]

class DevelopmentConfig(Config):
    """Configurações de desenvolvimento"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Configurações de produção"""
    DEBUG = False
    TESTING = False
    
    # Em produção, usar variáveis de ambiente
    import os
    SECRET_KEY = os.environ.get('SECRET_KEY', Config.SECRET_KEY)
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', Config.MAIL_USERNAME)
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', Config.MAIL_PASSWORD)

class TestingConfig(Config):
    """Configurações de teste"""
    TESTING = True
    DATABASE = 'test_inkstudio.db'

# Configuração ativa
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
