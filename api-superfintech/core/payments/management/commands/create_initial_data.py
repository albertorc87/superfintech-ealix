from django.core.management.base import BaseCommand
from core.merchants.models import Merchant
from core.vouchers.models import Voucher
from decimal import Decimal


class Command(BaseCommand):
    help = 'Crea datos iniciales: merchant MyCustomShop y vouchers de ejemplo'

    def handle(self, *args, **options):
        # Crear merchant MyCustomShop
        merchant, created = Merchant.objects.get_or_create(
            domain='localhost:3002',
            defaults={
                'name': 'MyCustomShop',
                'is_active': True,
            }
        )
        
        if created:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n✅ Merchant "{merchant.name}" creado exitosamente'
                )
            )
        else:
            self.stdout.write(
                self.style.WARNING(
                    f'\n⚠️  Merchant "{merchant.name}" ya existe'
                )
            )
        
        # Mostrar API Key de forma destacada
        self.stdout.write(
            self.style.SUCCESS(
                f'\n🔑 API KEY DEL MERCHANT:\n'
                f'   {merchant.api_key}\n'
                f'\n💡 Copia esta API key y configúrala en host-mycustomshop/app.js\n'
            )
        )
        
        # Crear algunos vouchers de ejemplo
        vouchers_data = [
            {
                'voucher_code': 'VCH-2024-ABC123',
                'security_code': '1234',
                'balance': Decimal('500.00'),
            },
            {
                'voucher_code': 'VCH-2024-XYZ789',
                'security_code': '5678',
                'balance': Decimal('200.00'),
            },
            {
                'voucher_code': 'VCH-2024-DEMO001',
                'security_code': '0000',
                'balance': Decimal('1000.00'),
            },
        ]
        
        created_count = 0
        for voucher_data in vouchers_data:
            voucher, created = Voucher.objects.get_or_create(
                voucher_code=voucher_data['voucher_code'],
                defaults={
                    'security_code': voucher_data['security_code'],
                    'balance': voucher_data['balance'],
                    'is_active': True,
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Voucher "{voucher.voucher_code}" creado con balance: €{voucher.balance}'
                    )
                )
        
        if created_count == 0:
            self.stdout.write(
                self.style.WARNING('Todos los vouchers de ejemplo ya existen.')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'Se crearon {created_count} vouchers de ejemplo.')
            )

