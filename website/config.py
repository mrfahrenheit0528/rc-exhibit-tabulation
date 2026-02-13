from os import path

class Config:
    SECRET_KEY = 'dev_key_change_in_prod'
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{path.abspath(path.join(path.dirname(__file__), "..", "instance", "database.db"))}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
