from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import connection
from django.conf import settings
import sys


class Command(BaseCommand):
    help = 'Resetea la base de datos: limpia, migra, crea superusuario e inserta datos iniciales'

    def add_arguments(self, parser):
        parser.add_argument(
            '--no-input',
            action='store_true',
            help='Ejecutar sin confirmación interactiva',
        )

    def handle(self, *args, **options):
        no_input = options.get('no_input', False)
        
        if not no_input:
            self.stdout.write(
                self.style.WARNING(
                    '⚠️  ADVERTENCIA: Este comando eliminará TODOS los datos de la base de datos.'
                )
            )
            confirm = input('¿Estás seguro de que quieres continuar? (yes/no): ')
            if confirm.lower() != 'yes':
                self.stdout.write(self.style.ERROR('Operación cancelada.'))
                sys.exit(0)
        
        self.stdout.write(self.style.SUCCESS('\n🔄 Iniciando reset de base de datos...\n'))
        
        # Paso 1: Limpiar base de datos
        self.stdout.write(self.style.WARNING('1️⃣  Limpiando base de datos...'))
        try:
            with connection.cursor() as cursor:
                # Obtener todas las tablas
                if settings.DATABASES['default']['ENGINE'] == 'django.db.backends.postgresql':
                    cursor.execute("""
                        SELECT tablename FROM pg_tables 
                        WHERE schemaname = 'public'
                    """)
                    tables = [row[0] for row in cursor.fetchall()]
                    
                    if tables:
                        # Desactivar foreign keys temporalmente
                        cursor.execute('SET session_replication_role = replica;')
                        # Eliminar todas las tablas
                        for table in tables:
                            cursor.execute(f'DROP TABLE IF EXISTS "{table}" CASCADE;')
                        cursor.execute('SET session_replication_role = DEFAULT;')
                        self.stdout.write(
                            self.style.SUCCESS(f'   ✓ Eliminadas {len(tables)} tablas')
                        )
                    else:
                        self.stdout.write(self.style.SUCCESS('   ✓ Base de datos ya está vacía'))
                else:
                    # Para SQLite, simplemente eliminar el archivo
                    db_path = settings.DATABASES['default']['NAME']
                    import os
                    if os.path.exists(db_path):
                        os.remove(db_path)
                        self.stdout.write(self.style.SUCCESS('   ✓ Archivo de base de datos eliminado'))
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'   ✗ Error al limpiar base de datos: {str(e)}')
            )
            sys.exit(1)
        
        # Paso 2: Ejecutar migraciones
        self.stdout.write(self.style.WARNING('\n2️⃣  Ejecutando migraciones...'))
        try:
            call_command('migrate', verbosity=0, interactive=False)
            self.stdout.write(self.style.SUCCESS('   ✓ Migraciones aplicadas correctamente'))
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'   ✗ Error al ejecutar migraciones: {str(e)}')
            )
            sys.exit(1)
        
        # Paso 3: Crear superusuario
        self.stdout.write(self.style.WARNING('\n3️⃣  Creando superusuario...'))
        try:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            
            username = 'Eilix'
            email = 'eilix@superfintech.com'
            password = 'admin123'
            
            if not User.objects.filter(username=username).exists():
                User.objects.create_superuser(username=username, email=email, password=password)
                self.stdout.write(self.style.SUCCESS(f'   ✓ Superusuario "{username}" creado'))
            else:
                self.stdout.write(self.style.WARNING(f'   ⚠ Superusuario "{username}" ya existe'))
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'   ✗ Error al crear superusuario: {str(e)}')
            )
            sys.exit(1)
        
        # Paso 4: Insertar datos iniciales
        self.stdout.write(self.style.WARNING('\n4️⃣  Insertando datos iniciales...'))
        try:
            call_command('create_initial_data', verbosity=0)
            self.stdout.write(self.style.SUCCESS('   ✓ Datos iniciales insertados'))
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'   ✗ Error al insertar datos iniciales: {str(e)}')
            )
            sys.exit(1)
        
        self.stdout.write(
            self.style.SUCCESS('\n✅ Reset de base de datos completado exitosamente!\n')
        )
        self.stdout.write('📝 Credenciales:')
        self.stdout.write('   Usuario: Eilix')
        self.stdout.write('   Contraseña: admin123')
        self.stdout.write('\n💡 Puedes acceder al admin en: http://localhost:8000/admin/\n')

