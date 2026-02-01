from django.core.management.base import BaseCommand
from guns.models import GunUpload
import csv
from io import TextIOWrapper

class Command(BaseCommand):
    help = 'Test CSV parsing for gun uploads'

    def handle(self, *args, **options):
        guns = GunUpload.objects.all()
        self.stdout.write(f"Found {guns.count()} guns")
        
        for gun in guns:
            self.stdout.write(f"\nTesting gun: {gun.name} (ID: {gun.id})")
            self.stdout.write(f"File path: {gun.file.path}")
            import os
            self.stdout.write(f"File exists: {os.path.exists(gun.file.path)}")
            
            if os.path.exists(gun.file.path):
                coords = []
                f = gun.file.open('rb')
                try:
                    text_file = TextIOWrapper(f, encoding='utf-8')
                    reader = csv.reader(text_file)
                    
                    row_count = 0
                    for row in reader:
                        row_count += 1
                        if len(row) >= 3:
                            try:
                                x, y, z = float(row[0]), float(row[1]), float(row[2])
                                coords.append([x, y, z])
                                if row_count <= 5:
                                    self.stdout.write(f"Row {row_count}: x={x}, y={y}, z={z}")
                            except (ValueError, IndexError) as e:
                                self.stdout.write(f"Error parsing row {row_count}: {e}, row: {row}")
                                continue
                    
                    self.stdout.write(f"Processed {row_count} rows, got {len(coords)} valid coordinates")
                finally:
                    f.close()
            else:
                self.stdout.write("File not found!")
