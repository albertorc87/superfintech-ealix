#!/usr/bin/env python
"""
Script para crear superusuario si no existe al levantar el contenedor
"""
import os
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'superfintech_api.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def create_superuser():
    username = 'Eilix'
    email = 'eilix@superfintech.com'
    password = 'admin123'
    
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, email=email, password=password)
        print(f'Superusuario "{username}" creado exitosamente.')
        return True
    else:
        print(f'Superusuario "{username}" ya existe.')
        return False

if __name__ == '__main__':
    create_superuser()

