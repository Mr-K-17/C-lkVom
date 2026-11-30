import urllib.request
import os

# Create dataset folders
classes = ['healthy', 'flacherie', 'grasserie', 'muscardine', 'pebrine']

for cls in classes:
    os.makedirs(f'ml_model/dataset/{cls}', exist_ok=True)
    print(f'✅ Created folder: ml_model/dataset/{cls}')

print('\n📁 All dataset folders created!')
print('\nNext steps:')
print('1. Go to Google Images')
print('2. Search: "healthy silkworm bombyx mori"')
print('3. Download 50+ images into ml_model/dataset/healthy/')
print('4. Repeat for each disease class')
print('\nOR use the Kaggle dataset:')
print('👉 https://www.kaggle.com/datasets/demoiverrakada/sil765-data')